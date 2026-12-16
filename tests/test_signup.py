import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class SignupTests(unittest.TestCase):
    def setUp(self):
        activity_patch = patch.dict(
            activities, {"Test Activity": {"participants": []}}
        )
        activity_patch.start()
        self.addCleanup(activity_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_new_student_can_sign_up(self):
        response = self.client.post(
            "/activities/Test Activity/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            activities["Test Activity"]["participants"], ["student@example.com"]
        )

    def test_duplicate_signup_is_rejected_without_adding_student(self):
        participants = activities["Test Activity"]["participants"]
        participants.append("student@example.com")

        response = self.client.post(
            "/activities/Test Activity/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"detail": "Student is already signed up for this activity"},
        )
        self.assertEqual(participants, ["student@example.com"])

    def test_unknown_activity_returns_not_found(self):
        response = self.client.post(
            "/activities/Unknown Activity/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})

    def test_student_can_unregister_without_removing_other_participants(self):
        activities["Test Activity"]["participants"].extend(
            ["student+club@example.com", "other@example.com"]
        )

        response = self.client.delete(
            "/activities/Test Activity/unregister",
            params={"email": "student+club@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Unregistered student+club@example.com from Test Activity"},
        )
        self.assertEqual(
            self.client.get("/activities").json()["Test Activity"]["participants"],
            ["other@example.com"],
        )

    def test_unregister_unknown_student_does_not_change_participants(self):
        activities["Test Activity"]["participants"].append("other@example.com")

        response = self.client.delete(
            "/activities/Test Activity/unregister",
            params={"email": "unknown@example.com"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"detail": "Student is not signed up for this activity"},
        )
        self.assertEqual(
            activities["Test Activity"]["participants"], ["other@example.com"]
        )

    def test_unregister_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Unknown Activity/unregister",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
