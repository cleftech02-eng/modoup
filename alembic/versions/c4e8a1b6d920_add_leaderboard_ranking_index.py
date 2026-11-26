"""add leaderboard ranking index

Revision ID: c4e8a1b6d920
Revises: b7d21f4c9a10
Create Date: 2026-11-26

Supports the ranking order used by the leaderboard: HP first, then level,
then XP, then id as the deterministic tie-breaker. Descending on the first
three so the index can be scanned forward in ranking order.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c4e8a1b6d920'
down_revision: Union[str, None] = 'b7d21f4c9a10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        'ix_users_leaderboard',
        'users',
        [
            sa.text('hp DESC'),
            sa.text('level DESC'),
            sa.text('xp DESC'),
            sa.text('id ASC'),
        ],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index('ix_users_leaderboard', table_name='users')
