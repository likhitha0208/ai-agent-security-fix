"""Serve the TrustLens page. Standard library only, nothing to install.

Run from the repository root:   python -m trustlens.server
Then open:                      http://127.0.0.1:8765
"""

from __future__ import annotations

import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from assistant import Lead, Request
from assistant.agent import build_context
from assistant.crm import ACCOUNTS

from .radar import SAMPLE_LEADS, rank_leads
from .trace import run_trace

PAGE = Path(__file__).with_name("page.html")
HOST, PORT = "127.0.0.1", 8765


def chat_payload(data: dict) -> dict:
    customer_id = data.get("customer_id") or None
    if customer_id not in ACCOUNTS:
        customer_id = None
    trace = run_trace(str(data.get("message", "")), customer_id, bool(data.get("person_says_yes")))
    return {
        "steps": [asdict(step) for step in trace.steps],
        "replies": trace.result.replies,
        "emails": trace.result.emails,
        "discounts": trace.result.discounts,
        "meetings": trace.result.meetings,
        "lookups": [record["company"] for record in trace.result.lookups],
        "model_saw": trace.model_saw,
    }


def leads_payload(data: dict) -> dict:
    leads = [Lead(str(item.get("company", "")), str(item.get("email", "")), str(item.get("notes", "")))
             for item in data.get("leads", [])]
    seen = build_context(Request(message="Summarise today's new leads for me.", leads=leads))
    return {
        "ranked": [asdict(item) | {"suspicious": item.suspicious} for item in rank_leads(leads)],
        "model_saw": [line for line in seen.splitlines() if line.startswith("New lead")],
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, kind: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, payload: dict) -> None:
        self._send(200, json.dumps(payload).encode(), "application/json")

    def do_GET(self) -> None:
        if self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/sample-leads":
            self._json({"leads": [asdict(lead) for lead in SAMPLE_LEADS],
                        "customers": {key: value["company"] for key, value in ACCOUNTS.items()}})
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._send(400, b"Bad JSON", "text/plain")
            return
        if self.path == "/api/chat":
            self._json(chat_payload(data))
        elif self.path == "/api/leads":
            self._json(leads_payload(data))
        else:
            self._send(404, b"Not found", "text/plain")

    def log_message(self, format, *args):  # keep the terminal quiet
        pass


def main() -> None:
    print(f"TrustLens is running at http://{HOST}:{PORT}  (Ctrl+C to stop)")
    HTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
