from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database import get_db
from model import User
from schemes.profile import ProfileOut
from services.progress_service import get_dashboard

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/me", response_model=ProfileOut)
def my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """The whole player dashboard in one request."""
    return ProfileOut(**get_dashboard(db, current_user))
