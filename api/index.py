from http.server import BaseHTTPRequestHandler
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from transpiler import transpile_python_to_pascal


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8")

        try:
            payload = json.loads(raw_body or "{}")
            source_code = payload.get("code", "")
            program_name = payload.get("programName", "HELLOWORLD")
            pascal_output = transpile_python_to_pascal(source_code, program_name=program_name)

            self._send_json(200, {"ok": True, "pascal": pascal_output})
        except SyntaxError as exc:
            self._send_json(400, {"ok": False, "error": f"Python SyntaxError (line {exc.lineno}): {exc.msg}"})
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})

    def _send_json(self, status_code: int, data: dict):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)