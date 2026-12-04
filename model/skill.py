from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.user import User

TECHNOLOGIES = ("HTML", "CSS", "JavaScript", "Python")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UserSkill(Base):
    """One technology on a learner's profile.

    The row is derived from completed lessons (see
    :mod:`services.skill_service`) and stored so later features, such as the
    planned chat tutor, can read a learner's skill levels without replaying
    every completion.
    """

    __tablename__ = "user_skills"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "technology",
            name="uq_user_skills_user_technology",
        ),
        CheckConstraint(
            "progress_percent >= 0 AND progress_percent <= 100",
            name="ck_user_skills_percent_range",
        ),
        CheckConstraint(
            "completed_lessons >= 0",
            name="ck_user_skills_completed_non_negative",
        ),
        CheckConstraint(
            "total_lessons >= 0",
            name="ck_user_skills_total_non_negative",
        ),
        CheckConstraint("level >= 1", name="ck_user_skills_level_positive"),
        Index("ix_user_skills_user_technology", "user_id", "technology"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # HTML, CSS, JavaScript or Python - see model.TECHNOLOGIES.
    technology: Mapped[str] = mapped_column(String(30), nullable=False)

    completed_lessons: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    total_lessons: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    progress_percent: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, onupdate=_utc_now, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="skills")
