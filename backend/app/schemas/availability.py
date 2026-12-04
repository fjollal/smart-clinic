
from datetime import date, datetime

from pydantic import BaseModel


class AppointmentSlotResponse(BaseModel):
    start_time: datetime
    end_time: datetime


class DoctorAvailabilityResponse(BaseModel):
    doctor_id: int

    date: date

    timezone: str

    is_available: bool

    slot_duration_minutes: int | None = None

    total_slots: int = 0

    available_slots: int = 0

    slots: list[AppointmentSlotResponse]
