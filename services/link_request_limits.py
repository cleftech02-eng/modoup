import hashlib
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from model import EmailSendLimit

LINK_REQUEST_POLICIES = {
    "email_verification": (3, timedelta(hours=1)),
    "password_reset": (5, timedelta(hours=3)),
}
DEFAULT_LINK_REQUEST_POLICY = (3, timedelta(hours=1))


def _policy(purpose: str, max_requests=None, cooldown=None):
    if max_requests is not None and cooldown is not None:
        return max_requests, cooldown
    base_max, base_cooldown = LINK_REQUEST_POLICIES.get(
        purpose, DEFAULT_LINK_REQUEST_POLICY
    )
    return (
        max_requests if max_requests is not None else base_max,
        cooldown if cooldown is not None else base_cooldown,
    )


def _hash_email(email: str) -> str:
    return hashlib.sha256(str(email or "").strip().lower().encode("utf-8")).hexdigest()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _normalize(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def reserve_link_request(
    db: Session,
    purpose: str,
    email: str,
    max_requests: int | None = None,
    cooldown: timedelta | None = None,
) -> tuple[bool, int]:
    """Reserve one link request.

    Returns ``(True, 0)`` when the request is allowed and ``(False,
    retry_after_seconds)`` when the account/email is in cooldown. The counter is
    incremented before delivery so concurrent requests cannot bypass it.
    """

    resolved_max, resolved_cooldown = _policy(purpose, max_requests, cooldown)

    email_hash = _hash_email(email)
    now = _utc_now()

    row = (
        db.query(EmailSendLimit)
        .filter(
            EmailSendLimit.purpose == purpose,
            EmailSendLimit.email_hash == email_hash,
        )
        .with_for_update()
        .first()
    )

    if row is None:
        row = EmailSendLimit(
            purpose=purpose,
            email_hash=email_hash,
            send_count=0,
            window_started_at=now,
        )
        db.add(row)

        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            row = (
                db.query(EmailSendLimit)
                .filter(
                    EmailSendLimit.purpose == purpose,
                    EmailSendLimit.email_hash == email_hash,
                )
                .with_for_update()
                .first()
            )
            if row is None:
                raise

    started_at = _normalize(row.window_started_at)
    window_end = started_at + resolved_cooldown

    if now >= window_end:
        row.window_started_at = now
        row.send_count = 0
        started_at = now
        window_end = now + resolved_cooldown

    if row.send_count >= resolved_max:
        retry_after = max(int((window_end - now).total_seconds()), 1)
        db.commit()
        return False, retry_after

    row.send_count += 1
    row.last_sent_at = now
    db.commit()

    return True, 0


def release_link_request(db: Session, purpose: str, email: str) -> None:
    """Undo a reservation when delivery fails."""

    email_hash = _hash_email(email)

    row = (
        db.query(EmailSendLimit)
        .filter(
            EmailSendLimit.purpose == purpose,
            EmailSendLimit.email_hash == email_hash,
        )
        .first()
    )

    if row is not None and row.send_count > 0:
        row.send_count -= 1
        db.commit()
