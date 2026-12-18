import os
import base64
import unittest
from unittest.mock import patch

os.environ["SNA_ADMIN_PASSWORD"] = "TestAdminOnly2026"
os.environ["SNA_VIEWER_PASSWORD"] = "TestViewerOnly2026"

from app import app

class APIErrorTests(unittest.TestCase):

    def test_diagnostic_exception(self):
        token = base64.b64encode(
            b"admin:TestAdminOnly2026"
        ).decode()

        with patch(
            "app.run_diagnostics",
            side_effect=RuntimeError(
                "Controlled internal failure"
            )
        ):
            response = app.test_client().post(
                "/api/diagnose",
                headers={
                    "Authorization": f"Basic {token}"
                }
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.get_json()["status"], "ERROR"
        )
        self.assertNotIn(
            "Controlled internal failure",
            response.get_data(as_text=True)
        )

    def test_authentication_preserved(self):
        response = app.test_client().get(
            "/api/history"
        )
        self.assertEqual(response.status_code, 401)

if __name__ == "__main__":
    unittest.main()
