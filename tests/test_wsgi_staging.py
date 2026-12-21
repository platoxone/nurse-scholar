"""Offline WSGI regression checks; no external service credentials."""
from io import BytesIO
import json
import os
import unittest
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults
from wsgiref.validate import validator
import server
from wsgi_app import application


class WSGIStagingTests(unittest.TestCase):
    def call(self, path="/health", method="GET", body=b"", host=None, origin=None):
        env = {}
        setup_testing_defaults(env)
        expected_origin = server.allowed_origins()[0]
        env.update({
            "PATH_INFO": path,
            "REQUEST_METHOD": method,
            "HTTP_HOST": host if host is not None else server.urlsplit(expected_origin).netloc,
            "wsgi.input": BytesIO(body),
            "CONTENT_LENGTH": str(len(body)),
            "CONTENT_TYPE": "application/json",
            "HTTP_ORIGIN": origin if origin is not None else expected_origin,
        })
        captured = {}
        def start(status, headers, exc_info=None):
            captured["status"] = int(status.split()[0])
            captured["headers"] = dict(headers)
        result = validator(application)(env, start)
        try:
            captured["body"] = b"".join(result)
        finally:
            result.close()
        return captured

    def test_health(self):
        result = self.call()
        self.assertEqual(result["status"], 200)
        self.assertEqual(json.loads(result["body"]), {"status": "ok"})
        self.assertEqual(result["headers"]["X-Robots-Tag"], "noindex, nofollow")
        self.assertEqual(result["headers"]["X-Frame-Options"], "DENY")

    def test_home(self):
        result = self.call("/")
        self.assertEqual(result["status"], 200)
        self.assertIn(b"<html", result["body"].lower())

    def test_untrusted_host(self):
        self.assertEqual(self.call(host="untrusted.example")["status"], 403)

    def test_wrong_origin(self):
        self.assertEqual(self.call("/api/assistant", "POST", b"{}", origin="https://untrusted.example")["status"], 403)

    def test_invalid_account_body(self):
        self.assertEqual(self.call("/api/privacy/delete-account", "POST", b"[]")["status"], 400)

    def test_disabled_billing(self):
        with patch.dict(os.environ, {"PAYSTACK_SECRET_KEY": ""}):
            self.assertEqual(self.call("/api/billing/start", "POST", b"{}")["status"], 503)

    def test_unknown_method(self):
        result = self.call(method="PUT")
        self.assertEqual(result["status"], 405)
        self.assertEqual(result["headers"]["Allow"], "GET, POST")

    def test_error_log_excludes_request_data(self):
        with self.assertLogs(level="INFO") as logs:
            self.assertEqual(self.call("/fictional-private-query", host="untrusted.example")["status"], 403)
        joined=" ".join(logs.output)
        self.assertIn("staging_http_error status=403", joined)
        self.assertIn("duration_ms=", joined)
        self.assertNotIn("fictional-private-query", joined)
        self.assertNotIn("untrusted.example", joined)


if __name__ == "__main__":
    unittest.main()
