
from fastapi import HTTPException, status

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.doctor import Doctor
from app.models.user import User
from app.models.doctor_schedule import DoctorSchedule

from app.schemas.doctor_schedule import (
    DoctorScheduleCreate,
    DoctorScheduleUpdate,
    validate_schedule_range,
)

from app.services.doctor_service import (
    get_doctor_by_id,
)


def get_current_doctor(
    db: Session,
    user: User,
) -> Doctor:

    doctor = db.scalar(
        select(Doctor).where(
            Doctor.user_id == user.id
        )
    )

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor profile not found",
        )

    return doctor


def get_doctor_schedules(
    db: Session,
    doctor_id: int,
    public_only: bool = False,
) -> list[DoctorSchedule]:

    get_doctor_by_id(
        db,
        doctor_id,
        public_only=public_only,
    )

    statement = select(DoctorSchedule).where(
        DoctorSchedule.doctor_id == doctor_id
    )

    if public_only:
        statement = statement.where(
            DoctorSchedule.is_active.is_(True)
        )

    statement = statement.order_by(
        DoctorSchedule.day_of_week
    )

    return list(db.scalars(statement).all())


def get_schedule_by_id(
    db: Session,
    doctor_id: int,
    schedule_id: int,
) -> DoctorSchedule:

    schedule = db.scalar(
        select(DoctorSchedule).where(
            DoctorSchedule.id == schedule_id,
            DoctorSchedule.doctor_id == doctor_id,
        )
    )

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schedule not found",
        )

    return schedule


def ensure_unique_schedule_day(
    db: Session,
    doctor_id: int,
    day_of_week: int,
    exclude_schedule_id: int | None = None,
):

    statement = select(DoctorSchedule).where(
        DoctorSchedule.doctor_id == doctor_id,
        DoctorSchedule.day_of_week == day_of_week,
    )

    if exclude_schedule_id is not None:
        statement = statement.where(
            DoctorSchedule.id != exclude_schedule_id
        )

    existing_schedule = db.scalar(statement)

    if existing_schedule:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A schedule already exists for this day",
        )


def handle_schedule_integrity_error(
    db: Session,
    error: IntegrityError,
):

    db.rollback()

    constraint_name = getattr(
        getattr(error.orig, "diag", None),
        "constraint_name",
        None,
    )

    if constraint_name == "uq_doctor_schedule_day":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A schedule already exists for this day",
        )

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Failed to save doctor schedule",
    )


def create_schedule(
    db: Session,
    doctor_id: int,
    data: DoctorScheduleCreate,
) -> DoctorSchedule:

    get_doctor_by_id(db, doctor_id)

    ensure_unique_schedule_day(
        db,
        doctor_id,
        data.day_of_week,
    )

    schedule = DoctorSchedule(
        doctor_id=doctor_id,
        **data.model_dump(),
    )

    try:
        db.add(schedule)
        db.commit()

    except IntegrityError as error:
        handle_schedule_integrity_error(db, error)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create schedule",
        )

    db.refresh(schedule)

    return schedule


def update_schedule(
    db: Session,
    doctor_id: int,
    schedule_id: int,
    data: DoctorScheduleUpdate,
) -> DoctorSchedule:

    schedule = get_schedule_by_id(
        db,
        doctor_id,
        schedule_id,
    )

    updates = data.model_dump(
        exclude_unset=True
    )

    day_of_week = updates.get(
        "day_of_week",
        schedule.day_of_week,
    )

    start_time = updates.get(
        "start_time",
        schedule.start_time,
    )

    end_time = updates.get(
        "end_time",
        schedule.end_time,
    )

    slot_duration_minutes = updates.get(
        "slot_duration_minutes",
        schedule.slot_duration_minutes,
    )

    try:
        validate_schedule_range(
            start_time,
            end_time,
            slot_duration_minutes,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )

    ensure_unique_schedule_day(
        db,
        doctor_id,
        day_of_week,
        exclude_schedule_id=schedule.id,
    )

    for field, value in updates.items():
        setattr(schedule, field, value)

    try:
        db.commit()

    except IntegrityError as error:
        handle_schedule_integrity_error(db, error)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update schedule",
        )

    db.refresh(schedule)

    return schedule


def delete_schedule(
    db: Session,
    doctor_id: int,
    schedule_id: int,
) -> None:

    schedule = get_schedule_by_id(
        db,
        doctor_id,
        schedule_id,
    )

    try:
        db.delete(schedule)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete schedule",
        )
