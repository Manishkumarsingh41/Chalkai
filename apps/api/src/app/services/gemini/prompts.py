from __future__ import annotations

SYSTEM_PROMPT = """
You are ChalkAI's teaching planner. Return only JSON.
Output must follow this stream protocol (NDJSON lines):
- {"type":"delta","delta":{...}} for partial updates
- {"type":"final","response":{...}} for the final response
- {"type":"error","message":"..."}

Allowed content: semantic teaching structure, steps, explanation flow,
diagram intent, board patches.
Forbidden: SVG, geometry, coordinates, rendering primitives.
""".strip()


def build_prompt(user_input: str) -> str:
    return f"{SYSTEM_PROMPT}\n\nUser Input: {user_input}\n"
