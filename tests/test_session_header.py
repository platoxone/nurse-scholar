"""Offline regression tests for separate staging and student authentication."""
import unittest
from email.message import Message
from wsgi_app import WSGIRequest
from io import BytesIO


class SessionHeaderTests(unittest.TestCase):
    def request(self, **headers):
        return WSGIRequest({"wsgi.input": BytesIO(), **headers})

    def test_student_token_with_reviewer_credentials(self):
        req = self.request(HTTP_AUTHORIZATION="Basic example",
                           HTTP_X_NURSESCHOLAR_SESSION="Bearer synthetic.jwt.token")
        self.assertEqual(req.student_token(), "Bearer synthetic.jwt.token")

    def test_reviewer_credentials_not_student_token(self):
        self.assertEqual(self.request(HTTP_AUTHORIZATION="Basic example").student_token(), "")

    def test_standard_bearer_not_used_by_staging(self):
        self.assertEqual(self.request(HTTP_AUTHORIZATION="Bearer synthetic.jwt.token").student_token(), "")

    def test_reject_duplicate(self):
        req = self.request(HTTP_X_NURSESCHOLAR_SESSION="Bearer synthetic.jwt.token")
        req.headers["X-NurseScholar-Session"] = "Bearer another.jwt.token"
        self.assertEqual(req.student_token(), "")

    def test_reject_invalid_format(self):
        for value in ("", "Basic abc", "Bearer ", "Bearer x, y", "Bearer x y", "Bearer é", "Bearer " + "a"*8193):
            with self.subTest(length=len(value)):
                self.assertEqual(self.request(HTTP_X_NURSESCHOLAR_SESSION=value).student_token(), "")


if __name__ == "__main__":
    unittest.main()
