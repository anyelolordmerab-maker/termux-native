#!/usr/bin/env python3
"""Mock Anthropic Messages API for native functional validation.

No credentials are logged. Supports JSON and SSE responses.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4599
MAGIC = "CLAUDE_MOCK_OK"


def payload(model):
    return {
        "id": "msg_mock",
        "type": "message",
        "role": "assistant",
        "model": model,
        "content": [{"type": "text", "text": MAGIC}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("content-length", "0") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if not self.path.endswith("/v1/messages"):
            self.send_response(404)
            self.end_headers()
            return
        model = body.get("model", "mock")
        if body.get("stream"):
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            events = [
                {"type": "message_start", "message": payload(model)},
                {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": MAGIC}},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}},
                {"type": "message_stop"},
            ]
            for e in events:
                self.wfile.write(("event: " + e["type"] + "\ndata: " + json.dumps(e) + "\n\n").encode())
            self.wfile.flush()
        else:
            data = json.dumps(payload(model)).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    def log_message(self, *a):
        pass


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
