"""Tiny local web server (127.0.0.1 only). Nothing runs until a button is clicked."""
import http.server
import json
import secrets
import threading
import webbrowser

from . import report
from .core import Session


def make_handler(session, token, server_ref):
    class Handler(http.server.BaseHTTPRequestHandler):
        server_version = "WiFiXRay"

        def log_message(self, *a):          # keep the console quiet
            pass

        # -- helpers
        def _host_ok(self):
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
            return host in ("127.0.0.1", "localhost", "::1")

        def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False)
            b = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

        def _body(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
                return json.loads(self.rfile.read(min(n, 4096)) or b"{}")
            except (ValueError, OSError):
                return {}

        # -- routes
        def do_GET(self):
            if not self._host_ok():
                return self._send(403, {"error": "forbidden"})
            path, _, query = self.path.partition("?")
            if path == "/":
                return self._send(200, report.render({"token": token, "report": None}), "text/html; charset=utf-8")
            if path == "/api/state":
                return self._send(200, session.snapshot())
            if path == "/report":
                html = report.render({"token": None, "report": session.snapshot()})
                extra = {"Content-Disposition": 'attachment; filename="wifi-xray-report.html"'} if "download" in query else None
                return self._send(200, html, "text/html; charset=utf-8", extra)
            self._send(404, {"error": "not found"})

        def do_POST(self):
            # Token + host check: other websites cannot trigger scans on your machine.
            if not self._host_ok() or self.headers.get("X-WiFiXRay") != token:
                return self._send(403, {"error": "forbidden"})
            path = self.path.split("?")[0]
            body = self._body()
            if path == "/api/run":
                try:
                    ok = session.start(str(body.get("task")))
                except ValueError:
                    return self._send(400, {"error": "unknown task"})
                return self._send(202 if ok else 409, {"started": ok})
            if path == "/api/plan":
                try:
                    v = float(body.get("plan"))
                    session.plan = v if 1 <= v <= 100000 else None
                except (TypeError, ValueError):
                    session.plan = None
                return self._send(200, {"plan": session.plan})
            if path == "/api/quit":
                self._send(200, {"bye": True})
                threading.Thread(target=server_ref["server"].shutdown, daemon=True).start()
                return
            self._send(404, {"error": "not found"})

    return Handler


def serve(port=8765, open_browser=True, offline=False, session=None):
    session = session or Session(offline=offline)
    token = secrets.token_urlsafe(16)
    ref = {}
    server = None
    for p in ([port] if port == 0 else range(port, port + 20)):
        try:
            server = http.server.ThreadingHTTPServer(("127.0.0.1", p), make_handler(session, token, ref))
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit(f"Could not open a local port near {port}. Try: python -m wifixray --port 0")
    server.daemon_threads = True
    ref["server"] = server
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"WiFi X-Ray is running at {url}\nPress Ctrl+C here (or click Quit in the page) to stop.", flush=True)
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
