"""Authoritative email-verification delivery and send limits.

Every verification email - the one sent at registration and every resend -
consumes one slot of a five-send, 24-hour window. The counter lives in
``email_send_limits`` and is keyed by a fingerprint of the address, not by a
user id, so an address that has no account is counted exactly like one that
does. That is what lets the resend endpoint return the same answer to everyone
and therefore never reveal whether an address is registered.

The slot is reserved and committed *before* the provider call, and a failed
delivery releases it. A crash therefore cannot be used to send more mail than
the limit permits, while a genuine provider failure does not burn an attempt.
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from model import EmailSendLimit, EmailVerification, User
from services.email_service import (
    EmailDeliveryError,
    build_verification_email,
    create_verification_link,
    generate_verification_token,
    get_verification_expiry,
    hash_verification_token,
    send_verification_email,
)

logger = logging.getLogger(__name__)

VERIFICATION_PURPOSE = "verification"
PASSWORD_RESET_PURPOSE = "password_reset"

MAX_VERIFICATION_SENDS = 5
VERIFICATION_WINDOW = timedelta(hours=24)

# The email sent at registration is send 1, so four resends remain. Counting
# only resends keeps the quota identical for registered and unregistered
# addresses, and the sixth email overall is the one that is refused.
MAX_VERIFICATION_RESENDS = MAX_VERIFICATION_SENDS - 1

MAX_PASSWORD_RESET_SENDS = 3
PASSWORD_RESET_WINDOW = timedelta(hours=1)

# One message per minute keeps double clicks from spending the quota.
RESEND_COOLDOWN = timedelta(seconds=60)


@dataclass(frozen=True)
class SendQuota:
    """What the caller may still do inside the current window."""

    sends_used: int
    sends_remaining: int
    retry_after_seconds: int
    window_resets_in_seconds: int


class SendLimitReached(Exception):
    """The address has spent every send allowed in this window."""

    def __init__(self, retry_after_seconds: int, quota: SendQuota):
        super().__init__(
            "This email address has reached the limit of "
            f"{MAX_VERIFICATION_SENDS} verification emails in 24 hours. "
            "Please try again after the window resets."
        )
        self.retry_after_seconds = retry_after_seconds
        self.quota = quota


class SendCooldown(Exception):
    """A message was sent too recently to send another one."""

    def __init__(self, retry_after_seconds: int, quota: SendQuota):
        super().__init__(
            "Please wait a moment before requesting another email."
        )
        self.retry_after_seconds = retry_after_seconds
        self.quota = quota


def normalize_email(email: str) -> str:
    return email.strip().lower()


def email_fingerprint(email: str) -> str:
    """Stable, non-reversible key for the send counter."""

    return hashlib.sha256(
        normalize_email(email).encode("utf-8")
    ).hexdigest()


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def _window_ends_at(started_at: datetime, window: timedelta) -> datetime:
    return _as_utc(started_at) + window


def _seconds_until(deadline: datetime, now: datetime) -> int:
    return max(int((deadline - now).total_seconds()), 1)


def _get_record(
    db: Session,
    email: str,
    purpose: str,
) -> EmailSendLimit | None:
    return (
        db.query(EmailSendLimit)
        .filter(
            EmailSendLimit.purpose == purpose,
            EmailSendLimit.email_hash == email_fingerprint(email),
        )
        .first()
    )


def quota_for(
    db: Session,
    email: str,
    *,
    purpose: str = VERIFICATION_PURPOSE,
    max_sends: int = MAX_VERIFICATION_RESENDS,
    window: timedelta = VERIFICATION_WINDOW,
    now: datetime | None = None,
) -> SendQuota:
    """Report the remaining quota without writing anything."""

    moment = now or datetime.now(timezone.utc)
    record = _get_record(db, email, purpose)

    if record is None:
        return SendQuota(
            sends_used=0,
            sends_remaining=max_sends,
            retry_after_seconds=0,
            window_resets_in_seconds=int(window.total_seconds()),
        )

    started_at = _as_utc(record.window_started_at)

    if moment >= _window_ends_at(started_at, window):
        return SendQuota(
            sends_used=0,
            sends_remaining=max_sends,
            retry_after_seconds=0,
            window_resets_in_seconds=int(window.total_seconds()),
        )

    used = record.send_count
    remaining = max(max_sends - used, 0)

    cooldown_left = 0

    if record.last_sent_at is not None and remaining > 0:
        next_allowed = _as_utc(record.last_sent_at) + RESEND_COOLDOWN

        if next_allowed > moment:
            cooldown_left = _seconds_until(next_allowed, moment)

    return SendQuota(
        sends_used=used,
        sends_remaining=remaining,
        retry_after_seconds=cooldown_left,
        window_resets_in_seconds=_seconds_until(
            _window_ends_at(started_at, window), moment
        ),
    )


def reserve_send(
    db: Session,
    email: str,
    *,
    purpose: str = VERIFICATION_PURPOSE,
    max_sends: int = MAX_VERIFICATION_RESENDS,
    window: timedelta = VERIFICATION_WINDOW,
) -> SendQuota:
    """Claim one send for this address or raise if the window is exhausted.

    The row is locked for the duration of the check so two concurrent requests
    cannot both read ``send_count = 4`` and both send.
    """

    moment = datetime.now(timezone.utc)
    fingerprint = email_fingerprint(email)

    record = (
        db.query(EmailSendLimit)
        .filter(
            EmailSendLimit.purpose == purpose,
            EmailSendLimit.email_hash == fingerprint,
        )
        .with_for_update()
        .first()
    )

    if record is None:
        record = EmailSendLimit(
            purpose=purpose,
            email_hash=fingerprint,
            send_count=1,
            window_started_at=moment,
            last_sent_at=moment,
        )

        db.add(record)

        try:
            db.commit()
        except IntegrityError:
            # Another request created the row first; fall through to its lock.
            db.rollback()
            record = (
                db.query(EmailSendLimit)
                .filter(
                    EmailSendLimit.purpose == purpose,
                    EmailSendLimit.email_hash == fingerprint,
                )
                .with_for_update()
                .first()
            )
        else:
            return SendQuota(
                sends_used=1,
                sends_remaining=max_sends - 1,
                retry_after_seconds=int(RESEND_COOLDOWN.total_seconds()),
                window_resets_in_seconds=int(window.total_seconds()),
            )

    started_at = _as_utc(record.window_started_at)

    if moment >= _window_ends_at(started_at, window):
        record.window_started_at = moment
        record.send_count = 0
        record.last_sent_at = None
        started_at = moment

    window_end = _window_ends_at(started_at, window)
    used = record.send_count

    if used >= max_sends:
        db.commit()

        raise SendLimitReached(
            retry_after_seconds=_seconds_until(window_end, moment),
            quota=SendQuota(
                sends_used=used,
                sends_remaining=0,
                retry_after_seconds=_seconds_until(window_end, moment),
                window_resets_in_seconds=_seconds_until(window_end, moment),
            ),
        )

    if record.last_sent_at is not None:
        next_allowed = _as_utc(record.last_sent_at) + RESEND_COOLDOWN

        if next_allowed > moment:
            db.commit()

            raise SendCooldown(
                retry_after_seconds=_seconds_until(next_allowed, moment),
                quota=SendQuota(
                    sends_used=used,
                    sends_remaining=max(max_sends - used, 0),
                    retry_after_seconds=_seconds_until(
                        next_allowed, moment
                    ),
                    window_resets_in_seconds=_seconds_until(
                        window_end, moment
                    ),
                ),
            )

    record.send_count = used + 1
    record.last_sent_at = moment

    db.commit()

    return SendQuota(
        sends_used=record.send_count,
        sends_remaining=max(max_sends - record.send_count, 0),
        retry_after_seconds=int(RESEND_COOLDOWN.total_seconds()),
        window_resets_in_seconds=_seconds_until(window_end, moment),
    )


def release_send(
    db: Session,
    email: str,
    *,
    purpose: str = VERIFICATION_PURPOSE,
) -> None:
    """Give back a slot when delivery failed for reasons outside the user's control."""

    record = _get_record(db, email, purpose)

    if record is None or record.send_count <= 0:
        return

    record.send_count -= 1
    db.commit()


