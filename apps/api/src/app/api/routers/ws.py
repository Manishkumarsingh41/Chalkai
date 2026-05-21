from fastapi import APIRouter, WebSocket

from app.websockets.manager import ConnectionManager

router = APIRouter(prefix="/ws", tags=["websocket"])
manager = ConnectionManager()


@router.websocket("/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(client_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    finally:
        manager.disconnect(client_id)
