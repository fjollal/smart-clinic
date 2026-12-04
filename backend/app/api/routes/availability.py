
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.availability import (
    DoctorAvailabilityResponse,
)

from app.services.availability_service import (
    get_doctor_availability,
)


router = APIRouter(
    tags=["Appointment Availability"]
)


@router.get(
    "/doctors/{doctor_id}/availability",
    response_model=DoctorAvailabilityResponse,
)
def get_availability(
    doctor_id: int,
    appointment_date: date = Query(
        ...,
        alias="date",
        description="Appointment date in YYYY-MM-DD format",
    ),
    db: Session = Depends(get_db),
):

    return get_doctor_availability(
        db,
        doctor_id,
        appointment_date,
    )
