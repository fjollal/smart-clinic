
from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import require_roles

from app.models.enums import UserRole
from app.models.user import User

from app.schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorStatusUpdate,
    DoctorResponse,
    DoctorPublicResponse,
)

from app.services.doctor_service import (
    create_doctor,
    get_doctors,
    get_doctor_by_id,
    update_doctor,
    update_doctor_status,
    build_doctor_response,
)


router = APIRouter(tags=["Doctors"])


# -----------------------------------------
# PUBLIC ENDPOINTS
# -----------------------------------------

@router.get(
    "/doctors",
    response_model=list[DoctorPublicResponse],
)
def list_public_doctors(
    specialization_id: int | None = Query(
        default=None,
        gt=0,
    ),
    available_only: bool = False,
    db: Session = Depends(get_db),
):
    return get_doctors(
        db,
        specialization_id=specialization_id,
        public_only=True,
        available_only=available_only,
    )


@router.get(
    "/doctors/{doctor_id}",
    response_model=DoctorPublicResponse,
)
def get_public_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
):
    return get_doctor_by_id(
        db,
        doctor_id,
        public_only=True,
    )


# -----------------------------------------
# ADMIN ENDPOINTS
# -----------------------------------------

@router.post(
    "/admin/doctors",
    response_model=DoctorResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_doctor(
    data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    doctor = create_doctor(db, data)

    return build_doctor_response(doctor)


@router.get(
    "/admin/doctors",
    response_model=list[DoctorResponse],
)
def list_admin_doctors(
    specialization_id: int | None = Query(
        default=None,
        gt=0,
    ),
    available_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    doctors = get_doctors(
        db,
        specialization_id=specialization_id,
        available_only=available_only,
    )

    return [
        build_doctor_response(doctor)
        for doctor in doctors
    ]


@router.get(
    "/admin/doctors/{doctor_id}",
    response_model=DoctorResponse,
)
def get_admin_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    doctor = get_doctor_by_id(db, doctor_id)

    return build_doctor_response(doctor)


@router.patch(
    "/admin/doctors/{doctor_id}",
    response_model=DoctorResponse,
)
def edit_doctor(
    doctor_id: int,
    data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    doctor = update_doctor(
        db,
        doctor_id,
        data,
    )

    return build_doctor_response(doctor)


@router.patch(
    "/admin/doctors/{doctor_id}/status",
    response_model=DoctorResponse,
)
def change_doctor_status(
    doctor_id: int,
    data: DoctorStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    doctor = update_doctor_status(
        db,
        doctor_id,
        data,
    )

    return build_doctor_response(doctor)
