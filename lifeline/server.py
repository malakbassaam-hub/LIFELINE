"""Zero-dependency HTTP server: JSON API + static web UI. One isolated Session per browser."""
from __future__ import annotations
import json, os, threading, time, traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from . import __version__
from .pipeline import Session, SessionError, default_extractor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".svg": "image/svg+xml"}
MAX_SESSIONS, TTL = 200, 2 * 3600


class Store:
    def __init__(self):
        self.lock, self.items = threading.Lock(), {}

    def get(self, sid: str) -> tuple:
        sid = (sid or "default")[:64]
        with self.lock:
            now = time.time()
            for k in [k for k, (_, t, _) in self.items.items() if now - t > TTL]:
                del self.items[k]
            if sid not in self.items:
                if len(self.items) >= MAX_SESSIONS:
                    del self.items[min(self.items, key=lambda k: self.items[k][1])]
                self.items[sid] = (Session(extractor=default_extractor()), now, threading.Lock())
            s, _, lk = self.items[sid]
            self.items[sid] = (s, now, lk)
            return s, lk


STORE = Store()


class Handler(BaseHTTPRequestHandler):
    server_version = "Lifeline/" + __version__

    def log_message(self, fmt, *a):
        if os.environ.get("LIFELINE_LOG"):
            super().log_message(fmt, *a)

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self._api("GET", path, {})
        name = "index.html" if path == "/" else path.lstrip("/")
        full = os.path.normpath(os.path.join(WEB, name))
        if not full.startswith(WEB + os.sep) or not os.path.isfile(full):
            return self._send(404, {"error": "not found"})
        with open(full, "rb") as f:
            self._send(200, f.read(), TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 20000:
            return self._send(413, {"error": "request too large"})
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return self._send(400, {"error": "body must be a JSON object"})
        self._api("POST", urlparse(self.path).path, body)

    def _api(self, method, path, body):
        sess, lock = STORE.get(self.headers.get("X-Session", "default"))
        try:
            with lock:
                out = self._route(method, path, body, sess)
            if out is None:
                return self._send(404, {"error": "unknown endpoint"})
            self._send(200, out)
        except SessionError as e:
            self._send(400, {"error": str(e)})
        except (KeyError, ValueError, TypeError) as e:
            self._send(400, {"error": f"bad request: {e}"})
        except Exception:
            traceback.print_exc()
            self._send(500, {"error": "internal error"})

    def _route(self, method, path, b, s: Session):
        if method == "GET":
            if path == "/api/state":
                return s.snapshot()
            if path == "/api/health":
                return {"ok": True, "version": __version__, "extractor": s.extractor.name, "synthetic_data": True,
                        "llm_configured": bool(getattr(s.extractor, "configured", False)),
                        "model": getattr(s.extractor, "model", None)}
            if path == "/api/benchmark":
                p = os.path.join(ROOT, "reports", "benchmark.json")
                return json.load(open(p)) if os.path.exists(p) else {"available": False}
            return None
        acts = {"/api/step": lambda: s.step(), "/api/plan": lambda: s.propose(), "/api/replan": lambda: s.replan(),
                "/api/reset": lambda: s.reset(), "/api/decide": lambda: s.decide(b["action"], b.get("note", ""), bool(b.get("acknowledge"))),
                "/api/briefing": lambda: s.briefing(bool(b.get("llm"))), "/api/advance": lambda: s.advance(int(b.get("minutes", 30))), "/api/control": lambda: s.control(b["kind"], b)}
        if path not in acts and path != "/api/asof":
            return None
        if path == "/api/asof":
            return s.as_of(int(b.get("t", s.now)))
        acts[path]()
        return s.snapshot()


def main():
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000"))
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"LIFELINE {__version__} on http://{host}:{port}  (synthetic data, decision-support prototype)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
