"""Flexible learning content: tracks, modules, ordered lesson activities.

A lesson keeps its existing body (``Lesson.content``) so the current lesson
API and progression rules are untouched. Everything the new interactive
experience needs hangs off it as ordered content blocks in their own table,
which is what lets one lesson mix text, video, code, exercises and quizzes
without storing any of it as an untyped blob.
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
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.lesson import Lesson
    from model.project import Project
    from model.quiz import Quiz
    from model.exercise import Exercise
    from model.realm import Realm


CONTENT_TYPES = ("text", "video", "image", "code", "quiz", "exercise", "project")


CONTENT_STATUSES = ("viewed", "completed")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class LearningTrack(Base):
    """A thematic learning track made of ordered modules."""

    __tablename__ = "learning_tracks"

    __table_args__ = (
        UniqueConstraint("order_index", name="uq_learning_tracks_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(
        String(80), unique=True, nullable=False, index=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )


    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)



    realm_id: Mapped[int | None] = mapped_column(
        ForeignKey("realms.id", ondelete="SET NULL"), nullable=True, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )

    realm: Mapped["Realm | None"] = relationship("Realm")
    modules: Mapped[list["TrackModule"]] = relationship(
        "TrackModule",
        back_populates="track",
        cascade="all, delete-orphan",
        order_by="TrackModule.order_index",
    )
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        back_populates="track",
        cascade="all, delete-orphan",
        order_by="Project.order_index",
    )


class TrackModule(Base):
    """One module inside a track (e.g. "CSS — Styling and Design")."""

    __tablename__ = "track_modules"

    __table_args__ = (
        UniqueConstraint("track_id", "order_index", name="uq_track_module_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    track_id: Mapped[int] = mapped_column(
        ForeignKey("learning_tracks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    track: Mapped["LearningTrack"] = relationship(
        "LearningTrack", back_populates="modules"
    )
    lessons: Mapped[list["Lesson"]] = relationship(
        "Lesson",
        back_populates="module",
        order_by="Lesson.order_index",
    )
    projects: Mapped[list["Project"]] = relationship(
        "Project",
        back_populates="module",
    )


class LessonContent(Base):
    """One ordered learning activity inside a lesson.

    ``content_type`` decides which of the typed columns apply. That keeps the
    structure honest: a text block has ``body``, a video block has
    ``video_url``/``duration_seconds``, a code block has ``language`` and
    ``code``, and quiz/exercise/project blocks point at their own table.
    """

    __tablename__ = "lesson_contents"

    __table_args__ = (
        UniqueConstraint(
            "lesson_id", "order_index", name="uq_lesson_content_order"
        ),
        CheckConstraint(
            "content_type IN " + str(CONTENT_TYPES),
            name="ck_lesson_contents_type",
        ),
        CheckConstraint(
            "order_index >= 0", name="ck_lesson_contents_order_non_negative"
        ),
        Index(
            "ix_lesson_contents_lesson_order",
            "lesson_id",
            "order_index",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content_type: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )


    body: Mapped[str | None] = mapped_column(Text, nullable=True)


    media_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    alt_text: Mapped[str | None] = mapped_column(String(300), nullable=True)


    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    captions_url: Mapped[str | None] = mapped_column(String(500), nullable=True)


    language: Mapped[str | None] = mapped_column(String(40), nullable=True)
    code: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_output: Mapped[str | None] = mapped_column(Text, nullable=True)


    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)


    extra_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    quiz_id: Mapped[int | None] = mapped_column(
        ForeignKey("quizzes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    exercise_id: Mapped[int | None] = mapped_column(
        ForeignKey("exercises.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    project_id: Mapped[int | None] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )

    lesson: Mapped["Lesson"] = relationship(
        "Lesson", back_populates="contents"
    )
    quiz: Mapped["Quiz | None"] = relationship("Quiz")
    exercise: Mapped["Exercise | None"] = relationship("Exercise")
    project: Mapped["Project | None"] = relationship("Project")
    progress: Mapped[list["ContentProgress"]] = relationship(
        "ContentProgress",
        back_populates="content",
        cascade="all, delete-orphan",
    )


class ContentProgress(Base):
    """Per-student state for one content block (opened, watched, completed)."""

    __tablename__ = "content_progress"

    __table_args__ = (
        UniqueConstraint(
            "user_id", "content_id", name="uq_content_progress_user_content"
        ),
        CheckConstraint(
            "status IN " + str(CONTENT_STATUSES),
            name="ck_content_progress_status",
        ),
        CheckConstraint(
            "progress_seconds >= 0",
            name="ck_content_progress_seconds_non_negative",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content_id: Mapped[int] = mapped_column(
        ForeignKey("lesson_contents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(20), default="viewed", nullable=False
    )
    progress_seconds: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, onupdate=_utc_now, nullable=False
    )

    content: Mapped["LessonContent"] = relationship(
        "LessonContent", back_populates="progress"
    )
