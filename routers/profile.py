from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from database import get_db
from model import Activity, LessonCompletion, User
from schemes.profile import ProfileOut, ProfileUpdate
from schemes.skill import SkillOut
from services import badge_service, skill_service
from services.progress_service import get_dashboard

router = APIRouter(prefix="/profile", tags=["Profile"])

# A compressed 256px avatar data URL is far below this; the limit only stops
# someone from storing a full-resolution photo in the users table.
MAX_AVATAR_CHARS = 500_000
ALLOWED_AVATAR_PREFIXES = (
    "data:image/png;",
    "data:image/jpeg;",
    "data:image/jpg;",
    "data:image/webp;",
    "data:image/gif;",
)


def _skills(db: Session, user: User) -> list[SkillOut]:
    """Recompute the four technology skills and store them on the profile.

    A database created before ``user_skills`` existed would otherwise break the
    whole profile, so the freshly computed values are returned instead of an
    error. The rows are written as soon as the table is present.
    """
    try:
        rows = skill_service.refresh_skills(db, user.id)
        db.commit()
    except SQLAlchemyError:
        db.rollback()

        return [
            SkillOut(**item) for item in skill_service.compute_skills(db, user.id)
        ]

    return [SkillOut.model_validate(row) for row in rows]


def _profile(db: Session, current_user: User) -> ProfileOut:
    awarded = badge_service.evaluate_and_award(db, current_user)

    if awarded:
        db.commit()

    earned = badge_service.user_badges(db, current_user.id)

    return ProfileOut(
        **get_dashboard(db, current_user),
        avatar=current_user.avatar,
        badges=[
            {
                "id": award.badge.id,
                "slug": award.badge.slug,
                "name": award.badge.name,
                "icon": award.badge.icon,
                "earned_at": award.earned_at,
            }
            for award in earned
        ],
        badge_count=len(earned),
        skills=_skills(db, current_user),
    )


@router.get("/skills", response_model=list[SkillOut])
def my_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """The learner's HTML, CSS, JavaScript and Python skill levels."""
    return _skills(db, current_user)


@router.get("/me", response_model=ProfileOut)
def my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _profile(db, current_user)


@router.patch("/me", response_model=ProfileOut)
def update_my_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update the fields a student owns. Today that is only the avatar."""

    # `avatar: null` explicitly clears the picture, so look at which fields the
    # client actually sent instead of only testing for None.
    if "avatar" in data.model_fields_set:
        avatar = (data.avatar or "").strip()

        if avatar and not avatar.startswith(ALLOWED_AVATAR_PREFIXES):
            raise HTTPException(
                status_code=400,
                detail="Avatar must be a PNG, JPEG, WebP or GIF image.",
            )

        if len(avatar) > MAX_AVATAR_CHARS:
            raise HTTPException(
                status_code=400,
                detail="That image is too large. Please choose a smaller one.",
            )

        current_user.avatar = avatar or None
        db.commit()
        db.refresh(current_user)

    return _profile(db, current_user)


@router.delete("/me", status_code=204)
def delete_my_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Permanently delete the signed-in account and everything it owns.

    Most child tables cascade, but ``activities`` and ``lesson_completions``
    are declared NO ACTION, so those rows are removed first.
    """

    db.query(Activity).filter(Activity.user_id == current_user.id).delete()
    db.query(LessonCompletion).filter(
        LessonCompletion.user_id == current_user.id
    ).delete()

    db.delete(current_user)
    db.commit()

    return None
