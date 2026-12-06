
"""merge admin and email delivery migrations

Revision ID: ff81bfca53e8
Revises: a1b2c3d4e5f6, cf38f504238d
Create Date: 2026-12-06 14:57:56.086660

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = 'ff81bfca53e8'
down_revision: Union[str, None] = ('a1b2c3d4e5f6', 'cf38f504238d')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
