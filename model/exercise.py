"""Practical exercises and the work students submit for them.

Submissions are stored, never executed. There is no code runner here on
purpose: nothing the student sends is evaluated by the application server.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.lesson import Lesson
    from model.user import User

SUBMISSION_STATUSES = ("submitted", "evaluated", "needs_revision")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Exercise(Base):
    __tablename__ = "exercises"

    __table_args__ = (
        CheckConstraint("max_score > 0", name="ck_exercises_max_score_positive"),
        CheckConstraint("xp_reward >= 0", name="ck_exercises_xp_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    lesson_id: Mapped[int | None] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), nullable=True, index=True
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(40), nullable=True)
    starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    submission_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)

    max_score: Mapped[int] = mapped_column(Integer, default=100, nullable=False)

    evaluation_criteria: Mapped[list | None] = mapped_column(JSON, nullable=True)

    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    lesson: Mapped["Lesson | None"] = relationship(
        "Lesson", back_populates="exercises"
    )
    submissions: Mapped[list["ExerciseSubmission"]] = relationship(
        "ExerciseSubmission",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )


class ExerciseSubmission(Base):
    __tablename__ = "exercise_submissions"

    __table_args__ = (
        CheckConstraint(
            "status IN " + str(SUBMISSION_STATUSES),
            name="ck_exercise_submissions_status",
        ),
        CheckConstraint(
            "score IS NULL OR (score >= 0 AND score <= 100)",
            name="ck_exercise_submissions_score_range",
        ),
        Index(
            "ix_exercise_submissions_user_exercise",
            "user_id",
            "exercise_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )


    content: Mapped[str] = mapped_column(Text, nullable=False)
    repository_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    language: Mapped[str | None] = mapped_column(String(40), nullable=True)

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), default="submitted", nullable=False
    )
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    exercise: Mapped["Exercise"] = relationship(
        "Exercise", back_populates="submissions"
    )
    user: Mapped["User"] = relationship("User")
