from http.server import BaseHTTPRequestHandler, HTTPServer

_port = 8080
_page = "<h1>Hello from ElipsiE!</h1>"

def set_port(interp, stmt):
    global _port
    inner = stmt[len("web.port("):-1].strip()
    val = interp.val(inner)
    _port = int(val) if str(val).isdigit() else 8080

def set_html(interp, stmt):
    global _page
    inner = stmt[len("web.html("):-1].strip()
    _page = str(interp.val(inner))

def serve(interp, stmt):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = _page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            interp.emit(f"[web] {self.address_string()} -> {args[0]}")

    interp.emit(f">>> [web] Serving website on http://localhost:{_port}")
    HTTPServer(("0.0.0.0", _port), Handler).serve_forever()

def register(interp):
    interp.extensions["web.port("] = set_port
    interp.extensions["web.html("] = set_html
    interp.extensions["web.serve("] = serve
