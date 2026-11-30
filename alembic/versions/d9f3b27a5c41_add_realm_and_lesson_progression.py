"""add realm and lesson progression

Revision ID: d9f3b27a5c41
Revises: c4e8a1b6d920
Create Date: 2026-11-26

Gives realms an explicit map order, availability, a prerequisite and a
completion reward, and gives lessons prerequisites, required/published flags
and their own XP reward.

Existing rows are backfilled so nothing becomes unreachable: every current
realm is ordered by id and available, every current lesson is required,
published and pays the 10 XP it paid before this revision.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa



revision: str = 'd9f3b27a5c41'
down_revision: Union[str, None] = 'c4e8a1b6d920'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.add_column(
        'realms',
        sa.Column('order_index', sa.Integer(), nullable=True),
    )
    op.add_column(
        'realms',
        sa.Column('image_url', sa.String(length=255), nullable=True),
    )
    op.add_column(
        'realms',
        sa.Column(
            'is_available',
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )
    op.add_column(
        'realms',
        sa.Column('prerequisite_realm_id', sa.Integer(), nullable=True),
    )
    op.add_column(
        'realms',
        sa.Column(
            'xp_reward',
            sa.Integer(),
            nullable=False,
            server_default='0',
        ),
    )

    op.create_foreign_key(
        'fk_realms_prerequisite_realm',
        'realms',
        'realms',
        ['prerequisite_realm_id'],
        ['id'],
        ondelete='SET NULL',
    )


    op.execute(
        """
        UPDATE realms AS r
        SET order_index = ordered.position
        FROM (
            SELECT id, ROW_NUMBER() OVER (ORDER BY id) AS position
            FROM realms
        ) AS ordered
        WHERE r.id = ordered.id
        """
    )

    op.alter_column(
        'realms',
        'order_index',
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.create_unique_constraint(
        'uq_realms_order_index',
        'realms',
        ['order_index'],
    )

    op.alter_column('realms', 'is_available', server_default=None)
    op.alter_column('realms', 'xp_reward', server_default=None)


    op.add_column(
        'lessons',
        sa.Column('description', sa.Text(), nullable=True),
    )
    op.add_column(
        'lessons',
        sa.Column('prerequisite_lesson_id', sa.Integer(), nullable=True),
    )
    op.add_column(
        'lessons',
        sa.Column(
            'is_required',
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )
    op.add_column(
        'lessons',
        sa.Column(
            'is_published',
            sa.Boolean(),
            nullable=False,
            server_default=sa.true(),
        ),
    )
    op.add_column(
        'lessons',
        sa.Column(
            'xp_reward',
            sa.Integer(),
            nullable=False,
            server_default='10',
        ),
    )

    op.create_foreign_key(
        'fk_lessons_prerequisite_lesson',
        'lessons',
        'lessons',
        ['prerequisite_lesson_id'],
        ['id'],
        ondelete='SET NULL',
    )

    op.alter_column('lessons', 'is_required', server_default=None)
    op.alter_column('lessons', 'is_published', server_default=None)
    op.alter_column('lessons', 'xp_reward', server_default=None)


def downgrade() -> None:
    op.drop_constraint(
        'fk_lessons_prerequisite_lesson',
        'lessons',
        type_='foreignkey',
    )
    op.drop_column('lessons', 'xp_reward')
    op.drop_column('lessons', 'is_published')
    op.drop_column('lessons', 'is_required')
    op.drop_column('lessons', 'prerequisite_lesson_id')
    op.drop_column('lessons', 'description')

    op.drop_constraint('uq_realms_order_index', 'realms', type_='unique')
    op.drop_constraint(
        'fk_realms_prerequisite_realm',
        'realms',
        type_='foreignkey',
    )
    op.drop_column('realms', 'xp_reward')
    op.drop_column('realms', 'prerequisite_realm_id')
    op.drop_column('realms', 'is_available')
    op.drop_column('realms', 'image_url')
    op.drop_column('realms', 'order_index')
