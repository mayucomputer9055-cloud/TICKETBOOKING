
"""
Authentication API Tests

Verifies registration, input validation, duplicate account
prevention, login and role-based security.

Each test uses an isolated database provided by conftest.py.
Tests follow the Arrange-Act-Assert pattern.
"""


def test_register_user(client):
    """Verify successful registration without exposing passwords."""

    # Arrange
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "TestPassword123"
    }

    # Act
    response = client.post("/api/auth/register", json=user_data)

    # Assert
    assert response.status_code == 201

    data = response.json()

    assert data["email"] == user_data["email"]
    assert data["role"] == "user"
    assert "password" not in data
    assert "password_hash" not in data


def test_duplicate_email_registration(client):
    """Prevent multiple accounts using the same email address."""

    user_data = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "TestPassword123"
    }

    # Register the original account.
    first_response = client.post(
        "/api/auth/register", json=user_data
    )

    assert first_response.status_code == 201

    # Attempt to register the same email again.
    response = client.post("/api/auth/register", json=user_data)

    assert response.status_code == 409


def test_registration_with_invalid_email(client):
    """Reject registration requests containing invalid emails."""

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "invalid-email",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


def test_login_successfully(client):
    """Return a JWT access token for valid credentials."""

    user_data = {
        "name": "Test User",
        "email": "login@example.com",
        "password": "TestPassword123"
    }

    # Create an account before attempting authentication.
    registration = client.post(
        "/api/auth/register", json=user_data
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": user_data["email"],
            "password": user_data["password"]
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_login_with_invalid_credentials(client):
    """Reject authentication when the password is incorrect."""

    user_data = {
        "name": "Test User",
        "email": "login@example.com",
        "password": "TestPassword123"
    }

    registration = client.post(
        "/api/auth/register", json=user_data
    )

    assert registration.status_code == 201

    # Attempt login using an incorrect password.
    response = client.post(
        "/api/auth/login",
        json={
            "email": user_data["email"],
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_registration_cannot_grant_admin_role(client):
    """Prevent privilege escalation during public registration."""

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "admin@example.com",
            "password": "TestPassword123",
            "role": "admin"
        }
    )

    # Public registration must always create ordinary users.
    assert response.status_code == 201
    assert response.json()["role"] == "user"
