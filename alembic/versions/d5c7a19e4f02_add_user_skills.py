"""add technology skills to the learning profile

Revision ID: d5c7a19e4f02
Revises: c5f2b8e91a30
Create Date: 2026-12-04 03:30:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d5c7a19e4f02"
down_revision: Union[str, None] = "c5f2b8e91a30"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_skills",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("technology", sa.String(length=30), nullable=False),
        sa.Column(
            "completed_lessons",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "total_lessons", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column(
            "progress_percent", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column("level", sa.Integer(), nullable=False, server_default="1"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "progress_percent >= 0 AND progress_percent <= 100",
            name="ck_user_skills_percent_range",
        ),
        sa.CheckConstraint(
            "completed_lessons >= 0",
            name="ck_user_skills_completed_non_negative",
        ),
        sa.CheckConstraint(
            "total_lessons >= 0",
            name="ck_user_skills_total_non_negative",
        ),
        sa.CheckConstraint("level >= 1", name="ck_user_skills_level_positive"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id", "technology", name="uq_user_skills_user_technology"
        ),
    )
    op.create_index(
        "ix_user_skills_user_id", "user_skills", ["user_id"], unique=False
    )
    op.create_index(
        "ix_user_skills_user_technology",
        "user_skills",
        ["user_id", "technology"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_user_skills_user_technology", table_name="user_skills")
    op.drop_index("ix_user_skills_user_id", table_name="user_skills")
    op.drop_table("user_skills")