def note_verification_send(db: Session, email: str) -> None:
    """Record that the registration email left, without spending a resend.

    This only starts the window and the one-minute cooldown so a brand-new
    account cannot be immediately flooded through the resend endpoint.
    """

    moment = datetime.now(timezone.utc)
    fingerprint = email_fingerprint(email)

    record = _get_record(db, email, VERIFICATION_PURPOSE)

    if record is None:
        db.add(
            EmailSendLimit(
                purpose=VERIFICATION_PURPOSE,
                email_hash=fingerprint,
                send_count=0,
                window_started_at=moment,
                last_sent_at=moment,
            )
        )
    else:
        if moment >= _window_ends_at(
            record.window_started_at, VERIFICATION_WINDOW
        ):
            record.window_started_at = moment
            record.send_count = 0

        record.last_sent_at = moment

    db.commit()


def issue_verification_token(db: Session, user: User) -> str:
    """Create or rotate this user's single verification token.

    Rotating the hash is what makes an older link stop working, so a resend
    never leaves two live links behind.
    """

    raw_token = generate_verification_token()

    verification = (
        db.query(EmailVerification)
        .filter(EmailVerification.user_id == user.id)
        .first()
    )

    if verification is None:
        db.add(
            EmailVerification(
                user_id=user.id,
                token_hash=hash_verification_token(raw_token),
                expires_at=get_verification_expiry(),
                resend_count=0,
            )
        )
    else:
        verification.token_hash = hash_verification_token(raw_token)
        verification.expires_at = get_verification_expiry()
        verification.used_at = None
        verification.resend_count += 1

    db.commit()

    return raw_token


