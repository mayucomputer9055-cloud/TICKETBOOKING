
"""
Ticket Booking Router

Exposes authenticated REST endpoints for ticket booking,
customer booking history and cancellation.

Business rules are delegated to the booking service
to keep the API layer focused on request handling.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import BookingRequest, BookingResponse
from app.security import get_current_user
from app.services import booking_service


router = APIRouter(
    prefix="/api",
    tags=["Bookings"]
)


# ---------------------------------------------------------
# 1. Reserve Tickets
# ---------------------------------------------------------

@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book_event(
    event_id: int,
    booking_data: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Reserve tickets for the authenticated customer."""

    return booking_service.book_tickets(
        db=db,
        user_id=current_user.id,
        event_id=event_id,
        tickets=booking_data.tickets
    )


# ---------------------------------------------------------
# 2. View Personal Bookings
# ---------------------------------------------------------

@router.get(
    "/bookings/me",
    response_model=list[BookingResponse]
)
def my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Return the authenticated customer's booking history."""

    return booking_service.get_user_bookings(
        db=db,
        user_id=current_user.id
    )


# ---------------------------------------------------------
# 3. Cancel Reservation
# ---------------------------------------------------------

@router.post(
    "/bookings/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel_reservation(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel a reservation belonging to the current user."""

    return booking_service.cancel_booking(
        db=db,
        user_id=current_user.id,
        booking_id=booking_id
    )
