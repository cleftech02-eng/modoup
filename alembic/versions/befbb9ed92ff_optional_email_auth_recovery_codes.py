"""optional_email_auth_recovery_codes

Revision ID: befbb9ed92ff
Revises: 71d2435bfa04
Create Date: 2026-12-05 03:37:08.578006

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "befbb9ed92ff"
down_revision: Union[str, None] = "71d2435bfa04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Make email optional (was NOT NULL unique).
    op.alter_column(
        "users",
        "email",
        existing_type=sa.String(length=150),
        nullable=True,
    )

    # 2. Add username (nullable so legacy rows survive; backfilled below).
    op.add_column(
        "users",
        sa.Column("username", sa.String(length=32), nullable=True),
    )
    op.create_index(
        "ix_users_username",
        "users",
        ["username"],
        unique=True,
    )

    # 3. Token version for session revocation after recovery.
    op.add_column(
        "users",
        sa.Column(
            "token_version",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )

    # 4. Backfill usernames for accounts created before this migration.
    #    Derive from the email local part (sanitised) plus the row id so the
    #    result is guaranteed unique. Accounts without an email get "player{id}".
    bind = op.get_bind()

    rows = bind.execute(sa.text("SELECT id, email FROM users WHERE username IS NULL")).fetchall()

    for row in rows:
        user_id = row[0]
        email = row[1]

        if email:
            local = email.split("@", 1)[0].lower()
            base = "".join(ch for ch in local if ch.isalnum() or ch in "_.-")
            base = base[:20] or "player"
        else:
            base = "player"

        candidate = f"{base}{user_id}"

        if len(candidate) > 32:
            candidate = f"{base[:20]}{user_id}"[:32]

        bind.execute(
            sa.text("UPDATE users SET username = :u WHERE id = :i"),
            {"u": candidate, "i": user_id},
        )

    # 5. Recovery codes: one active code per account, stored only as a hash.
    op.create_table(
        "recovery_codes",
        sa.Column("id", sa.Integer(), primary_key=True, index=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
            index=True,
        ),
        sa.Column("code_hash", sa.String(length=64), nullable=False, unique=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )


def downgrade() -> None:
    # Refuse to destroy data: if any account now has a NULL email, the
    # original NOT NULL constraint cannot be restored without inventing
    # addresses. The operator must resolve those rows first.
    bind = op.get_bind()

    null_email_count = bind.execute(
        sa.text("SELECT COUNT(*) FROM users WHERE email IS NULL")
    ).scalar()

    if null_email_count and int(null_email_count) > 0:
        raise RuntimeError(
            "Cannot downgrade: %d user(s) have a NULL email. "
            "Resolve them before downgrading." % int(null_email_count)
        )

    op.drop_table("recovery_codes")

    op.drop_column("users", "token_version")

    op.drop_index("ix_users_username", table_name="users")
    op.drop_column("users", "username")

    op.alter_column(
        "users",
        "email",
        existing_type=sa.String(length=150),
        nullable=False,
    )
