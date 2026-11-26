
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    Boolean,
    CheckConstraint,
    Index,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint("hp >= 0", name="ck_users_hp_non_negative"),
        CheckConstraint("max_hp > 0", name="ck_users_max_hp_positive"),
        CheckConstraint("hp <= max_hp", name="ck_users_hp_within_max"),
        # Serves the leaderboard ordering: hp, then level, then xp, then id.
        Index(
            "ix_users_leaderboard",
            text("hp DESC"),
            text("level DESC"),
            text("xp DESC"),
            text("id ASC"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    full_name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        index=True,
    )

    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Email verification
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # Google authentication
    google_id: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        nullable=True,
    )

    auth_provider: Mapped[str] = mapped_column(
        String(20),
        default="local",
        nullable=False,
    )

    current_realm_id: Mapped[int | None] = mapped_column(
        ForeignKey("realms.id"),
        nullable=True,
    )

    hp: Mapped[int] = mapped_column(
        Integer,
        default=100,
    )

    level: Mapped[int] = mapped_column(
        Integer,
        default=1,
    )

    #: Total earned XP. Written only through the xp_transactions ledger.
    xp: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    #: Ceiling for hp. HP is health, not progress: it starts full and is lost
    #: through gameplay, never earned by completing lessons.
    max_hp: Mapped[int] = mapped_column(
        Integer,
        default=100,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    # Relationships
    current_realm = relationship(
        "Realm",
        back_populates="users",
    )

    completions = relationship(
        "LessonCompletion",
        back_populates="user",
    )

    activities = relationship(
        "Activity",
        back_populates="user",
    )

    xp_transactions = relationship(
        "XpTransaction",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    stats = relationship(
        "PlayerStats",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
