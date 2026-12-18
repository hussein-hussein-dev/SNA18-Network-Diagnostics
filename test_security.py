import os
import base64
import unittest

os.environ["SNA_ADMIN_PASSWORD"] = "TestAdminOnly2026"
os.environ["SNA_VIEWER_PASSWORD"] = "TestViewerOnly2026"

from app import app

def authorization(username, password):
    token = base64.b64encode(
        f"{username}:{password}".encode()
    ).decode()

    return {"Authorization": f"Basic {token}"}

class SecurityTests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_anonymous_dashboard(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 401)

    def test_anonymous_history(self):
        response = self.client.get("/api/history")
        self.assertEqual(response.status_code, 401)

    def test_anonymous_diagnose(self):
        response = self.client.post("/api/diagnose")
        self.assertEqual(response.status_code, 401)

    def test_invalid_credentials(self):
        response = self.client.get(
            "/",
            headers=authorization("admin", "wrong")
        )
        self.assertEqual(response.status_code, 401)

    def test_viewer_dashboard(self):
        response = self.client.get(
            "/",
            headers=authorization(
                "viewer", "TestViewerOnly2026"
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_viewer_history(self):
        response = self.client.get(
            "/api/history",
            headers=authorization(
                "viewer", "TestViewerOnly2026"
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_viewer_cannot_diagnose(self):
        response = self.client.post(
            "/api/diagnose",
            headers=authorization(
                "viewer", "TestViewerOnly2026"
            )
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_dashboard(self):
        response = self.client.get(
            "/",
            headers=authorization(
                "admin", "TestAdminOnly2026"
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_admin_topology(self):
        response = self.client.get(
            "/api/topology",
            headers=authorization(
                "admin", "TestAdminOnly2026"
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["nodes"]), 3)

if __name__ == "__main__":
    unittest.main()
