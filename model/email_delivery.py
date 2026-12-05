from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class EmailDeliveryEvent(Base):
    __tablename__ = "email_delivery_events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    email_type: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    brevo_message_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    recipient_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)

    status: Mapped[str] = mapped_column(String(64), nullable=False, default="accepted", index=True)
    last_event: Mapped[str | None] = mapped_column(String(64), nullable=True)
    event_ts: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
