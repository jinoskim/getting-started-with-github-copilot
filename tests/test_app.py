import copy

import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(app_module, "activities", copy.deepcopy(app_module.activities))
    return TestClient(app_module.app)


def test_given_home_page_when_requested_then_redirects_to_static_index(client: TestClient) -> None:
    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_given_activities_when_requested_then_returns_activity_data(client: TestClient) -> None:
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_given_registered_participant_when_unregistered_then_removes_participant(
    client: TestClient,
) -> None:
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert email not in client.get("/activities").json()[activity_name]["participants"]


def test_given_unknown_activity_when_unregistered_then_returns_not_found(
    client: TestClient,
) -> None:
    # Act
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.com"},
    )

    # Assert
    assert response.status_code == 404


def test_given_unregistered_email_when_unregistered_then_returns_not_found(
    client: TestClient,
) -> None:
    # Act
    response = client.delete(
        "/activities/Chess%20Club/signup",
        params={"email": "student@example.com"},
    )

    # Assert
    assert response.status_code == 404


def test_given_duplicate_signup_when_submitted_then_returns_bad_request(
    client: TestClient,
) -> None:
    # Arrange
    activity_path = "/activities/Chess%20Club/signup"
    email = "new-student@example.com"
    client.post(activity_path, params={"email": email})

    # Act
    response = client.post(activity_path, params={"email": email})

    # Assert
    assert response.status_code == 400


def test_given_missing_email_when_signing_up_then_returns_validation_error(
    client: TestClient,
) -> None:
    # Act
    response = client.post("/activities/Chess%20Club/signup")

    # Assert
    assert response.status_code == 422


def test_given_unknown_activity_when_signing_up_then_returns_not_found(
    client: TestClient,
) -> None:
    # Act
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.com"},
    )

    # Assert
    assert response.status_code == 404


def test_given_new_participant_when_signed_up_then_appears_in_activity_data(
    client: TestClient,
) -> None:
    # Arrange
    activity_name = "Chess Club"
    email = "new-student@example.com"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert email in client.get("/activities").json()[activity_name]["participants"]
