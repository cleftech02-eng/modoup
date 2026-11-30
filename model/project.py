"""Reusable project structures: module projects and final projects.

Projects are their own rows, not text embedded in a lesson, so the same
structure can back a module project in one track and be reused elsewhere.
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
    from model.learning import LearningTrack, TrackModule
    from model.lesson import Lesson
    from model.user import User

PROJECT_SUBMISSION_STATUSES = ("submitted", "evaluated", "needs_revision")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    __table_args__ = (
        CheckConstraint("xp_reward >= 0", name="ck_projects_xp_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)



    track_id: Mapped[int | None] = mapped_column(
        ForeignKey("learning_tracks.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    module_id: Mapped[int | None] = mapped_column(
        ForeignKey("track_modules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    lesson_id: Mapped[int | None] = mapped_column(
        ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True, index=True
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)


    objectives: Mapped[list | None] = mapped_column(JSON, nullable=True)
    requirements: Mapped[list | None] = mapped_column(JSON, nullable=True)
    recommended_technologies: Mapped[list | None] = mapped_column(
        JSON, nullable=True
    )
    evaluation_criteria: Mapped[list | None] = mapped_column(JSON, nullable=True)

    submission_format: Mapped[str | None] = mapped_column(Text, nullable=True)


    is_final: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    track: Mapped["LearningTrack | None"] = relationship(
        "LearningTrack", back_populates="projects"
    )
    module: Mapped["TrackModule | None"] = relationship(
        "TrackModule", back_populates="projects"
    )
    lesson: Mapped["Lesson | None"] = relationship("Lesson")
    submissions: Mapped[list["ProjectSubmission"]] = relationship(
        "ProjectSubmission",
        back_populates="project",
        cascade="all, delete-orphan",
    )


class ProjectSubmission(Base):
    __tablename__ = "project_submissions"

    __table_args__ = (
        CheckConstraint(
            "status IN " + str(PROJECT_SUBMISSION_STATUSES),
            name="ck_project_submissions_status",
        ),
        CheckConstraint(
            "score IS NULL OR (score >= 0 AND score <= 100)",
            name="ck_project_submissions_score_range",
        ),
        Index(
            "ix_project_submissions_user_project",
            "user_id",
            "project_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )


    content: Mapped[str] = mapped_column(Text, nullable=False)
    repository_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    live_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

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

    project: Mapped["Project"] = relationship(
        "Project", back_populates="submissions"
    )
    user: Mapped["User"] = relationship("User")
