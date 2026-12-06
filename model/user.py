
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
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

    # Required for every account created through the API. Nullable at the
    # database level only so accounts that predate usernames stay valid; the
    # migration backfills them. Stored lowercase so login is unambiguous.
    username: Mapped[str | None] = mapped_column(
        String(32),
        unique=True,
        index=True,
        nullable=True,
    )

    # Email is optional: learners can register with just a username.
    email: Mapped[str | None] = mapped_column(
        String(150),
        unique=True,
        index=True,
        nullable=True,
    )

    # Optional communication preferences. These default to false so existing
    # and new accounts are not silently subscribed to non-essential email.
    notify_lesson_completion: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )
    notify_achievements: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )
    notify_milestones: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )
    notify_reminders: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )
    subscribe_announcements: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )
    email_unsubscribe_token: Mapped[str | None] = mapped_column(
        String(64),
        unique=True,
        nullable=True,
        index=True,
    )

    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )


    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )



    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # Optional differentiated administrator role. NULL means a regular learner.
    # Existing boolean admins are treated as "super_admin".
    admin_role: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
        default=None,
    )

    # Suspension / soft-deletion support. Suspended accounts cannot sign in.
    is_suspended: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
    )

    suspended_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    suspended_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Bumped after a password recovery so every token issued earlier stops
    # working. Tokens carry this value in their "ver" claim; older tokens
    # without the claim are treated as version 0.
    token_version: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False,
    )


    # Profile picture stored as a small image data URL (see PATCH /profile/me).
    avatar: Mapped[str | None] = mapped_column(Text, nullable=True)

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

    # The track the student registered for on the realm map. Choosing a realm
    # stores the matching track here so the choice survives sign-out.
    selected_track_id: Mapped[int | None] = mapped_column(
        ForeignKey("learning_tracks.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    hp: Mapped[int] = mapped_column(
        Integer,
        default=100,
    )

    level: Mapped[int] = mapped_column(
        Integer,
        default=1,
    )


    xp: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )



    max_hp: Mapped[int] = mapped_column(
        Integer,
        default=100,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )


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

    # Technology skill levels (HTML, CSS, JavaScript, Python) kept on the
    # learning profile for the lesson path and the planned chat tutor.
    skills = relationship(
        "UserSkill",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="UserSkill.technology",
    )

    @property
    def has_email(self) -> bool:
        """Whether an email address is on file (it is optional)."""

        return bool(self.email)
