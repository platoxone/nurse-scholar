"""Offline configuration disclosure regression checks."""
import base64
import json
import os
import unittest
from unittest.mock import patch
from server import public_cloud_config

class CloudConfigTests(unittest.TestCase):
    def config(self, key, service="server-only", url="https://fictional.supabase.co"):
        with patch.dict(os.environ, {"SUPABASE_URL":url,
            "SUPABASE_PUBLISHABLE_KEY":key, "SUPABASE_SERVICE_ROLE_KEY":service}):
            return public_cloud_config()

    def test_publishable(self):
        self.assertEqual(self.config("sb_publishable_fictional")["key"], "sb_publishable_fictional")

    def test_secret_prefix(self):
        self.assertEqual(self.config("sb_secret_fictional")["key"], "")

    def test_same_key_as_service(self):
        self.assertEqual(self.config("sb_publishable_fictional", "sb_publishable_fictional")["key"], "")

    def test_invalid_url(self):
        self.assertEqual(self.config("sb_publishable_fictional", url="https://fictional.supabase.co.evil.example")["key"], "")

    def test_legacy_jwt_role(self):
        for role in ("anon", "service_role"):
            payload=base64.urlsafe_b64encode(json.dumps({"role":role}).encode()).decode().rstrip("=")
            key="header."+payload+".signature"
            self.assertEqual(self.config(key)["key"], key if role=="anon" else "")

    def test_invalid_jwt(self):
        self.assertEqual(self.config("x.%%%%.x")["key"], "")

if __name__ == "__main__":
    unittest.main()
