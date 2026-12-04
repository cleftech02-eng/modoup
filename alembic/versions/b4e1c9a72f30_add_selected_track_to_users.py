"""add the track a student registered for on the realm map

Revision ID: b4e1c9a72f30
Revises: a1c4e7f29b60
Create Date: 2026-12-03 06:40:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision = "b4e1c9a72f30"
down_revision = "a1c4e7f29b60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("selected_track_id", sa.Integer(), nullable=True),
    )
    op.create_index(
        "ix_users_selected_track_id",
        "users",
        ["selected_track_id"],
    )
    op.create_foreign_key(
        "fk_users_selected_track",
        "users",
        "learning_tracks",
        ["selected_track_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_users_selected_track", "users", type_="foreignkey")
    op.drop_index("ix_users_selected_track_id", table_name="users")
    op.drop_column("users", "selected_track_id")
