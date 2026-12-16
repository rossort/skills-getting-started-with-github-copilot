from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def activity_data():
    test_activities = {
        "Test Activity": {
            "description": "Practice teamwork and learn new skills",
            "schedule": "Mondays, 3:30 PM - 4:30 PM",
            "max_participants": 10,
            "participants": [],
        },
        "Other Activity": {
            "description": "Explore creative projects",
            "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
            "max_participants": 8,
            "participants": ["other@example.com"],
        },
    }
    with patch.dict(activities, test_activities, clear=True):
        yield test_activities


@pytest.fixture
def client(activity_data):
    with TestClient(app) as test_client:
        yield test_client
