
"""
Database Configuration Module

Responsible for configuring the SQLite database connection,
creating database sessions and managing their lifecycle.

SQLAlchemy is used as the Object Relational Mapper (ORM)
between the Python application and the SQLite database.
"""

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase


# --------------------------------------------------
# Database Configuration
# --------------------------------------------------

# Use an absolute path so the database location remains
# consistent regardless of the current working directory.
DB_PATH = Path(__file__).resolve().parent.parent / "event_booking.db"

DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"


# --------------------------------------------------
# Database Engine
# --------------------------------------------------

# FastAPI may execute synchronous endpoints in different
# threads, so SQLite's same-thread restriction is disabled.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    """
    Enable foreign key enforcement for every SQLite connection.

    This prevents records from referencing nonexistent users
    or events and helps maintain database integrity.
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# --------------------------------------------------
# Session Configuration
# --------------------------------------------------

# Each request receives its own database session.
# Transactions must be committed explicitly.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    """Base class inherited by all SQLAlchemy database models."""

    pass


# --------------------------------------------------
# Database Dependency
# --------------------------------------------------

def get_db():
    """
    Provide a database session to an API endpoint.

    Yields:
        Session: An active SQLAlchemy database session.

    The session is closed after the request completes,
    even if an exception occurs during processing.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
