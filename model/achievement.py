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
    from model.user import User

BADGE_CATEGORIES = ("lesson", "phase", "track", "special")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AchievementBadge(Base):
    __tablename__ = "achievement_badges"

    __table_args__ = (
        CheckConstraint(
            "category IN " + str(BADGE_CATEGORIES),
            name="ck_achievement_badges_category",
        ),
        CheckConstraint(
            "xp_reward >= 0", name="ck_achievement_badges_xp_non_negative"
        ),
        Index(
            "ix_achievement_badges_active_order",
            "is_active",
            "order_index",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    slug: Mapped[str] = mapped_column(
        String(80), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    icon: Mapped[str] = mapped_column(String(40), default="award", nullable=False)
    category: Mapped[str] = mapped_column(
        String(20), default="lesson", nullable=False
    )


    criteria: Mapped[dict] = mapped_column(JSON, nullable=False)



    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )

    awards: Mapped[list["UserBadge"]] = relationship(
        "UserBadge", back_populates="badge", cascade="all, delete-orphan"
    )


class UserBadge(Base):
    __tablename__ = "user_badges"

    __table_args__ = (
        UniqueConstraint("user_id", "badge_id", name="uq_user_badge"),
        Index("ix_user_badges_user_earned", "user_id", "earned_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    badge_id: Mapped[int] = mapped_column(
        ForeignKey("achievement_badges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    earned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )

    user: Mapped["User"] = relationship("User")
    badge: Mapped["AchievementBadge"] = relationship(
        "AchievementBadge", back_populates="awards"
    )
