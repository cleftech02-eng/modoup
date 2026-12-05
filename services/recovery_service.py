import hashlib
import secrets
import string
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from model import RecoveryCode, User

# Base32-like alphabet without visually confusing characters (0/O, 1/I/L).
_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def _normalize(code: str) -> str:
    """Strip separators and uppercase; this is the form we hash and compare."""

    return "".join(
        ch for ch in str(code or "").upper() if ch in _CODE_ALPHABET
    )


def generate_recovery_code() -> str:
    """A cryptographically random, high-entropy code shown once to the learner.

    24 characters from a 31-character alphabet (~120 bits) is comfortably
    beyond brute-force range; it is formatted in 4-character groups.
    """

    raw = "".join(secrets.choice(_CODE_ALPHABET) for _ in range(24))
    return "-".join(raw[i : i + 4] for i in range(0, len(raw), 4))


def hash_recovery_code(code: str) -> str:
    return hashlib.sha256(_normalize(code).encode("utf-8")).hexdigest()


def issue_recovery_code(db: Session, user: User) -> str:
    """Create or replace the single active recovery code for ``user``.

    Returns the plaintext exactly once; only its hash is persisted.
    """

    plaintext = generate_recovery_code()

    existing = db.query(RecoveryCode).filter(
        RecoveryCode.user_id == user.id
    ).first()

    if existing is not None:
        existing.code_hash = hash_recovery_code(plaintext)
        existing.created_at = datetime.now(timezone.utc)
    else:
        db.add(
            RecoveryCode(
                user_id=user.id,
                code_hash=hash_recovery_code(plaintext),
            )
        )

    db.flush()

    return plaintext


def verify_recovery_code(db: Session, user: User, code: str) -> bool:
    record = db.query(RecoveryCode).filter(
        RecoveryCode.user_id == user.id
    ).first()

    if record is None:
        return False

    supplied = hash_recovery_code(code)

    import hmac

    return hmac.compare_digest(supplied, record.code_hash)


def consume_recovery_code(db: Session, user: User) -> None:
    """Delete the code so it can never be reused."""

    db.query(RecoveryCode).filter(
        RecoveryCode.user_id == user.id
    ).delete(synchronize_session=False)
    db.flush()


def reset_with_recovery_code(
    db: Session, identifier: str, code: str, new_password: str
) -> bool:
    """Returns True on success. Uses generic behaviour on every failure."""

    from services.auth import find_user_by_identifier

    user = find_user_by_identifier(db, identifier)

    # Always hash to keep timing similar whether or not the account exists.
    _ = hash_recovery_code(code)

    if user is None:
        return False

    # Lock the recovery-code row so two concurrent resets cannot both
    # consume the same code.
    record = (
        db.query(RecoveryCode)
        .filter(RecoveryCode.user_id == user.id)
        .with_for_update()
        .first()
    )

    if record is None:
        return False

    supplied = hash_recovery_code(code)

    import hmac

    if not hmac.compare_digest(supplied, record.code_hash):
        return False

    from auth.password import hash_password

    user.password_hash = hash_password(new_password)
    user.token_version = (user.token_version or 0) + 1
    db.add(user)

    # Consume atomically: only delete if the same row still exists.
    deleted = (
        db.query(RecoveryCode)
        .filter(RecoveryCode.id == record.id)
        .delete(synchronize_session=False)
    )

    if deleted != 1:
        db.rollback()
        return False

    db.commit()

    return True
