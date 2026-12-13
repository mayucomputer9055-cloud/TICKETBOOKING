
"""
Ticket Booking and Cancellation Tests

Verifies booking validation, seat availability, pricing,
booking ownership and cancellation rules.

Reusable fixtures are provided by conftest.py.
"""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest


@pytest.fixture
def confirmed_booking(client, user_headers, created_event):
    """Create a confirmed booking containing two tickets."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    return response.json()


def get_available_seats(client, headers, event_id):
    """Retrieve the current seat availability of an event."""

    response = client.get(
        "/api/events",
        headers=headers
    )

    assert response.status_code == 200

    for event in response.json():
        if event["id"] == event_id:
            return event["available_seats"]

    pytest.fail("Event was not found")


# ---------------------------------------------------------
# Booking Creation Tests
# ---------------------------------------------------------

def test_book_tickets(
    client, user_headers, created_event
):
    """Verify successful booking and correct seat deduction."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    booking = response.json()

    assert booking["tickets"] == 2
    assert Decimal(str(booking["total_price"])) == Decimal("1000")
    assert booking["status"] == "confirmed"
    assert booking["event_id"] == event_id

    assert get_available_seats(
        client, user_headers, event_id
    ) == 98


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", True])
def test_invalid_ticket_quantity(
    client, user_headers, created_event, tickets
):
    """Reject invalid quantities without modifying seats."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=user_headers
    )

    assert response.status_code == 422

    assert get_available_seats(
        client, user_headers, event_id
    ) == 100


def test_insufficient_seats(
    client, user_headers, created_event
):
    """Prevent booking more tickets than available seats."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 101},
        headers=user_headers
    )

    assert response.status_code == 400

    assert get_available_seats(
        client, user_headers, event_id
    ) == 100


def test_book_without_authentication(client, created_event):
    """Prevent anonymous users from booking tickets."""

    event_id = created_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


def test_book_nonexistent_event(client, user_headers):
    """Reject booking requests for nonexistent events."""

    response = client.post(
        "/api/events/99999/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 404


def test_book_past_event(
    client, admin_headers, user_headers, event_data
):
    """Prevent bookings after an event has started."""

    past_date = datetime.now(timezone.utc) - timedelta(days=1)

    event_data["event_datetime"] = past_date.isoformat()

    response = client.post(
        "/api/events",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 201

    event_id = response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 400


# ---------------------------------------------------------
# Booking History Tests
# ---------------------------------------------------------

def test_my_bookings(
    client, user_headers, confirmed_booking
):
    """Return bookings belonging to the authenticated user."""

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert response.json()[0]["id"] == confirmed_booking["id"]


def test_booking_history_privacy(
    client, admin_headers, confirmed_booking
):
    """Prevent users from viewing another user's bookings."""

    response = client.get(
        "/api/bookings/me",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_booking_price_is_preserved(
    client, admin_headers, user_headers,
    event_data, created_event, confirmed_booking
):
    """Preserve the original price after an event price changes."""

    event_id = created_event["id"]

    event_data["ticket_price"] = 750
    event_data["available_seats"] = 98

    response = client.put(
        f"/api/events/{event_id}",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    booking = response.json()[0]

    assert Decimal(str(booking["total_price"])) == Decimal("1000")


# ---------------------------------------------------------
# Booking Cancellation Tests
# ---------------------------------------------------------

def test_cancel_booking(
    client, user_headers, created_event, confirmed_booking
):
    """Cancel a booking and restore its reserved seats."""

    booking_id = confirmed_booking["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    assert get_available_seats(
        client, user_headers, created_event["id"]
    ) == 100


def test_double_cancellation(
    client, user_headers, created_event, confirmed_booking
):
    """Prevent cancelled bookings from restoring seats twice."""

    booking_id = confirmed_booking["id"]

    url = f"/api/bookings/{booking_id}/cancel"

    first_response = client.post(
        url, headers=user_headers
    )

    second_response = client.post(
        url, headers=user_headers
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400

    assert get_available_seats(
        client, user_headers, created_event["id"]
    ) == 100


def test_cancel_another_users_booking(
    client, admin_headers, user_headers,
    created_event, confirmed_booking
):
    """Only the booking owner may cancel their reservation."""

    booking_id = confirmed_booking["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=admin_headers
    )

    assert response.status_code == 403

    assert get_available_seats(
        client, user_headers, created_event["id"]
    ) == 98


def test_cancel_after_event_starts(
    client, admin_headers, user_headers,
    event_data, created_event, confirmed_booking
):
    """Prevent cancellation after the event has started."""

    event_id = created_event["id"]
    booking_id = confirmed_booking["id"]

    past_date = datetime.now(timezone.utc) - timedelta(days=1)

    event_data["event_datetime"] = past_date.isoformat()
    event_data["available_seats"] = 98

    response = client.put(
        f"/api/events/{event_id}",
        json=event_data,
        headers=admin_headers
    )

    assert response.status_code == 200

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 400
