from fastapi import APIRouter, Depends

from app.api.dependencies import require_roles
from app.models.enums import UserRole
from app.models.user import User


router = APIRouter(
    prefix="/patient",
    tags=["Patient"],
)


@router.get("/dashboard")
def get_patient_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    ),
):
    return {
        "message": "Patient dashboard",
        "user_id": current_user.id,
    }