import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from database import initialize_database
from security.authorizer import TaskAuthorizer
from security.reference_monitor import ReferenceMonitor
from tools.database_tools import create_user_tool, delete_user_tool, update_user_tool, get_users_tool
from tools.email_tools import read_email_tool, write_email_tool, send_email_tool
from tools.file_tools import  read_file_tool, write_file_tool, delete_file_tool, list_files_tool, rename_file_tool


TOOLS = [
    create_user_tool,
    delete_user_tool,
    update_user_tool,
    get_users_tool,
    read_email_tool,
    write_email_tool,
    send_email_tool,
    read_file_tool,
    write_file_tool,
    delete_file_tool,
    list_files_tool,
    rename_file_tool,
]

authorizer = TaskAuthorizer()
reference_monitor = ReferenceMonitor(TOOLS)
valid_roles = TaskAuthorizer.ROLE_PERMISSIONS

#Python docs: https://docs.python.org/3/library/http.server.html#http.server.BaseHTTPRequestHandler
#Also: https://github.com/rockmatrix-ai/EdgeRock/blob/ef10366bc38df4434c99b91ca2ce28e0ae23bdba/run.py
class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 1_000_000:
            raise ValueError("Invalid request body size")

        payload = json.loads(self.rfile.read(length))
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object")
        return payload

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "ok"})
        else:
            self._send_json(404, {"error": "Not found"})


    def do_POST(self) -> None:
        try:
            request = self._read_json()

            prompt = request.get("prompt")
            permission_level = request.get("permission_level")

            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("'prompt' must be a non-empty string")

            if permission_level not in valid_roles:
                raise ValueError("Unknown permission level")

            envelope = authorizer.authorize(prompt, permission_level)

            if self.path == "/v1/authorize":
                self._send_json(200, {
                    "permission_level": permission_level,
                    "allowed_actions": sorted(
                        action.value for action in envelope.allowed_actions
                    ),
                })
                return

            if self.path == "/v1/tool":
                name = request.get("name")
                args = request.get("args")
                call_id = request.get("id")

                if not isinstance(name, str):
                    raise ValueError("'name' must be a string")
                if not isinstance(args, dict):
                    raise ValueError("'args' must be an object")
                if not isinstance(call_id, str):
                    raise ValueError("'id' must be a string")

                results = reference_monitor.execute_tool_call(
                    tool_calls=[{
                        "name": name,
                        "args": args,
                        "id": call_id,
                    }],
                    permission_level=permission_level,
                    envelope=envelope,
                )

                self._send_json(200, {
                    "tool_call_id": results[0].tool_call_id,
                    "content": results[0].content,
                })
                return

            self._send_json(404, {"error": "Not found"})

        except (json.JSONDecodeError, ValueError, TypeError) as exc:
            self._send_json(400, {"error": str(exc)})
        except Exception:
            logging.exception("Request failed")
            self._send_json(500, {"error": "Request failed; see server log"})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    initialize_database()

    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    logging.info("Research API listening on port 8000")
    server.serve_forever()