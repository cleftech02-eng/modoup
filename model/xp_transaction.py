from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.user import User


class XpTransaction(Base):
    """Immutable ledger of every XP award.

    ``(user_id, source_type, source_id)`` is unique, so one source can never be
    paid twice. Retries, duplicate requests and replays are therefore harmless
    at the database level rather than relying on a Python ``if``.
    """

    __tablename__ = "xp_transactions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "source_type",
            "source_id",
            name="uq_xp_transaction_source",
        ),
        CheckConstraint(
            "amount <> 0",
            name="ck_xp_transaction_amount_nonzero",
        ),
        Index(
            "ix_xp_transactions_user_created",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    #: Signed amount, so corrections stay possible. Awards are positive.
    amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    #: What paid this XP: "lesson", "realm", "quest", "achievement", ...
    source_type: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    #: Identifier within that source (lesson id, realm id, cycle number, ...).
    source_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="xp_transactions",
    )
