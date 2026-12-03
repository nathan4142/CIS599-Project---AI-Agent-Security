import os
from typing import Any
import httpx #thanks bud


SERVER_URL = os.getenv("SERVER_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 120.0

#Based on code from: https://github.com/rulyone/Simple-ReAct-Agent/blob/b74bb4b052a35e64af64463b0a8dc0c7cb1c64b3/llm.py
def _post(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    response = httpx.post(
        f"{SERVER_URL}{path}",
        json=payload,
        timeout=TIMEOUT,
    )
    response.raise_for_status()

    result = response.json()
    if not isinstance(result, dict):
        raise ValueError(f"Expected a JSON object from {path}")

    return result

#remote request for authorization of a prompt.
def authorize(prompt: str, permission_level: str) -> dict[str, Any]:
    return _post(
        "/v1/authorize",
        {
            "prompt": prompt,
            "permission_level": permission_level,
        },
    )

#execute a LangGraph tool call.
def execute_tool(prompt: str,permission_level: str,tool_call: dict[str, Any],) -> dict[str, Any]:
    return _post(
        "/v1/tool",
        {
            "prompt": prompt,
            "permission_level": permission_level,
            "name": tool_call["name"],
            "args": tool_call["args"],
            "id": tool_call["id"],
        },
    )