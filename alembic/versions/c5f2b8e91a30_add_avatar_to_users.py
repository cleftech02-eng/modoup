"""add a profile avatar to users

Revision ID: c5f2b8e91a30
Revises: b4e1c9a72f30
Create Date: 2026-12-04
"""

from alembic import op
import sqlalchemy as sa


revision = "c5f2b8e91a30"
down_revision = "b4e1c9a72f30"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("avatar", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "avatar")
