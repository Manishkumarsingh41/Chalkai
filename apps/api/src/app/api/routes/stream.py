from __future__ import annotations

import asyncio
import json
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.core.config import get_settings
from app.services.gemini.client import GeminiClient
from app.services.gemini.patch_adapter import PatchAdapter
from app.services.gemini.recovery import RetryPolicy
from app.services.gemini.streaming import GeminiService
from app.services.gemini.validator import ResponseValidator
from app.services.orchestration.stream_executor import StreamExecutor
from app.services.orchestration.types import LessonRequest

router = APIRouter(prefix="/sessions", tags=["runtime"])
logger = logging.getLogger("chalkai.runtime")

HEARTBEAT_S = 15


@dataclass
class SessionEvent:
    seq: int
    type: str
    data: dict[str, Any]
    timestamp: float


@dataclass
class SessionState:
    session_id: str
    status: str = "running"
    events: list[SessionEvent] = field(default_factory=list)
    next_seq: int = 1
    cancel_event: asyncio.Event = field(default_factory=asyncio.Event)
    task: asyncio.Task | None = None

    def append_event(self, event_type: str, data: dict[str, Any]) -> SessionEvent:
        event = SessionEvent(
            seq=self.next_seq,
            type=event_type,
            data=data,
            timestamp=time.time()
        )
        self.next_seq += 1
        self.events.append(event)
        if event_type == "stream" and isinstance(data, dict):
            patch_count = 0
            patches = data.get("patches")
            if isinstance(patches, list):
                patch_count = len(patches)
            logger.info(
                "runtime_patch_event",
                extra={
                    "session_id": self.session_id,
                    "seq": event.seq,
                    "patch_count": patch_count
                }
            )
        else:
            logger.info(
                "runtime_event",
                extra={
                    "session_id": self.session_id,
                    "seq": event.seq,
                    "type": event.type
                }
            )
        return event

    def append_done_if_missing(self, status: str) -> None:
        if self.events and self.events[-1].type == "done":
            return
        self.append_event("done", {"status": status})

    def get_events_since(self, since: int) -> list[SessionEvent]:
        return [event for event in self.events if event.seq > since]


class SessionManager:
    def __init__(self) -> None:
        self._sessions: dict[str, SessionState] = {}

    def create(self) -> SessionState:
        session_id = str(uuid.uuid4())
        session = SessionState(session_id=session_id)
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> SessionState:
        if session_id not in self._sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        return self._sessions[session_id]

    def pause(self, session_id: str) -> None:
        session = self.get(session_id)
        session.status = "paused"
        logger.info("session_paused", extra={"session_id": session_id})

    def resume(self, session_id: str) -> None:
        session = self.get(session_id)
        session.status = "running"
        logger.info("session_resumed", extra={"session_id": session_id})

    def cancel(self, session_id: str) -> None:
        session = self.get(session_id)
        session.status = "cancelled"
        session.cancel_event.set()
        logger.info("session_cancelled", extra={"session_id": session_id})


session_manager = SessionManager()


def _build_stream_executor() -> StreamExecutor:
    settings = get_settings()
    client = GeminiClient(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        base_url=settings.gemini_base_url,
        timeout_s=settings.gemini_timeout_s
    )
    service = GeminiService(
        client=client,
        validator=ResponseValidator(),
        patch_adapter=PatchAdapter(),
        retry_policy=RetryPolicy(max_retries=settings.gemini_max_retries)
    )
    return StreamExecutor(gemini=service)


def _format_sse(event: SessionEvent) -> str:
    payload = {
        "seq": event.seq,
        "type": event.type,
        "timestamp": event.timestamp,
        "data": event.data
    }
    return f"id: {event.seq}\nevent: message\ndata: {json.dumps(payload)}\n\n"


async def _run_session(session: SessionState, request: LessonRequest) -> None:
    executor = _build_stream_executor()
    logger.info("session_started", extra={"session_id": session.session_id})
    async for event in executor.execute(request, cancel_event=session.cancel_event):
        while session.status == "paused":
            await asyncio.sleep(0.2)
        if session.cancel_event.is_set():
            logger.info("session_cancel_signal", extra={"session_id": session.session_id})
            break
        session.append_event(event.stage, event.data)
    if session.status != "cancelled":
        session.status = "completed"
        session.append_done_if_missing(session.status)
        logger.info("session_completed", extra={"session_id": session.session_id})


@router.post("/start")
async def start_session(request: LessonRequest) -> dict[str, Any]:
    session = session_manager.create()
    session.append_event("session", {"status": session.status})
    session.task = asyncio.create_task(_run_session(session, request))
    logger.info("session_created", extra={"session_id": session.session_id})
    return {"session_id": session.session_id, "status": session.status}


@router.get("/{session_id}/stream")
async def stream_session(
    session_id: str,
    since: int = Query(default=0, ge=0)
) -> StreamingResponse:
    session = session_manager.get(session_id)
    logger.info(
        "stream_connected",
        extra={"session_id": session_id, "since": since}
    )

    async def event_stream() -> Any:
        last_seq = since
        while True:
            if session.cancel_event.is_set() and session.status != "cancelled":
                session.status = "cancelled"
                session.append_done_if_missing(session.status)
                logger.info(
                    "session_cancel_propagated",
                    extra={"session_id": session_id}
                )

            new_events = session.get_events_since(last_seq)
            if new_events:
                for event in new_events:
                    yield _format_sse(event)
                    last_seq = event.seq
            else:
                if session.status in {"completed", "cancelled"}:
                    logger.info(
                        "stream_closed",
                        extra={"session_id": session_id, "last_seq": last_seq}
                    )
                    break
                heartbeat = session.append_event("heartbeat", {})
                yield _format_sse(heartbeat)
                await asyncio.sleep(HEARTBEAT_S)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/{session_id}/pause")
async def pause_session(session_id: str) -> dict[str, Any]:
    session_manager.pause(session_id)
    session = session_manager.get(session_id)
    session.append_event("session", {"status": session.status})
    return {"session_id": session_id, "status": session.status}


@router.post("/{session_id}/resume")
async def resume_session(session_id: str) -> dict[str, Any]:
    session_manager.resume(session_id)
    session = session_manager.get(session_id)
    session.append_event("session", {"status": session.status})
    return {"session_id": session_id, "status": session.status}


@router.post("/{session_id}/cancel")
async def cancel_session(session_id: str) -> dict[str, Any]:
    session_manager.cancel(session_id)
    session = session_manager.get(session_id)
    session.append_event("session", {"status": session.status})
    session.append_done_if_missing(session.status)
    return {"session_id": session_id, "status": session.status}


@router.get("/{session_id}/replay")
async def replay_session(
    session_id: str,
    since: int = Query(default=0, ge=0)
) -> dict[str, Any]:
    session = session_manager.get(session_id)
    events = session.get_events_since(since)
    logger.info(
        "replay_requested",
        extra={
            "session_id": session_id,
            "since": since,
            "returned": len(events)
        }
    )
    payload = [
        {
            "seq": event.seq,
            "type": event.type,
            "timestamp": event.timestamp,
            "data": event.data
        }
        for event in events
    ]
    return {"session_id": session_id, "events": payload}
