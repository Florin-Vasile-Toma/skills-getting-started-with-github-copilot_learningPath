import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        activities["Test Activity"] = {
            "description": "Test",
            "schedule": "Test",
            "max_participants": 2,
            "participants": ["student@example.com", "other@example.com"],
        }

    def tearDown(self):
        del activities["Test Activity"]
        self.client.close()

    def test_unregister_removes_only_requested_participant(self):
        response = self.client.delete(
            "/activities/Test%20Activity/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Test Activity"]["participants"], ["other@example.com"])

    def test_unregister_unknown_participant_returns_404(self):
        response = self.client.delete(
            "/activities/Test%20Activity/signup",
            params={"email": "missing@example.com"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(len(activities["Test Activity"]["participants"]), 2)

    def test_unregister_unknown_activity_returns_404(self):
        response = self.client.delete(
            "/activities/Unknown/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")
