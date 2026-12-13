"""
Application Entry Point

Initializes the FastAPI application, creates database tables
during startup and registers application routers.

This module connects the individual backend components
without containing their business logic.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routers import auth, events, bookings

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown operations.

    Create database tables if they do not already exist.
    Existing database records are preserved.
    """

    Base.metadata.create_all(bind=engine)

    yield


# Initialize the main FastAPI application.
app = FastAPI(
    title="Event Ticket Booking System",
    description=(
        "REST API for event management, ticket booking "
        "and user authentication."
    ),
    version="1.0.0",
    lifespan=lifespan
)


# Register application-specific API routers.
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    """
    Check whether the backend application is responding.

    Returns:
        dict: Current application health status.
    """

    return {"status": "ok"}
