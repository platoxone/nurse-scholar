"""Regression tests for staging HTTP request validation; no external services."""
import http.client
import os
import threading
import unittest
from unittest.mock import patch
import server

class StagingValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.LocalServer(("127.0.0.1", 0), server.Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=5)

    def request(self, path, body=None, extra=()):
        origin = server.allowed_origins()[0]
        host = server.urlsplit(origin).netloc
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=5)
        try:
            conn.putrequest("GET" if body is None else "POST", path, skip_host=True)
            conn.putheader("Host", host)
            if body is not None:
                conn.putheader("Origin", origin)
                conn.putheader("Content-Type", "application/json")
                if not any(k.lower() == "content-length" for k, _ in extra):
                    conn.putheader("Content-Length", str(len(body)))
            for key, value in extra:
                conn.putheader(key, value)
            conn.endheaders(body)
            response = conn.getresponse()
            status = response.status
            response.read()
            return status
        finally:
            conn.close()

    def test_health(self):
        self.assertEqual(self.request("/health"), 200)

    def test_duplicate_host(self):
        self.assertEqual(self.request("/health", extra=(("Host", "invalid.example"),)), 403)

    def test_invalid_length(self):
        self.assertEqual(self.request("/api/assistant", b"{}", (("Content-Length", "+2"),)), 400)

    def test_delete_non_object(self):
        self.assertEqual(self.request("/api/privacy/delete-account", b"[]"), 400)

    def test_billing_disabled(self):
        with patch.dict(os.environ, {"PAYSTACK_SECRET_KEY": ""}):
            self.assertEqual(self.request("/api/billing/start", b"{}"), 503)

if __name__ == "__main__":
    unittest.main()
