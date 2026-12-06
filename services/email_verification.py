"""Email verification token helpers for Modo Up accounts.

Tokens are generated with the secrets module, stored only as a SHA-256 hash,
expire after 24 hours and are single-use.
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from model import EmailVerification, User

VERIFICATION_TOKEN_TTL = timedelta(hours=24)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_email_verification_token() -> str:
    """Generate a cryptographically secure plaintext verification token."""
    return secrets.token_urlsafe(32)


def store_email_verification(db: Session, user: User, raw_token: str) -> None:
    """Replace the user's verification token only after delivery acceptance."""
    token_hash = _hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + VERIFICATION_TOKEN_TTL

    existing = (
        db.query(EmailVerification)
        .filter(EmailVerification.user_id == user.id)
        .with_for_update()
        .first()
    )

    if existing is not None:
        db.delete(existing)
        db.flush()

    db.add(
        EmailVerification(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
    )
    db.commit()


def issue_email_verification(db: Session, user: User) -> str:
    """Generate, store, and return a verification token."""
    raw_token = generate_email_verification_token()
    store_email_verification(db, user, raw_token)
    return raw_token


def consume_email_verification(db: Session, token: str) -> User | None:
    """Atomically validate and consume a verification token."""
    if not token:
        return None

    record = (
        db.query(EmailVerification)
        .filter(EmailVerification.token_hash == _hash_token(token))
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

    user.is_verified = True
    db.add(user)
    db.commit()

    return user


def build_verification_link(token: str) -> str:
    from config import get_settings

    settings = get_settings()
    base = (getattr(settings, "FRONTEND_URL", "") or "").rstrip("/")

    return f"{base}/verify-email.html?token={token}"
