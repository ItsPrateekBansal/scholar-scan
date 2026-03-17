"""Vercel serverless function — scholarship search + stats."""
import sys
import os
import json
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scholarscan"))


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Return scholarship stats."""
        from tools.scholarship_db import ScholarshipDB
        db = ScholarshipDB()
        stats = db.get_stats()
        self._respond(200, stats)

    def do_POST(self):
        """Search scholarships with student profile."""
        body = self._read_body()
        if not body:
            self._respond(400, {"error": "Missing request body"})
            return

        from tools.scholarship_db import ScholarshipDB
        db = ScholarshipDB()
        results = db.search(body)
        self._respond(200, {"count": len(results), "scholarships": results})

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return None
        raw = self.rfile.read(length)
        return json.loads(raw)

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
