
"""
Authentication Router

Provides REST endpoints for user registration and login.

Registration creates ordinary user accounts, while login
validates credentials and issues JWT access tokens.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User
from app.schemas import UserRegister, UserLogin
from app.schemas import UserResponse, TokenResponse
from app.security import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """
    Register a new user with a unique email address.

    Public registration always creates an ordinary user.
    Administrator privileges cannot be requested here.
    """

    # Normalize emails to prevent case-based duplicate accounts.
    email = user_data.email.lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )

    new_user = User(
        name=user_data.name,
        email=email,
        password_hash=hash_password(user_data.password),
        role="user"
    )

    db.add(new_user)

    try:
        db.commit()

    except IntegrityError:
        # Handle concurrent attempts to register the same email.
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )

    db.refresh(new_user)

    return new_user


@router.post(
    "/login",
    response_model=TokenResponse
)
def login_user(
    credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Authenticate a registered user and issue an access token.

    A generic error message avoids revealing whether a
    particular email address exists in the database.
    """

    user = db.query(User).filter(
        User.email == credentials.email.lower()
    ).first()

    if user is None or not verify_password(
        credentials.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return TokenResponse(
        access_token=create_access_token(user.id)
    )
