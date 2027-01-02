import pytest
from fastapi.testclient import TestClient

import src.app as backend


@pytest.fixture
def client(monkeypatch):
    activities = {
        "Test Activity": {
            "description": "A test activity",
            "schedule": "Mondays",
            "max_participants": 2,
            "participants": ["existing@example.com"],
        },
        "Full Activity": {
            "description": "A full activity",
            "schedule": "Tuesdays",
            "max_participants": 1,
            "participants": ["other@example.com"],
        },
    }
    monkeypatch.setattr(backend, "activities", activities)
    with TestClient(backend.app) as test_client:
        yield test_client


def test_list_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Test Activity"] == {
        "description": "A test activity",
        "schedule": "Mondays",
        "max_participants": 2,
        "participants": ["existing@example.com"],
    }
    assert set(response.json()) == {"Test Activity", "Full Activity"}


def test_signup_adds_participant(client):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Signed up new@example.com for Test Activity"}
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "existing@example.com",
        "new@example.com",
    ]


def test_signup_rejects_duplicate(client):
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "existing@example.com"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "existing@example.com"
    ]


def test_signup_rejects_full_activity(client):
    response = client.post(
        "/activities/Full%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Activity is full"
    assert client.get("/activities").json()["Full Activity"]["participants"] == [
        "other@example.com"
    ]


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
