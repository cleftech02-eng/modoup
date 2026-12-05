"""add lesson drafts table

Revision ID: 71d2435bfa04
Revises: d5c7a19e4f02
Create Date: 2026-12-04 15:28:02.887168

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "71d2435bfa04"
down_revision: Union[str, None] = "d5c7a19e4f02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "lesson_drafts",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            sa.Integer(),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("files", sa.JSON(), nullable=True),
        sa.Column("selected_tab", sa.String(255), nullable=True),
        sa.Column("hints_used", sa.JSON(), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.UniqueConstraint(
            "user_id", "lesson_id", name="uq_lesson_draft_user_lesson"
        ),
    )
    op.create_index(
        "ix_lesson_drafts_user", "lesson_drafts", ["user_id"]
    )
    op.create_index(
        "ix_lesson_drafts_lesson", "lesson_drafts", ["lesson_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_lesson_drafts_lesson", table_name="lesson_drafts")
    op.drop_index("ix_lesson_drafts_user", table_name="lesson_drafts")
    op.drop_table("lesson_drafts")
