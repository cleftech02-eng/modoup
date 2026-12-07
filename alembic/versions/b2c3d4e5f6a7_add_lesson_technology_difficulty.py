"""add lesson technology and difficulty fields

Revision ID: b2c3d4e5f6a7
Revises: ff81bfca53e8
Create Date: 2026-12-07
"""

from alembic import op
import sqlalchemy as sa


revision = "b2c3d4e5f6a7"
down_revision = "ff81bfca53e8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("lessons", sa.Column("technology", sa.String(length=50), nullable=True))
    op.add_column("lessons", sa.Column("difficulty", sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column("lessons", "difficulty")
    op.drop_column("lessons", "technology")

