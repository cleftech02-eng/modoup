"""add examinations badges and admin

Adds phase examinations (a quiz type on the existing quizzes table), the
achievement badge tables and the administrator flag.

Purely additive: no existing column, table or row is removed. The two new
NOT NULL columns are backfilled through a server default that is then dropped,
so existing quizzes stay lesson quizzes and existing users stay non-admins.

Revision ID: 77ad8f58b158
Revises: fe84daf661fe
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "77ad8f58b158"
down_revision: Union[str, None] = "fe84daf661fe"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "achievement_badges",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("icon", sa.String(length=40), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("criteria", sa.JSON(), nullable=False),
        sa.Column("xp_reward", sa.Integer(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "category IN ('lesson', 'phase', 'track', 'special')",
            name="ck_achievement_badges_category",
        ),
        sa.CheckConstraint(
            "xp_reward >= 0", name="ck_achievement_badges_xp_non_negative"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_achievement_badges_id"),
        "achievement_badges",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_achievement_badges_slug"),
        "achievement_badges",
        ["slug"],
        unique=True,
    )

    op.create_table(
        "user_badges",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("badge_id", sa.Integer(), nullable=False),
        sa.Column("earned_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["badge_id"],
            ["achievement_badges.id"],
            name="fk_user_badges_badge",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_user_badges_user",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "badge_id", name="uq_user_badge"),
    )
    op.create_index(
        op.f("ix_user_badges_id"), "user_badges", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_user_badges_user_id"),
        "user_badges",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_badges_badge_id"),
        "user_badges",
        ["badge_id"],
        unique=False,
    )
    op.create_index(
        "ix_user_badges_user_earned",
        "user_badges",
        ["user_id", "earned_at"],
        unique=False,
    )

    op.add_column("quizzes", sa.Column("module_id", sa.Integer(), nullable=True))
    op.add_column(
        "quizzes",
        sa.Column(
            "quiz_type",
            sa.String(length=20),
            nullable=False,
            server_default=sa.text("'lesson'"),
        ),
    )
    op.alter_column("quizzes", "quiz_type", server_default=None)
    op.create_check_constraint(
        "ck_quizzes_type",
        "quizzes",
        "quiz_type IN ('lesson', 'phase_exam')",
    )
    op.create_index(
        op.f("ix_quizzes_module_id"), "quizzes", ["module_id"], unique=False
    )
    op.create_index(
        op.f("ix_quizzes_quiz_type"), "quizzes", ["quiz_type"], unique=False
    )
    op.create_foreign_key(
        "fk_quizzes_module",
        "quizzes",
        "track_modules",
        ["module_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.add_column(
        "users",
        sa.Column(
            "is_admin",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.alter_column("users", "is_admin", server_default=None)


def downgrade() -> None:
    op.drop_column("users", "is_admin")

    op.drop_constraint("fk_quizzes_module", "quizzes", type_="foreignkey")
    op.drop_index(op.f("ix_quizzes_quiz_type"), table_name="quizzes")
    op.drop_index(op.f("ix_quizzes_module_id"), table_name="quizzes")
    op.drop_constraint("ck_quizzes_type", "quizzes", type_="check")
    op.drop_column("quizzes", "quiz_type")
    op.drop_column("quizzes", "module_id")

    op.drop_index("ix_user_badges_user_earned", table_name="user_badges")
    op.drop_index(op.f("ix_user_badges_badge_id"), table_name="user_badges")
    op.drop_index(op.f("ix_user_badges_user_id"), table_name="user_badges")
    op.drop_index(op.f("ix_user_badges_id"), table_name="user_badges")
    op.drop_table("user_badges")

    op.drop_index(
        op.f("ix_achievement_badges_slug"), table_name="achievement_badges"
    )
    op.drop_index(
        op.f("ix_achievement_badges_id"), table_name="achievement_badges"
    )
    op.drop_table("achievement_badges")
