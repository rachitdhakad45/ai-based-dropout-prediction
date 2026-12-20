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
            "DATABASE_URL": os.getenv("PORTAL_TEST_DATABASE_URL", ""),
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
                self.assertEqual(client.get("/students").json()["students"][0]["email"], login["email"])
                for query in ("cs", "qa01", "test student"):
                    rows = client.get("/students/search", params={"q": query}).json()["students"]
                    self.assertEqual(rows[0]["email"], login["email"])
                    self.assertNotIn("password_hash", rows[0])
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

                # Each visitor has their own database, including when IDs overlap.
                real = admin["access_token"]
                def switch(token):
                    client.headers["Authorization"] = "Bearer " + token

                def start(role):
                    response = client.post("/demo/start/" + role).raise_for_status()
                    token = response.json()["access_token"]
                    switch(token)
                    return token

                first = start("admin")
                self.assertEqual(client.get("/dashboard-stats").json()["total_students"], 25)
                client.post("/students", json={"name": "Demo Only", "roll_number": "QA01"}).raise_for_status()
                client.post("/admin/students/1/assess", json=sample).raise_for_status()
                self.assertEqual(client.get("/dashboard-stats").json()["total_students"], 26)
                start("admin")
                self.assertEqual(client.get("/dashboard-stats").json()["total_students"], 25)
                start("student")
                self.assertEqual(client.get("/student/me").json()["roll_number"], "DEMO001")
                self.assertEqual(client.get("/student/my-assessments").json()["total_assessments"], 1)
                self.assertEqual(client.get("/students").status_code, 401)
                self.assertEqual(client.post("/student/register", json=registration).status_code, 403)
                with patch("api.main.groq_client") as groq:
                    create = groq.chat.completions.create
                    choice = create.return_value.choices[0]
                    choice.message.content = "Try a short practice exam."
                    choice.finish_reason = "stop"
                    for expected in ["groq", "groq", "groq", "offline"]:
                        reply = client.post("/chat", json={"message": "Study tips"})
                        self.assertEqual(reply.json()["mode"], expected)
                    self.assertEqual(create.call_count, 3)
                switch(first)
                client.post("/demo/end").raise_for_status()
                self.assertEqual(client.get("/students").status_code, 401)
                switch(real)
                self.assertEqual(client.get("/dashboard-stats").json()["total_students"], 1)
