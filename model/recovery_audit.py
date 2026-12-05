from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class RecoveryAudit(Base):
    """One administrator-assisted recovery event.

    The recovery code itself is never stored here; only the fact that a
    recovery was authorised, by whom, and why. This supports auditing without
    exposing secrets.
    """

    __tablename__ = "recovery_audits"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    admin_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    reason: Mapped[str] = mapped_column(Text, nullable=False)

    verification_method: Mapped[str] = mapped_column(
        String(64), nullable=False
    )

    verification_notes: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    verification_confirmed: Mapped[bool] = mapped_column(
        nullable=False, default=True
    )

    client_ip: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user = relationship("User", foreign_keys=[user_id])
    admin = relationship("User", foreign_keys=[admin_user_id])
