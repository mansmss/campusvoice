"""Run the loopback-only CampusVoice demonstration with Python 3.10+."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from poc.demo import Demo, Conflict, NotFound

WEB = Path(__file__).parent / "poc" / "web"
ASSETS = {"/": ("index.html","text/html"), "/app.js": ("app.js","text/javascript"),
          "/style.css": ("style.css","text/css")}


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # one stalled client must not block the single-threaded demo

    def send(self, status, content, kind="application/json"):
        raw = content if isinstance(content,bytes) else json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind+"; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path not in ASSETS:
            return self.send(404, {})
        file, kind = ASSETS[self.path]
        self.send(200,(WEB/file).read_bytes(),kind)

    def do_POST(self):
        if self.path != "/demo" or self.headers.get_content_type() != "application/json":
            return self.send(400, {"error":"Expected JSON at /demo."})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 1 <= size <= 16384:
                raise ValueError("Invalid request size.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError("Expected an object.")
            self.send(200, self.server.demo.act(data))
        except PermissionError as exc:
            self.send(403, {"error":str(exc)})
        except NotFound as exc:
            self.send(404, {"error":str(exc)})
        except Conflict as exc:
            self.send(409, {"error":str(exc)})
        except (ValueError, TypeError) as exc:
            self.send(400, {"error":str(exc)})


def server(port=8000):
    http = HTTPServer(("127.0.0.1",port),Handler)
    http.demo = Demo()
    return http


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with server(port) as http:
        print(f"CampusVoice demo   http://127.0.0.1:{port}   Ctrl+C to stop",flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
