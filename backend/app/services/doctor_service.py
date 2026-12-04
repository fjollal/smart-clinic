
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.core.security import hash_password

from app.models.user import User
from app.models.doctor import Doctor
from app.models.enums import UserRole

from app.schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorStatusUpdate,
    DoctorResponse,
)

from app.services.specialization_service import (
    get_specialization_by_id,
)


def build_doctor_response(
    doctor: Doctor,
) -> DoctorResponse:

    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        first_name=doctor.first_name,
        last_name=doctor.last_name,
        email=doctor.user.email,
        phone=doctor.phone,
        bio=doctor.bio,
        is_active=doctor.user.is_active,
        is_available=doctor.is_available,
        specialization=doctor.specialization,
    )


def get_doctor_by_id(
    db: Session,
    doctor_id: int,
    public_only: bool = False,
) -> Doctor:

    statement = (
        select(Doctor)
        .options(
            joinedload(Doctor.user),
            joinedload(Doctor.specialization),
        )
        .where(Doctor.id == doctor_id)
    )

    if public_only:
        statement = statement.join(Doctor.user).where(
            User.is_active.is_(True)
        )

    doctor = db.scalar(statement)

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found",
        )

    return doctor


def get_doctors(
    db: Session,
    specialization_id: int | None = None,
    public_only: bool = False,
    available_only: bool = False,
) -> list[Doctor]:

    statement = (
        select(Doctor)
        .join(Doctor.user)
        .options(
            joinedload(Doctor.user),
            joinedload(Doctor.specialization),
        )
    )

    if public_only:
        statement = statement.where(
            User.is_active.is_(True)
        )

    if specialization_id is not None:
        statement = statement.where(
            Doctor.specialization_id
            == specialization_id
        )

    if available_only:
        statement = statement.where(
            Doctor.is_available.is_(True),
            User.is_active.is_(True),
        )

    statement = statement.order_by(
        func.lower(Doctor.last_name),
        func.lower(Doctor.first_name),
        Doctor.id,
    )

    return list(db.scalars(statement).all())


def create_doctor(
    db: Session,
    data: DoctorCreate,
) -> Doctor:

    existing_user = db.scalar(
        select(User).where(
            User.email == data.email
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered",
        )

    get_specialization_by_id(
        db,
        data.specialization_id,
    )

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        role=UserRole.DOCTOR,
        is_active=True,
    )

    try:
        db.add(user)
        db.flush()

        doctor = Doctor(
            user_id=user.id,
            specialization_id=data.specialization_id,
            first_name=data.first_name,
            last_name=data.last_name,
            phone=data.phone,
            bio=data.bio,
            is_available=data.is_available,
        )

        db.add(doctor)
        db.commit()

    except IntegrityError:
        db.rollback()

        existing_user = db.scalar(
            select(User).where(
                User.email == data.email
            )
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered",
            )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create doctor",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create doctor",
        )

    db.refresh(doctor)

    return doctor


def update_doctor(
    db: Session,
    doctor_id: int,
    data: DoctorUpdate,
) -> Doctor:

    doctor = get_doctor_by_id(db, doctor_id)

    updates = data.model_dump(exclude_unset=True)

    if "email" in updates:

        email = updates.pop("email")

        existing_user = db.scalar(
            select(User).where(
                User.email == email,
                User.id != doctor.user_id,
            )
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered",
            )

        doctor.user.email = email

    if "specialization_id" in updates:
        get_specialization_by_id(
            db,
            updates["specialization_id"],
        )

    if (
        updates.get("is_available") is True
        and not doctor.user.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Inactive doctor cannot be available",
        )

    for field, value in updates.items():
        setattr(doctor, field, value)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        if data.email is not None:
            existing_user = db.scalar(
                select(User).where(
                    User.email == data.email,
                    User.id != doctor.user_id,
                )
            )

            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email address is already registered",
                )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update doctor",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update doctor",
        )

    db.refresh(doctor)

    return doctor


def update_doctor_status(
    db: Session,
    doctor_id: int,
    data: DoctorStatusUpdate,
) -> Doctor:

    doctor = get_doctor_by_id(db, doctor_id)

    doctor.user.is_active = data.is_active

    if not data.is_active:
        doctor.is_available = False

    try:
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update doctor status",
        )

    db.refresh(doctor)

    return doctor
