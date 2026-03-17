"""Vercel serverless function — main API router."""
import sys
import os
import json
from http.server import BaseHTTPRequestHandler

# Add scholarscan to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scholarscan"))

# Set env from Vercel environment variables
if os.environ.get("NVIDIA_API_KEY"):
    pass  # already set
else:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "scholarscan", ".env"))


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "ok", "app": "ScholarScan API"}).encode())

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.end_headers()

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
