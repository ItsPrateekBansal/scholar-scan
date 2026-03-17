"""Vercel serverless function — essay generation."""
import sys
import os
import json
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scholarscan"))

if not os.environ.get("NVIDIA_API_KEY"):
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "scholarscan", ".env"))


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        """Generate essays for given scholarships."""
        body = self._read_body()
        if not body or "profile" not in body or "scholarships" not in body:
            self._respond(400, {"error": "Missing 'profile' and 'scholarships' in request body"})
            return

        try:
            import agent.llm as llm
            llm._client = None

            from generators.essay_drafter import draft_essays
            essays = draft_essays(body["profile"], body["scholarships"][:3])
            self._respond(200, {"essays": essays})
        except Exception as e:
            self._respond(500, {"error": str(e)})

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return None
        return json.loads(self.rfile.read(length))

    def _respond(self, code, data):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
