"""WSGI compatibility layer for private staging behind the HTTPS proxy.

Keep the legacy local server for offline use. This is not a public-release
certification. Gunicorn handles the HTTP transport; existing handlers retain
their validation and business logic.
"""
from email.message import Message
from http import HTTPStatus
from io import BytesIO
from types import SimpleNamespace
import logging
import time
import server


class WSGIRequest(server.Handler):
    def __init__(self, environ):
        self.path = environ.get("PATH_INFO", "/")
        if environ.get("QUERY_STRING"):
            self.path += "?" + environ["QUERY_STRING"]
        self.headers = Message()
        for key, value in environ.items():
            if key.startswith("HTTP_"):
                self.headers[key[5:].replace("_", "-")] = value
        for key in ("CONTENT_TYPE", "CONTENT_LENGTH"):
            if environ.get(key):
                self.headers[key.replace("_", "-")] = environ[key]
        self.server = SimpleNamespace(server_port=server.PORT)
        self.rfile = environ["wsgi.input"]
        self.wfile = BytesIO()
        self.status = 500
        self.response_headers = []

    def send_response(self, code, message=None):
        self.status = code

    def send_header(self, keyword, value):
        self.response_headers.append((keyword, str(value)))

    def end_headers(self):
        # Reuse the existing security headers without writing an HTTP status line.
        self.send_header("X-Content-Type-Options", "nosniff")
        if server.PUBLIC_ORIGIN:
            self.send_header("Strict-Transport-Security", "max-age=31536000")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' https://*.supabase.co https://api.crossref.org https://eutils.ncbi.nlm.nih.gov; font-src 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; manifest-src 'self'")
        self.send_header("X-Robots-Tag", "noindex, nofollow")


def application(environ, start_response):
    started = time.monotonic()
    req = WSGIRequest(environ)
    try:
        if environ.get("REQUEST_METHOD") == "GET":
            req.do_GET()
        elif environ.get("REQUEST_METHOD") == "POST":
            req.do_POST()
        else:
            req.send_header("Allow", "GET, POST")
            req.reply(405, {"error": "Method not allowed"})
    except Exception:
        logging.error("Staging request failed")
        req.status = 500
        req.response_headers = []
        req.wfile = BytesIO()
        req.reply(500, {"error": "Internal server error"})
    # Record only status and duration; never paths, IPs, tokens, or request content.
    if req.status >= 400:
        logging.info('staging_http_error status=%d duration_ms=%d', req.status, round((time.monotonic()-started)*1000))
    start_response(f"{req.status} {HTTPStatus(req.status).phrase}", req.response_headers)
    return [req.wfile.getvalue()]
