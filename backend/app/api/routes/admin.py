from fastapi import APIRouter, Depends

from app.api.dependencies import require_roles
from app.models.enums import UserRole
from app.models.user import User


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


@router.get("/dashboard")
def get_admin_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    return {
        "message": "Admin dashboard",
        "user_id": current_user.id,
    }