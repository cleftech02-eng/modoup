import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from model import PasswordReset, User

RESET_TOKEN_TTL = timedelta(hours=1)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_password_reset_token() -> str:
    """Generate a cryptographically secure plaintext reset token."""
    return secrets.token_urlsafe(32)


def store_password_reset(db: Session, user: User, raw_token: str) -> None:
    """Replace the user's reset token only after delivery has been accepted.

    The replacement is committed by the caller's transaction boundary.  The
    previous token remains usable until this function successfully replaces it.
    """

    token_hash = _hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + RESET_TOKEN_TTL

    existing = (
        db.query(PasswordReset)
        .filter(PasswordReset.user_id == user.id)
        .with_for_update()
        .first()
    )

    if existing is not None:
        db.delete(existing)
        db.flush()

    db.add(
        PasswordReset(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
    )
    db.commit()


def issue_password_reset(db: Session, user: User) -> str:
    """Generate, store, and return a reset token."""
    raw_token = generate_password_reset_token()
    store_password_reset(db, user, raw_token)
    return raw_token


def consume_password_reset(db: Session, token: str) -> User | None:
    """Atomically validate and consume a reset token. Returns the user or None."""
    if not token:
        return None

    record = (
        db.query(PasswordReset)
        .filter(PasswordReset.token_hash == _hash_token(token))
        .with_for_update()
        .first()
    )

    if record is None or record.used_at is not None:
        return None

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        return None

    user = db.query(User).filter(User.id == record.user_id).first()
    if user is None:
        db.rollback()
        return None

    record.used_at = datetime.now(timezone.utc)
    db.add(record)
    db.commit()

    return user
