from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class LessonDraft(Base):
    """Per-student autosaved workspace state for one lesson.

    The backend is authoritative: the client proposes a draft with a base
    version, and the server either accepts it (incrementing the version) or
    rejects it with the current server draft when versions diverge. This keeps
    two devices from silently overwriting each other.
    """

    __tablename__ = "lesson_drafts"

    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_lesson_draft_user_lesson"),
        Index("ix_lesson_drafts_user", "user_id"),
        Index("ix_lesson_drafts_lesson", "lesson_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False
    )

    # JSON payload: list of {path, content} files plus any editor metadata.
    files: Mapped[list | None] = mapped_column(JSON, nullable=True)
    selected_tab: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hints_used: Mapped[list | None] = mapped_column(JSON, nullable=True)

    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, onupdate=_utc_now, nullable=False
    )