
"""
Security Module

Provides password hashing, JWT access token management,
user authentication and role-based authorization.

Plaintext passwords must never be stored in the database.
"""

import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from pwdlib import PasswordHash
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User


# Use an environment-provided secret in deployed environments.
# The random fallback is suitable for local development, but
# tokens become invalid whenever the application restarts.
SECRET_KEY = os.getenv("JWT_SECRET") or secrets.token_hex(32)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Use the recommended Argon2 password hashing configuration.
password_hasher = PasswordHash.recommended()

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """Convert a plaintext password into a secure hash."""

    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check whether a password matches its stored hash."""

    return password_hasher.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    """
    Generate a signed JWT identifying an authenticated user.

    Tokens expire automatically after the configured duration.
    """

    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expiration
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> User:
    """
    Validate the supplied JWT and retrieve its associated user.

    Protected endpoints use this dependency to identify
    the authenticated requester.
    """

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise unauthorized

    user = db.get(User, user_id)

    if user is None:
        raise unauthorized

    return user


def require_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Restrict administrative operations to authorized users.

    The role is retrieved from the database rather than
    trusting role information supplied by the frontend.
    """

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Administrator access required"
        )

    return current_user
