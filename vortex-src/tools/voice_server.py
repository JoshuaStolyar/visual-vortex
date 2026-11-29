#!/usr/bin/env python3
"""Tiny local helper: saves voice takes recorded in the draft page into sfx/me/.
Only listens on 127.0.0.1. Run: python3 tools/voice_server.py   (port 4812)"""
import json, pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

SFX = pathlib.Path(__file__).resolve().parent.parent / "sfx"
KEYS = {"v1", "v2", "v3", "v4", "v5"}
ORIGINS = {"http://127.0.0.1:4811", "http://localhost:4811"}

class H(BaseHTTPRequestHandler):
    def cors(self):
        o = self.headers.get("Origin", "")
        if o in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()

    def do_POST(self):
        u = urlparse(self.path); k = parse_qs(u.query).get("k", [""])[0]
        n = int(self.headers.get("Content-Length", 0))
        if u.path != "/save" or k not in KEYS or not (0 < n <= 5_000_000):
            self.send_response(400); self.cors(); self.end_headers(); return
        d = SFX / "me"; d.mkdir(parents=True, exist_ok=True)
        (d / f"{k}.webm").write_bytes(self.rfile.read(n))
        reg = SFX / "sets.json"
        sets = json.loads(reg.read_text()) if reg.exists() else []
        if not any(x["id"] == "me" for x in sets):
            sets.insert(0, {"id": "me", "name": "You"}); reg.write_text(json.dumps(sets, indent=1))
        self.send_response(200); self.cors(); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b'{"ok":true}')

    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 4812), H).serve_forever()
