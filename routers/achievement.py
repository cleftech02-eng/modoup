"""Achievement badges: the catalogue and the student's earned badges."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database import get_db
from model import User
from schemes.exam import BadgeOut, EarnedBadgeOut
from services import badge_service

router = APIRouter(prefix="/achievements", tags=["Achievements"])


@router.get("", response_model=list[BadgeOut])
def badge_catalogue(db: Session = Depends(get_db)):
    """Every badge that can be earned, with what unlocks it."""
    return [
        BadgeOut(
            id=badge.id,
            slug=badge.slug,
            name=badge.name,
            description=badge.description,
            icon=badge.icon,
            category=badge.category,
        )
        for badge in badge_service.badge_catalogue(db)
    ]


@router.get("/me", response_model=list[EarnedBadgeOut])
def my_badges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Badges this student has earned, with the award date."""


    awarded = badge_service.evaluate_and_award(db, current_user)

    if awarded:
        db.commit()

    return [
        EarnedBadgeOut(
            id=award.badge.id,
            slug=award.badge.slug,
            name=award.badge.name,
            description=award.badge.description,
            icon=award.badge.icon,
            category=award.badge.category,
            earned_at=award.earned_at,
        )
        for award in badge_service.user_badges(db, current_user.id)
    ]
