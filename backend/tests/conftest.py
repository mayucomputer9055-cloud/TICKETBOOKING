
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
