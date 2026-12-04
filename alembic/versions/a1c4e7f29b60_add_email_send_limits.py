"""add persistent email send limits

Adds ``email_send_limits``, the table that enforces the five verification
emails per address per 24 hours rule and the password-reset throttle.

Purely additive: no existing table, column or row is changed. The counter is
keyed by a SHA-256 fingerprint of the address so unregistered addresses are
counted too and the resend endpoint cannot be used to enumerate accounts.

Revision ID: a1c4e7f29b60
Revises: 77ad8f58b158
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1c4e7f29b60"
down_revision: Union[str, None] = "77ad8f58b158"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "email_send_limits",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("purpose", sa.String(length=30), nullable=False),
        sa.Column("email_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "send_count",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
        sa.Column(
            "window_started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "last_sent_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "purpose",
            "email_hash",
            name="uq_email_send_limits_purpose_email",
        ),
    )
    op.create_index(
        op.f("ix_email_send_limits_id"),
        "email_send_limits",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_email_send_limits_email_hash"),
        "email_send_limits",
        ["email_hash"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_email_send_limits_email_hash"),
        table_name="email_send_limits",
    )
    op.drop_index(
        op.f("ix_email_send_limits_id"),
        table_name="email_send_limits",
    )
    op.drop_table("email_send_limits")
