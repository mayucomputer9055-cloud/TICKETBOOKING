
"""
Pytest Configuration Module

Provides reusable fixtures for automated API testing.
Each test uses an isolated temporary SQLite database
to protect actual application data.
"""

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app import models

from datetime import datetime, timedelta, timezone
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


@pytest.fixture
def client(tmp_path):
    """
    Provide an isolated API client for each test.

    Args:
        tmp_path: Temporary directory provided by Pytest.

    Yields:
        TestClient: API client connected to a test database.
    """

    # Create a separate database for the current test.
    database_path = tmp_path / "test_booking.db"

    test_engine = create_engine(
        f"sqlite:///{database_path.as_posix()}",
        connect_args={"check_same_thread": False}
    )

    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(connection, record):
        """Maintain referential integrity during testing."""
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Configure sessions specifically for the test database.
    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False
    )

    # Initialize all tables before executing the test.
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        """Provide a test session instead of a real session."""
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    # Redirect API database operations to the test database.
    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    try:
        yield test_client

    finally:
        # Release resources and restore normal dependencies.
        test_client.close()
        app.dependency_overrides.pop(get_db, None)
        test_engine.dispose()
