"""
Database Models Module

Defines the persistent entities used by the Event Ticket
Booking System.

Entities:
    User: Registered users and administrators.
    Event: Event information and ticket availability.
    Booking: Ticket reservations made by users.

Relationships:
    One user can have multiple bookings.
    One event can have multiple bookings.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Numeric,
    CheckConstraint
)

from app.database import Base


def utc_now():
    """
    Return the current UTC timestamp without timezone metadata.

    SQLite does not preserve timezone information in ordinary
    DateTime columns, so timestamps are consistently stored
    as timezone-naive UTC values.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


# --------------------------------------------------
# User Model
# --------------------------------------------------

class User(Base):
    """
    Represent a registered user of the booking system.

    Each user has a unique email address and a securely
    hashed password. Roles distinguish ordinary users
    from administrators.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(255),
        unique=True,
        nullable=False
    )

    # Store only password hashes, never plaintext passwords.
    password_hash = Column(String(255), nullable=False)

    # Public registration must not grant administrator access.
    role = Column(
        String(20),
        default="user",
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=utc_now,
        nullable=False
    )


# --------------------------------------------------
# Event Model
# --------------------------------------------------

class Event(Base):
    """
    Represent an event available for ticket booking.

    Stores event identification, scheduling, pricing
    and remaining ticket availability.
    """

    __tablename__ = "events"

    id = Column(Integer, primary_key=True)

    # A unique business identifier prevents duplicate event codes.
    event_code = Column(
        String(50),
        unique=True,
        nullable=False
    )

    name = Column(String(150), nullable=False)
    venue = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)

    # Event timestamps are stored using the UTC convention.
    event_datetime = Column(DateTime, nullable=False)

    # Decimal-based values are preferred for monetary calculations.
    ticket_price = Column(Numeric(10, 2), nullable=False)

    available_seats = Column(Integer, nullable=False)

    # Database-level constraints provide an additional layer
    # of protection against invalid application data.
    __table_args__ = (
        CheckConstraint("available_seats >= 0"),
        CheckConstraint("ticket_price >= 0"),
    )


# --------------------------------------------------
# Booking Model
# --------------------------------------------------

class Booking(Base):
    """
    Represent a user's ticket reservation for an event.

    Stores the number of tickets, original booking price,
    booking timestamp and current reservation status.
    """

    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)

    # Connect each booking to its owner.
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Connect each booking to its associated event.
    event_id = Column(
        Integer,
        ForeignKey("events.id"),
        nullable=False
    )

    tickets = Column(Integer, nullable=False)

    # Preserve the total price at booking time, even if
    # the administrator changes the event price later.
    total_price = Column(Numeric(12, 2), nullable=False)

    booked_at = Column(
        DateTime,
        default=utc_now,
        nullable=False
    )

    # Cancelled bookings remain available for booking history.
    status = Column(
        String(20),
        default="confirmed",
        nullable=False
    )

    __table_args__ = (
        CheckConstraint("tickets >= 1"),
        CheckConstraint("total_price >= 0"),
    )