def deliver_verification(db: Session, user: User, raw_token: str) -> bool:
    """Send the verification message; report whether the provider accepted it."""

    link = create_verification_link(raw_token)
    message = build_verification_email(
        email=user.email,
        verification_link=link,
        full_name=user.full_name,
    )

    try:
        send_verification_email(message)
    except Exception:
        logger.exception(
            "Verification email delivery failed for user ID %s",
            user.id,
        )
        return False

    return True


def send_initial_verification(db: Session, user: User) -> bool:
    """First verification email, sent once at registration.

    This is send 1 of 5. It is recorded but not charged against the four
    resends, so a brand-new account always receives its first message and the
    resend quota stays identical for every address.
    """

    note_verification_send(db, user.email)

    raw_token = issue_verification_token(db, user)

    return deliver_verification(db, user, raw_token)


def resend_verification(db: Session, email: str) -> SendQuota:
    """Spend one send for this address and mail a fresh link when it exists.

    The answer is identical for registered and unregistered addresses; only the
    side effect differs, which keeps the endpoint free of account enumeration.
    """

    normalized = normalize_email(email)

    quota = reserve_send(
        db,
        normalized,
        max_sends=MAX_VERIFICATION_RESENDS,
    )

    user = (
        db.query(User)
        .filter(User.email == normalized)
        .first()
    )

    if user is None or user.is_verified:
        return quota

    raw_token = issue_verification_token(db, user)

    if deliver_verification(db, user, raw_token):
        return quota

    release_send(db, normalized)

    raise EmailDeliveryFailed()


class EmailDeliveryFailed(EmailDeliveryError):
    """The mail provider rejected the message; nothing was sent and the slot was returned."""

    def __init__(self) -> None:
        super().__init__(
            "We could not send the verification email right now. "
            "Please try again in a few minutes."
        )
