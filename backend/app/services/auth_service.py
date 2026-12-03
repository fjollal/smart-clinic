
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.patient import Patient
from app.models.enums import UserRole

from app.schemas.auth import RegisterRequest, LoginRequest

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)


def register_patient(
    db: Session,
    data: RegisterRequest,
) -> User:

    existing_user = db.scalar(
        select(User).where(User.email == data.email)
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered",
        )

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        role=UserRole.PATIENT,
        is_active=True,
    )

    try:
        db.add(user)
        db.flush()

        patient = Patient(
            user_id=user.id,
            first_name=data.first_name,
            last_name=data.last_name,
        )

        db.add(patient)
        db.commit()

    except IntegrityError:
        db.rollback()

        existing_user = db.scalar(
            select(User).where(User.email == data.email)
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered",
            )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register patient",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register patient",
        )

    db.refresh(user)

    return user



def authenticate_user(
    db: Session,
    data: LoginRequest,
) -> str:

    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    if not user or not verify_password(
        data.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    return create_access_token(
        subject=str(user.id)
    )

