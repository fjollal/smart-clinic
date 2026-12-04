
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import require_roles
from app.models.enums import UserRole
from app.models.user import User

from app.schemas.specialization import (
    SpecializationCreate,
    SpecializationUpdate,
    SpecializationResponse,
)

from app.services.specialization_service import (
    get_specializations,
    get_specialization_by_id,
    create_specialization,
    update_specialization,
)


router = APIRouter(
    tags=["Specializations"]
)


@router.get(
    "/specializations",
    response_model=list[SpecializationResponse]
)
def list_specializations(
    db: Session = Depends(get_db)
):
    return get_specializations(db)


@router.get(
    "/specializations/{specialization_id}",
    response_model=SpecializationResponse
)
def get_specialization(
    specialization_id: int,
    db: Session = Depends(get_db)
):
    return get_specialization_by_id(
        db,
        specialization_id
    )


@router.post(
    "/admin/specializations",
    response_model=SpecializationResponse,
    status_code=status.HTTP_201_CREATED
)
def add_specialization(
    data: SpecializationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):
    return create_specialization(db, data)


@router.put(
    "/admin/specializations/{specialization_id}",
    response_model=SpecializationResponse
)
def edit_specialization(
    specialization_id: int,
    data: SpecializationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):
    return update_specialization(
        db,
        specialization_id,
        data
    )
