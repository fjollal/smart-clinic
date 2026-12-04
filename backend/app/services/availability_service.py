
from datetime import (
    date,
    datetime,
    timedelta,
    time,
)

from fastapi import HTTPException, status

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import CLINIC_TIMEZONE

from app.models.appointment import Appointment
from app.models.doctor_schedule import DoctorSchedule
from app.models.enums import AppointmentStatus

from app.schemas.availability import (
    AppointmentSlotResponse,
    DoctorAvailabilityResponse,
)

from app.services.doctor_service import (
    get_doctor_by_id,
)

from app.utils.datetime_utils import (
    CLINIC_TZ,
    get_clinic_now,
    to_utc,
)

from app.utils.appointment_utils import (
    appointments_overlap,
)


def get_doctor_availability(
    db: Session,
    doctor_id: int,
    appointment_date: date,
) -> DoctorAvailabilityResponse:

    now = get_clinic_now()

    # Validate appointment date
    if appointment_date < now.date():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Appointment date cannot be in the past",
        )

    # Validate doctor
    doctor = get_doctor_by_id(
        db,
        doctor_id,
        public_only=True,
    )

    # Check doctor availability
    if not doctor.is_available:
        return DoctorAvailabilityResponse(
            doctor_id=doctor_id,
            date=appointment_date,
            timezone=CLINIC_TIMEZONE,
            is_available=False,
            slots=[],
        )

    # Retrieve active working schedule
    schedule = db.scalar(
        select(DoctorSchedule).where(
            DoctorSchedule.doctor_id == doctor_id,
            DoctorSchedule.day_of_week
            == appointment_date.weekday(),
            DoctorSchedule.is_active.is_(True),
        )
    )

    # Doctor is not working on selected day
    if schedule is None:
        return DoctorAvailabilityResponse(
            doctor_id=doctor_id,
            date=appointment_date,
            timezone=CLINIC_TIMEZONE,
            is_available=False,
            slots=[],
        )

    # Convert working hours into local datetimes
    working_start = datetime.combine(
        appointment_date,
        schedule.start_time,
        tzinfo=CLINIC_TZ,
    )

    working_end = datetime.combine(
        appointment_date,
        schedule.end_time,
        tzinfo=CLINIC_TZ,
    )

    slot_duration = timedelta(
        minutes=schedule.slot_duration_minutes
    )

    # Use UTC for interval comparisons
    working_start_utc = to_utc(working_start)
    working_end_utc = to_utc(working_end)
    now_utc = to_utc(now)

    # Retrieve appointments overlapping working hours
    appointments = list(
        db.scalars(
            select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.status
                != AppointmentStatus.CANCELLED,
                Appointment.start_time
                < working_end_utc,
                Appointment.end_time
                > working_start_utc,
            )
        ).all()
    )

    slots = []

    total_slots = 0

    current_start = working_start_utc

    # Generate appointment slots
    while (
        current_start + slot_duration
        <= working_end_utc
    ):

        current_end = (
            current_start + slot_duration
        )

        total_slots += 1

        # Skip elapsed appointment slots
        if current_start <= now_utc:
            current_start = current_end
            continue

        # Check appointment conflicts
        has_conflict = any(
            appointments_overlap(
                current_start,
                current_end,
                appointment.start_time,
                appointment.end_time,
            )
            for appointment in appointments
        )

        if not has_conflict:
            slots.append(
                AppointmentSlotResponse(
                    start_time=current_start.astimezone(
                        CLINIC_TZ
                    ),
                    end_time=current_end.astimezone(
                        CLINIC_TZ
                    ),
                )
            )

        current_start = current_end

    return DoctorAvailabilityResponse(
        doctor_id=doctor_id,
        date=appointment_date,
        timezone=CLINIC_TIMEZONE,
        is_available=bool(slots),
        slot_duration_minutes=(
            schedule.slot_duration_minutes
        ),
        total_slots=total_slots,
        available_slots=len(slots),
        slots=slots,
    )
