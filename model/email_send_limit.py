from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class EmailSendLimit(Base):
    """How many transactional emails one address has received in a window.

    The row is keyed by a SHA-256 fingerprint of the normalised address plus the
    mail purpose, never by a user id. Counting an address that has no account is
    what lets the resend endpoint answer identically for registered and
    unregistered emails, so the limit cannot be used to enumerate accounts.
    """

    __tablename__ = "email_send_limits"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    purpose: Mapped[str] = mapped_column(String(30), nullable=False)

    email_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )

    send_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    window_started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    last_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "purpose",
            "email_hash",
            name="uq_email_send_limits_purpose_email",
        ),
    )
