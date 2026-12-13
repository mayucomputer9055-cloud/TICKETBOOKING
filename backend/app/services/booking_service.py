
"""
Ticket Booking Service

Contains business logic for ticket reservations,
customer booking history and booking cancellations.

Database transactions ensure that booking records
and seat availability remain consistent.
"""

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Event, Booking, utc_now


# ---------------------------------------------------------
# Ticket Reservation
# ---------------------------------------------------------

def book_tickets(
    db: Session,
    user_id: int,
    event_id: int,
    tickets: int
) -> Booking:
    """
    Reserve tickets for an upcoming event.

    Seat deduction and booking creation are performed
    within the same database transaction.
    """

    try:
        # Deduct seats only when the event is upcoming
        # and sufficient tickets are still available.
        statement = update(Event).where(
            Event.id == event_id,
            Event.event_datetime > utc_now(),
            Event.available_seats >= tickets
        ).values(
            available_seats=Event.available_seats - tickets
        )

        result = db.execute(statement)

        # A failed conditional update leaves seats unchanged.
        if result.rowcount == 0:

            event = db.get(Event, event_id)

            if event is None:
                raise HTTPException(
                    status_code=404,
                    detail="Event not found"
                )

            if event.event_datetime <= utc_now():
                raise HTTPException(
                    status_code=400,
                    detail="Event has already started"
                )

            raise HTTPException(
                status_code=400,
                detail="Insufficient available seats"
            )

        # Read the ticket price within the same transaction.
        event = db.get(Event, event_id)

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=event.ticket_price * tickets,
            booked_at=utc_now(),
            status="confirmed"
        )

        db.add(booking)

        # Persist both the reservation and seat deduction.
        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        # Undo uncommitted changes if any operation fails.
        db.rollback()
        raise


# ---------------------------------------------------------
# Customer Booking History
# ---------------------------------------------------------

def get_user_bookings(
    db: Session,
    user_id: int
) -> list[Booking]:
    """
    Retrieve bookings belonging to a specific customer.

    Both confirmed and cancelled bookings are included
    to preserve the customer's transaction history.
    """

    return db.query(Booking).filter(
        Booking.user_id == user_id
    ).order_by(
        Booking.booked_at.desc()
    ).all()


# ---------------------------------------------------------
# Booking Cancellation
# ---------------------------------------------------------

def cancel_booking(
    db: Session,
    user_id: int,
    booking_id: int
) -> Booking:
    """
    Cancel a confirmed booking before its event starts.

    Only the booking owner can cancel the reservation.
    The reserved seats are restored in the same transaction.
    """

    try:
        # Restrict cancellation to confirmed bookings
        # belonging to the user and an upcoming event.
        upcoming_events = select(Event.id).where(
            Event.event_datetime > utc_now()
        )

        statement = update(Booking).where(
            Booking.id == booking_id,
            Booking.user_id == user_id,
            Booking.status == "confirmed",
            Booking.event_id.in_(upcoming_events)
        ).values(
            status="cancelled"
        )

        result = db.execute(statement)

        # Determine why the cancellation was rejected.
        if result.rowcount == 0:

            booking = db.get(Booking, booking_id)

            if booking is None:
                raise HTTPException(
                    status_code=404,
                    detail="Booking not found"
                )

            if booking.user_id != user_id:
                raise HTTPException(
                    status_code=403,
                    detail="You do not own this booking"
                )

            if booking.status == "cancelled":
                raise HTTPException(
                    status_code=400,
                    detail="Booking is already cancelled"
                )

            raise HTTPException(
                status_code=400,
                detail="Event has already started"
            )

        booking = db.get(Booking, booking_id)

        # Restore seats using an atomic database update.
        restore_seats = update(Event).where(
            Event.id == booking.event_id
        ).values(
            available_seats=(
                Event.available_seats + booking.tickets
            )
        )

        db.execute(restore_seats)

        # Save cancellation and restored seats together.
        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise
