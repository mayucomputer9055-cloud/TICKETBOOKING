
"""
Event Management API Tests

Tests administrative authorization, event creation,
validation, searching, updating, deletion and seat management.

All tests operate on isolated temporary databases.
"""

from datetime import datetime, timedelta, timezone

import pytest

from app.main import app
from app.database import get_db
from app.models import User


@pytest.fixture
def admin_headers(client):
    """Create an administrator and return authentication headers."""

    credentials = {
        "email": "admin@example.com",
        "password": "AdminPassword123"
    }

    response = client.post(
        "/api/auth/register",
        json={"name": "Test Admin", **credentials}
    )

    assert response.status_code == 201

    # Promote the test account directly in the isolated database.
    session = app.dependency_overrides[get_db]()
    db = next(session)

    try:
        user = db.get(User, response.json()["id"])
        user.role = "admin"
        db.commit()
    finally:
        session.close()

    response = client.post("/api/auth/login", json=credentials)
    assert response.status_code == 200

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


@pytest.fixture
def user_headers(client):
    """Create an ordinary user and return authentication headers."""

    credentials = {
        "email": "customer@example.com",
        "password": "CustomerPassword123"
    }

    response = client.post(
        "/api/auth/register",
        json={"name": "Test Customer", **credentials}
    )

    assert response.status_code == 201

    response = client.post("/api/auth/login", json=credentials)
    assert response.status_code == 200

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


@pytest.fixture
def event_data():
    """Generate valid event information with a future date."""

    future_date = datetime.now(timezone.utc) + timedelta(days=10)

    return {
        "event_code": "EVT001",
        "name": "Technology Conference",
        "venue": "Ahmedabad",
        "category": "Technology",
        "event_datetime": future_date.isoformat(),
        "ticket_price": 500,
        "available_seats": 100
    }


@pytest.fixture
def created_event(client, admin_headers, event_data):
    """Create an event for tests requiring an existing record."""

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 201

    return response.json()


def test_create_event(client, admin_headers, event_data):
    """Allow administrators to create valid events."""

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT001"
    assert response.json()["available_seats"] == 100


def test_create_event_without_token(client, event_data):
    """Reject unauthenticated event creation requests."""

    response = client.post("/api/events", json=event_data)

    assert response.status_code == 401


def test_user_cannot_create_event(client, user_headers, event_data):
    """Prevent ordinary users from performing admin operations."""

    response = client.post(
        "/api/events",
        json=event_data,
        headers=user_headers
    )

    assert response.status_code == 403


def test_duplicate_event_code(
    client, admin_headers, event_data, created_event
):
    """Reject events containing an existing event code."""

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "field,value",
    [
        ("ticket_price", -500),
        ("available_seats", -10)
    ]
)
def test_invalid_event_data(
    client, admin_headers, event_data, field, value
):
    """Reject negative prices and seat quantities."""

    event_data[field] = value

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 422


def test_list_events(client, user_headers, created_event):
    """Return upcoming events to authenticated users."""

    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_events(client, user_headers, created_event):
    """Find events matching the supplied search criteria."""

    response = client.get(
        "/api/events/search",
        params={"name": "Technology", "venue": "Ahmedabad"},
        headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_event(
    client, admin_headers, event_data, created_event
):
    """Allow administrators to update event information."""

    event_data["name"] = "Updated Conference"
    event_id = created_event["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Conference"


def test_delete_event(client, admin_headers, created_event):
    """Allow administrators to delete an unbooked event."""

    event_id = created_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers
    )

    assert response.status_code == 204


def test_add_seats(client, admin_headers, created_event):
    """Increase available seats by the requested quantity."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 150


def test_invalid_add_seats(client, admin_headers, created_event):
    """Reject non-positive seat additions."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": -10},
        headers=admin_headers
    )

    assert response.status_code == 422
