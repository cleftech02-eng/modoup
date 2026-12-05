import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from model import PasswordReset, User

RESET_TOKEN_TTL = timedelta(hours=1)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def issue_password_reset(db: Session, user: User) -> str:
    """Issue (or replace) a reset token for ``user``. Returns the plaintext."""

    raw_token = secrets.token_urlsafe(32)

    existing = db.query(PasswordReset).filter(
        PasswordReset.user_id == user.id
    ).first()

    if existing is not None:
        db.delete(existing)
        db.flush()

    db.add(
        PasswordReset(
            user_id=user.id,
            token_hash=_hash_token(raw_token),
            expires_at=datetime.now(timezone.utc) + RESET_TOKEN_TTL,
        )
    )

    db.commit()

    return raw_token


def consume_password_reset(db: Session, token: str) -> User | None:
    """Validate and consume a reset token. Returns the user or None."""

    if not token:
        return None

    record = db.query(PasswordReset).filter(
        PasswordReset.token_hash == _hash_token(token)
    ).first()

    if record is None or record.used_at is not None:
        return None

    expires_at = record.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        return None

    user = db.query(User).filter(User.id == record.user_id).first()

    if user is None:
        return None

    record.used_at = datetime.now(timezone.utc)
    db.add(record)
    db.commit()

    return user
