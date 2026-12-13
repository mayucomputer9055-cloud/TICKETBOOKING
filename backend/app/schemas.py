
"""
API Schemas Module

Defines request and response structures using Pydantic.
Schemas validate incoming data and prevent sensitive
database fields from being exposed in API responses.
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegister(BaseModel):
    """Validate incoming user registration information."""

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    """Represent credentials submitted during login."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    """
    Represent publicly accessible user information.

    Password hashes are deliberately excluded to prevent
    accidental exposure of sensitive credentials.
    """

    id: int
    name: str
    email: EmailStr
    role: str

    # Allow Pydantic to read SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """Represent the access token returned after login."""

    access_token: str
    token_type: str = "bearer"
