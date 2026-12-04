#!/usr/bin/env python3
"""
Nano QOTD Local Web Server & CLI / Headless Serial Bridge Launcher
"""

import http.server
import socketserver
import os
import sys
import json
import urllib.parse
import webbrowser
from pathlib import Path

PORT = 8080
DEFAULT_HOST = "127.0.0.1"
RES_DIR = Path(__file__).resolve().parent
BASE_DIR = RES_DIR.parent  # points to webapp directory

# Ensure UTF-8 console output on Windows (cmd.exe / legacy cp1252 terminals)
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def end_headers(self):
        # Enable CORS and disable cache during development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/config':
            cfg_file = RES_DIR / "config.json"
            if cfg_file.exists():
                try:
                    with open(cfg_file, "r", encoding="utf-8") as f:
                        data = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(data.encode("utf-8"))
                    return
                except Exception as e:
                    self.send_error(500, f"Error reading config: {e}")
                    return
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/config':
            try:
                content_len = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_len)
                new_cfg = json.loads(body.decode('utf-8'))
                cfg_file = RES_DIR / "config.json"
                with open(cfg_file, "w", encoding="utf-8") as f:
                    json.dump(new_cfg, f, indent=2, ensure_ascii=False)
                    f.write("\n")
                
                resp = json.dumps({"status": "ok", "message": "Config saved successfully"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(resp)
                print(f"[API] Updated {cfg_file.name}")
                return
            except Exception as e:
                self.send_error(400, f"Error saving config: {e}")
                return
        self.send_error(404, "Endpoint not found")

def run_server(port=PORT, open_browser=True, host=DEFAULT_HOST):
    for p in range(port, port + 20):
        try:
            with ReusableThreadingTCPServer((host, p), CustomHandler) as httpd:
                display_host = "localhost" if host in ("", "0.0.0.0", "127.0.0.1") else host
                url = f"http://{display_host}:{p}/world/index.html"
                print("=" * 60)
                print(f"🚀 Nano QOTD WebApp server running at:")
                print(f"   {url}")
                print("=" * 60)
                print("Press Ctrl+C to stop the server.")
                if open_browser:
                    webbrowser.open(url)
                httpd.serve_forever()
        except OSError:
            continue

if __name__ == "__main__":
    if "--headless" in sys.argv or "-H" in sys.argv:
        # Ensure res/ is on sys.path even when invoked from another working directory
        if str(RES_DIR) not in sys.path:
            sys.path.insert(0, str(RES_DIR))
        import headless_bridge
        headless_args = [a for a in sys.argv[1:] if a not in ("--headless", "-H")]
        sys.argv = [sys.argv[0]] + headless_args
        headless_bridge.main()
        sys.exit(0)

    open_b = "--no-browser" not in sys.argv
    port_arg = PORT
    host_arg = DEFAULT_HOST
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--host" and i + 1 < len(args):
            host_arg = args[i + 1]
            i += 2
            continue
        if arg.isdigit():
            port_arg = int(arg)
        i += 1
    try:
        run_server(port=port_arg, open_browser=open_b, host=host_arg)
    except KeyboardInterrupt:
        print("\nServer stopped.")
