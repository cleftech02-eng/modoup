from datetime import date, datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.user import User


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class PlayerStats(Base):
    """Cached counters shown on the player dashboard.

    Every value here is rebuildable from the source tables (completions,
    sessions, activity days, the XP ledger). This table is a cache for cheap
    reads, never the authority for anything.
    """

    __tablename__ = "player_stats"

    __table_args__ = (
        CheckConstraint(
            "total_lessons_completed >= 0",
            name="ck_player_stats_completed_non_negative",
        ),
        CheckConstraint(
            "total_lessons_started >= 0",
            name="ck_player_stats_started_non_negative",
        ),
        CheckConstraint(
            "total_learning_seconds >= 0",
            name="ck_player_stats_seconds_non_negative",
        ),
        CheckConstraint(
            "current_streak >= 0",
            name="ck_player_stats_streak_non_negative",
        ),
        CheckConstraint(
            "longest_streak >= 0",
            name="ck_player_stats_longest_streak_non_negative",
        ),
        CheckConstraint(
            "total_active_days >= 0",
            name="ck_player_stats_active_days_non_negative",
        ),
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    total_lessons_completed: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    #: Populated from lesson sessions in a later phase.
    total_lessons_started: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    #: Accumulated learning time, populated from lesson sessions.
    total_learning_seconds: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    #: Populated from qualifying activity days in a later phase.
    current_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    longest_streak: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    total_active_days: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    last_activity_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    last_completion_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utc_now,
        onupdate=_utc_now,
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="stats",
    )
