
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


# ---------------------------------------------------------
# Event Management Schemas
# ---------------------------------------------------------

from datetime import datetime, timezone
from decimal import Decimal

from pydantic import field_validator


class EventCreate(BaseModel):
    """
    Validate event creation and update requests.

    Prices use Decimal to avoid unnecessary floating-point
    arithmetic errors during ticket price calculations.
    """

    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    event_datetime: datetime

    ticket_price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2
    )

    available_seats: int = Field(ge=0, strict=True)

    @field_validator("event_datetime")
    @classmethod
    def normalize_datetime(cls, value: datetime) -> datetime:
        """
        Normalize event dates to UTC for consistent storage.

        Timezone information is removed because SQLite stores
        our datetime values without timezone metadata.
        """

        if value.tzinfo is not None:
            value = value.astimezone(timezone.utc)

        return value.replace(tzinfo=None)


class EventResponse(EventCreate):
    """Represent an event returned by the API."""

    id: int

    model_config = ConfigDict(from_attributes=True)


class AddSeatsRequest(BaseModel):
    """Validate requests to increase available seats."""

    seats: int = Field(gt=0, strict=True)


# ---------------------------------------------------------
# Ticket Booking Schemas
# ---------------------------------------------------------

class BookingRequest(BaseModel):
    """
    Validate ticket booking requests.

    Strict integer validation prevents fractional tickets,
    boolean values and numeric strings from being accepted.
    """

    tickets: int = Field(gt=0, strict=True)


class BookingResponse(BaseModel):
    """
    Represent a customer's booking record.

    The total price is stored at booking time and remains
    unchanged when the event ticket price is updated.
    """

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)
