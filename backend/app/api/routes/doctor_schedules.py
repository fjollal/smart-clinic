
from fastapi import (
    APIRouter,
    Depends,
    Response,
    status,
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import require_roles

from app.models.user import User
from app.models.enums import UserRole

from app.schemas.doctor_schedule import (
    DoctorScheduleCreate,
    DoctorScheduleUpdate,
    DoctorScheduleResponse,
)

from app.services.doctor_schedule_service import (
    get_current_doctor,
    get_doctor_schedules,
    create_schedule,
    update_schedule,
    delete_schedule,
)

router = APIRouter(
    tags=["Doctor Schedules"]
)

# -----------------------------------------
# PUBLIC ENDPOINTS
# -----------------------------------------

@router.get(
    "/doctors/{doctor_id}/schedules",
    response_model=list[DoctorScheduleResponse],
)
def list_public_schedules(
    doctor_id: int,
    db: Session = Depends(get_db),
):
    return get_doctor_schedules(
        db,
        doctor_id,
        public_only=True,
    )

# -----------------------------------------
# DOCTOR ENDPOINTS
# -----------------------------------------

@router.get(
    "/doctor/schedules",
    response_model=list[DoctorScheduleResponse],
)
def list_my_schedules(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.DOCTOR)
    ),
):
    doctor = get_current_doctor(
        db,
        current_user,
    )

    return get_doctor_schedules(
        db,
        doctor.id,
    )

@router.post(
    "/doctor/schedules",
    response_model=DoctorScheduleResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_my_schedule(
    data: DoctorScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.DOCTOR)
    ),
):
    doctor = get_current_doctor(
        db,
        current_user,
    )

    return create_schedule(
        db,
        doctor.id,
        data,
    )

@router.patch(
    "/doctor/schedules/{schedule_id}",
    response_model=DoctorScheduleResponse,
)
def edit_my_schedule(
    schedule_id: int,
    data: DoctorScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.DOCTOR)
    ),
):
    doctor = get_current_doctor(
        db,
        current_user,
    )

    return update_schedule(
        db,
        doctor.id,
        schedule_id,
        data,
    )

@router.delete(
    "/doctor/schedules/{schedule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_my_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.DOCTOR)
    ),
):
    doctor = get_current_doctor(
        db,
        current_user,
    )

    delete_schedule(
        db,
        doctor.id,
        schedule_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )

# -----------------------------------------
# ADMIN ENDPOINTS
# -----------------------------------------

@router.get(
    "/admin/doctors/{doctor_id}/schedules",
    response_model=list[DoctorScheduleResponse],
)
def list_admin_schedules(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    return get_doctor_schedules(
        db,
        doctor_id,
    )

@router.post(
    "/admin/doctors/{doctor_id}/schedules",
    response_model=DoctorScheduleResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_admin_schedule(
    doctor_id: int,
    data: DoctorScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    return create_schedule(
        db,
        doctor_id,
        data,
    )

@router.patch(
    "/admin/doctors/{doctor_id}/schedules/{schedule_id}",
    response_model=DoctorScheduleResponse,
)
def edit_admin_schedule(
    doctor_id: int,
    schedule_id: int,
    data: DoctorScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    return update_schedule(
        db,
        doctor_id,
        schedule_id,
        data,
    )

@router.delete(
    "/admin/doctors/{doctor_id}/schedules/{schedule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_admin_schedule(
    doctor_id: int,
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    delete_schedule(
        db,
        doctor_id,
        schedule_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )