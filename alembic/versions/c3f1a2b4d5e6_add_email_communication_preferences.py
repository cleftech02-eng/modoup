"""Add email communication preference columns to users.

Revision ID: c3f1a2b4d5e6
Revises: eb441ce84504
Create Date: 2026-12-05
"""

from alembic import op
import sqlalchemy as sa


revision = "c3f1a2b4d5e6"
down_revision = "eb441ce84504"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "notify_lesson_completion",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "notify_achievements",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "notify_milestones",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "notify_reminders",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "subscribe_announcements",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )
    op.add_column(
        "users",
        sa.Column("email_unsubscribe_token", sa.String(length=64), nullable=True),
    )
    op.create_index(
        "ix_users_email_unsubscribe_token",
        "users",
        ["email_unsubscribe_token"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_users_email_unsubscribe_token", table_name="users")
    op.drop_column("users", "email_unsubscribe_token")
    op.drop_column("users", "subscribe_announcements")
    op.drop_column("users", "notify_reminders")
    op.drop_column("users", "notify_milestones")
    op.drop_column("users", "notify_achievements")
    op.drop_column("users", "notify_lesson_completion")