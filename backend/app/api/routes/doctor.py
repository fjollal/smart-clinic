from fastapi import APIRouter, Depends

from app.api.dependencies import require_roles
from app.models.enums import UserRole
from app.models.user import User


router = APIRouter(
    prefix="/doctor",
    tags=["Doctor"],
)


@router.get("/dashboard")
def get_doctor_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.DOCTOR)
    ),
):
    return {
        "message": "Doctor dashboard",
        "user_id": current_user.id,
    }