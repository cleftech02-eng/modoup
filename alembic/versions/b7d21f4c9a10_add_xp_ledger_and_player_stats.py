"""add xp ledger, player stats and split hp from xp

Revision ID: b7d21f4c9a10
Revises: 822f1dd82b95
Create Date: 2026-11-26

Splits the overloaded hp/level pair. HP becomes real health bounded by max_hp;
xp becomes the progress counter that drives level.

Existing lesson completions are backfilled into the ledger keyed exactly as
future awards ("lesson" / <lesson_id>), so the ledger's unique constraint makes
a second payment for the same lesson impossible for all time.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b7d21f4c9a10'
down_revision: Union[str, None] = '822f1dd82b95'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Duplicated on purpose: a migration must not import application code that can
# change underneath it. Keep these in sync with services.progress_service.
XP_PER_LEVEL = 100
LESSON_XP_DEFAULT = 10


def upgrade() -> None:
    op.create_table(
        'xp_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Integer(), nullable=False),
        sa.Column('source_type', sa.String(length=40), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint(
            'user_id',
            'source_type',
            'source_id',
            name='uq_xp_transaction_source',
        ),
        sa.CheckConstraint(
            'amount <> 0',
            name='ck_xp_transaction_amount_nonzero',
        ),
    )
    op.create_index(
        op.f('ix_xp_transactions_id'),
        'xp_transactions',
        ['id'],
        unique=False,
    )
    op.create_index(
        op.f('ix_xp_transactions_user_id'),
        'xp_transactions',
        ['user_id'],
        unique=False,
    )
    op.create_index(
        'ix_xp_transactions_user_created',
        'xp_transactions',
        ['user_id', 'created_at'],
        unique=False,
    )

    op.create_table(
        'player_stats',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('total_lessons_completed', sa.Integer(), nullable=False),
        sa.Column('total_lessons_started', sa.Integer(), nullable=False),
        sa.Column('total_learning_seconds', sa.Integer(), nullable=False),
        sa.Column('current_streak', sa.Integer(), nullable=False),
        sa.Column('longest_streak', sa.Integer(), nullable=False),
        sa.Column('total_active_days', sa.Integer(), nullable=False),
        sa.Column('last_activity_date', sa.Date(), nullable=True),
        sa.Column('last_completion_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('user_id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.CheckConstraint(
            'total_lessons_completed >= 0',
            name='ck_player_stats_completed_non_negative',
        ),
        sa.CheckConstraint(
            'total_lessons_started >= 0',
            name='ck_player_stats_started_non_negative',
        ),
        sa.CheckConstraint(
            'total_learning_seconds >= 0',
            name='ck_player_stats_seconds_non_negative',
        ),
        sa.CheckConstraint(
            'current_streak >= 0',
            name='ck_player_stats_streak_non_negative',
        ),
        sa.CheckConstraint(
            'longest_streak >= 0',
            name='ck_player_stats_longest_streak_non_negative',
        ),
        sa.CheckConstraint(
            'total_active_days >= 0',
            name='ck_player_stats_active_days_non_negative',
        ),
    )

    # --- users: xp + max_hp -------------------------------------------------
    # server_default so the columns can be added to a populated table; the
    # default is dropped afterwards to match the models, which set values in
    # Python.
    op.add_column(
        'users',
        sa.Column('xp', sa.Integer(), nullable=False, server_default='0'),
    )
    op.add_column(
        'users',
        sa.Column('max_hp', sa.Integer(), nullable=False, server_default='100'),
    )

    # HP never meant health before this revision, so start everybody at full.
    op.execute("UPDATE users SET hp = max_hp")

    op.create_check_constraint(
        'ck_users_hp_non_negative',
        'users',
        'hp >= 0',
    )
    op.create_check_constraint(
        'ck_users_max_hp_positive',
        'users',
        'max_hp > 0',
    )
    op.create_check_constraint(
        'ck_users_hp_within_max',
        'users',
        'hp <= max_hp',
    )

    # --- backfill -----------------------------------------------------------
    # One ledger row per historical completion, keyed exactly like future
    # awards ("lesson" / lesson_id), so replays can never be paid twice.
    op.execute(
        f"""
        INSERT INTO xp_transactions
            (user_id, amount, source_type, source_id, created_at)
        SELECT user_id, {LESSON_XP_DEFAULT}, 'lesson', lesson_id, completed_at
        FROM lesson_completions
        ON CONFLICT (user_id, source_type, source_id) DO NOTHING
        """
    )

    # Totals come from the ledger rather than a guess.
    op.execute(
        """
        UPDATE users
        SET xp = ledger.total
        FROM (
            SELECT user_id, SUM(amount) AS total
            FROM xp_transactions
            GROUP BY user_id
        ) AS ledger
        WHERE users.id = ledger.user_id
        """
    )

    # Level is derived from XP. This preserves the level players already saw,
    # which was 1 + (completed_lessons * 10) // 100.
    op.execute(
        f"UPDATE users SET level = GREATEST(1, 1 + xp / {XP_PER_LEVEL})"
    )

    op.alter_column('users', 'xp', server_default=None)
    op.alter_column('users', 'max_hp', server_default=None)

    # --- player_stats rows for existing players -----------------------------
    op.execute(
        """
        INSERT INTO player_stats
            (user_id, total_lessons_completed, total_lessons_started,
             total_learning_seconds, current_streak, longest_streak,
             total_active_days, last_activity_date, last_completion_at,
             updated_at)
        SELECT
            u.id,
            COALESCE(c.completed, 0),
            0,
            0,
            0,
            0,
            0,
            NULL,
            c.last_completed_at,
            NOW()
        FROM users AS u
        LEFT JOIN (
            SELECT user_id,
                   COUNT(*) AS completed,
                   MAX(completed_at) AS last_completed_at
            FROM lesson_completions
            GROUP BY user_id
        ) AS c ON c.user_id = u.id
        """
    )


def downgrade() -> None:
    op.drop_table('player_stats')

    op.drop_index(
        'ix_xp_transactions_user_created',
        table_name='xp_transactions',
    )
    op.drop_index(
        op.f('ix_xp_transactions_user_id'),
        table_name='xp_transactions',
    )
    op.drop_index(
        op.f('ix_xp_transactions_id'),
        table_name='xp_transactions',
    )
    op.drop_table('xp_transactions')

    op.drop_constraint('ck_users_hp_within_max', 'users', type_='check')
    op.drop_constraint('ck_users_max_hp_positive', 'users', type_='check')
    op.drop_constraint('ck_users_hp_non_negative', 'users', type_='check')

    op.drop_column('users', 'max_hp')
    op.drop_column('users', 'xp')
