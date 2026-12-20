"""Run with python -m unittest test_portal from backend."""
import os
import secrets
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient


class PortalTest(unittest.TestCase):
    def test_student_journey(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {
            "DATABASE_PATH": os.path.join(temp, "test.db"),
            "JWT_SECRET_KEY": secrets.token_hex(32),
            "DEFAULT_ADMIN_EMAIL": "test-admin@example.com",
            "DEFAULT_ADMIN_PASSWORD": secrets.token_urlsafe(24),
            "GROQ_API_KEY": "",
        }):
            from api.main import app
            with TestClient(app) as client:
                login = dict(email="student@example.com", password=secrets.token_urlsafe(16))
                registration = dict(login, name="Test Student", roll_number="QA01", course="CS")
                self.assertEqual(client.post("/student/register", json=registration).json()["account_status"], "active")
                self.assertEqual(client.post("/student/login", json=dict(login, password="wrong")).status_code, 401)
                self.assertEqual(client.post("/student/login", json=login).status_code, 200)
                self.assertEqual(client.get("/students").status_code, 401)
                admin = client.post("/login", json=dict(
                    email=os.environ["DEFAULT_ADMIN_EMAIL"],
                    password=os.environ["DEFAULT_ADMIN_PASSWORD"],
                )).json()
                client.headers["Authorization"] = "Bearer " + admin["access_token"]
                self.assertEqual(client.get("/dashboard-stats").json()["active"], 1)
                sample = client.get("/explain/samples").json()["samples"][0]
                client.post("/explain", json=sample).raise_for_status()
                result = client.post("/admin/students/1/assess", json=sample).json()
                self.assertEqual(client.get("/dashboard-stats").json()["pending"], 0)
                student = client.post("/student/login", json=login).json()
                client.headers["Authorization"] = "Bearer " + student["access_token"]
                self.assertIn(client.get("/students").status_code, (401, 403))
                history = client.get("/student/my-assessments").json()["assessments"]
                self.assertEqual(history[0]["prediction_data"], result["prediction"])
                self.assertEqual(client.post("/chat", json={"message": "Study tips"}).json()["mode"], "offline")
