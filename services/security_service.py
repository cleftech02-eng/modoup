import hmac
import ipaddress
from datetime import datetime, timedelta, timezone
import hashlib
import logging
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from config import get_settings
from model.auth_attempt import AuthAttempt
MAX_ATTEMPTS = 5
LOCKOUT_HOURS = 12

logger = logging.getLogger(__name__)
def hash_identifier(value: str) -> str:
    return hashlib.sha256(
        value.strip().lower().encode("utf-8")
    ).hexdigest()


def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value


def get_attempt_record(
    db: Session,
    action: str,
    identifier: str,
) -> AuthAttempt | None:
    hashed_identifier = hash_identifier(identifier)

    return (
        db.query(AuthAttempt)
        .filter(
            AuthAttempt.action == action,
            AuthAttempt.identifier == hashed_identifier,
        )
        .first()
    )


def check_rate_limit(
    db: Session,
    action: str,
    identifier: str,
) -> tuple[bool, int]:
    record = get_attempt_record(
        db,
        action,
        identifier,
    )

    if record is None:
        return True, 0

    now = get_utc_now()

    if record.blocked_until is None:
        return True, 0

    blocked_until = normalize_datetime(
        record.blocked_until
    )

    if now < blocked_until:
        remaining_seconds = int(
            (blocked_until - now).total_seconds()
        )

        return False, max(remaining_seconds, 1)


    record.attempts = 0
    record.blocked_until = None
    record.window_started_at = now

    db.commit()

    return True, 0


def record_failed_attempt(
    db: Session,
    action: str,
    identifier: str,
) -> bool:
    hashed_identifier = hash_identifier(identifier)
    now = get_utc_now()

    record = (
        db.query(AuthAttempt)
        .filter(
            AuthAttempt.action == action,
            AuthAttempt.identifier == hashed_identifier,
        )
        .with_for_update()
        .first()
    )

    if record is None:
        record = AuthAttempt(
            action=action,
            identifier=hashed_identifier,
            attempts=1,
            window_started_at=now,
        )

        db.add(record)
        db.commit()

        return False


    if record.blocked_until is not None:
        blocked_until = normalize_datetime(
            record.blocked_until
        )

        if now < blocked_until:
            return True


        record.attempts = 0
        record.blocked_until = None
        record.window_started_at = now

    record.attempts += 1

    if record.attempts >= MAX_ATTEMPTS:
        record.blocked_until = now + timedelta(
            hours=LOCKOUT_HOURS
        )

        db.commit()
        return True

    db.commit()
    return False


def reset_attempts(
    db: Session,
    action: str,
    identifier: str,
) -> None:
    record = get_attempt_record(
        db,
        action,
        identifier,
    )

    if record is not None:
        db.delete(record)
        db.commit()


# Registration is a public endpoint, so it is throttled per client IP rather
# than per account. The counter is stored in the existing ``auth_attempts``
# table (action = "signup") so no migration is required and the limit survives
# process restarts and works behind Render's load balancer.
SIGNUP_RATE_LIMIT = 50
SIGNUP_RATE_WINDOW = timedelta(hours=1)


def reserve_signup_attempt(db: Session, ip_address: str) -> tuple[bool, int]:
    """Count one registration attempt for ``ip_address``.

    Returns ``(True, 0)`` when the attempt is allowed and ``(False,
    retry_after_seconds)`` when the client has exhausted its window. The
    counter is incremented before the request is processed so concurrent
    requests cannot bypass the limit.
    """

    identifier = (ip_address or "").strip() or "unknown"
    now = get_utc_now()

    record = (
        db.query(AuthAttempt)
        .filter(
            AuthAttempt.action == "signup",
            AuthAttempt.identifier == hash_identifier(identifier),
        )
        .with_for_update()
        .first()
    )

    if record is None:
        record = AuthAttempt(
            action="signup",
            identifier=hash_identifier(identifier),
            attempts=1,
            window_started_at=now,
        )

        db.add(record)

        try:
            db.commit()
        except IntegrityError:
            # Another request created the row first; reload and continue.
            db.rollback()

            record = (
                db.query(AuthAttempt)
                .filter(
                    AuthAttempt.action == "signup",
                    AuthAttempt.identifier == hash_identifier(identifier),
                )
                .with_for_update()
                .first()
            )

            if record is None:
                raise

            started_at = normalize_datetime(record.window_started_at)
            window_end = started_at + SIGNUP_RATE_WINDOW

            if now >= window_end:
                record.window_started_at = now
                record.attempts = 1
                record.blocked_until = None
                db.commit()

                return True, 0

            if record.attempts >= SIGNUP_RATE_LIMIT:
                retry_after = max(
                    int((window_end - now).total_seconds()),
                    1,
                )

                db.commit()

                return False, retry_after

            record.attempts += 1
            db.commit()

            return True, 0

        return True, 0

    started_at = normalize_datetime(record.window_started_at)
    window_end = started_at + SIGNUP_RATE_WINDOW

    if now >= window_end:
        record.window_started_at = now
        record.attempts = 1
        record.blocked_until = None
        db.commit()

        return True, 0

    if record.attempts >= SIGNUP_RATE_LIMIT:
        retry_after = max(
            int((window_end - now).total_seconds()),
            1,
        )

        db.commit()

        return False, retry_after

    record.attempts += 1
    db.commit()

    return True, 0


# Retention must cover the longest rate-limit window (login lockout: 12h).
RATE_LIMIT_RETENTION = timedelta(hours=24)
_CLEANUP_INTERVAL = timedelta(minutes=5)
_last_cleanup_at: datetime | None = None


CLOUDFLARE_ORIGIN_SECRET_HEADER = "x-modo-up-origin-secret"


def _request_headers(request) -> dict:
    headers = getattr(request, "headers", None)

    if headers is None:
        return {}

    if hasattr(headers, "get"):
        return headers

    return {}


def _validated_ip(value) -> str | None:
    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return None


def _is_production_environment() -> bool:
    try:
        environment = str(get_settings().ENVIRONMENT or "").strip().lower()
    except Exception:  # pragma: no cover - settings are required
        return False

    return environment in {"production", "prod"}


def get_client_ip(request) -> str | None:
    """Resolve a client IP without trusting arbitrary forwarded headers.

    In development, Uvicorn's resolved ``request.client.host`` is used. In
    production, ``CF-Connecting-IP`` (or ``True-Client-Ip``) is trusted only
    when the Cloudflare origin secret header matches the configured secret.
    ``X-Forwarded-For`` and similar headers are never used.
    """

    headers = _request_headers(request)

    if _is_production_environment():
        configured_secret = str(
            getattr(get_settings(), "CLOUDFLARE_ORIGIN_SECRET", "") or ""
        ).strip()

        supplied_secret = headers.get(CLOUDFLARE_ORIGIN_SECRET_HEADER)

        if (
            not configured_secret
            or not supplied_secret
            or not hmac.compare_digest(
                str(supplied_secret).strip(), configured_secret
            )
        ):
            return None

        for header_name in ("cf-connecting-ip", "true-client-ip"):
            resolved = _validated_ip(headers.get(header_name))

            if resolved is not None:
                return resolved

        return None

    # Allow the same Cloudflare path in development when it is explicitly
    # configured, but fall back to the direct local address otherwise.
    configured_secret = str(
        getattr(get_settings(), "CLOUDFLARE_ORIGIN_SECRET", "") or ""
    ).strip()
    supplied_secret = headers.get(CLOUDFLARE_ORIGIN_SECRET_HEADER)

    if (
        configured_secret
        and supplied_secret
        and hmac.compare_digest(str(supplied_secret).strip(), configured_secret)
    ):
        for header_name in ("cf-connecting-ip", "true-client-ip"):
            resolved = _validated_ip(headers.get(header_name))

            if resolved is not None:
                return resolved

    if request is None or getattr(request, "client", None) is None:
        return None

    return _validated_ip(getattr(request.client, "host", None))


def cleanup_expired_rate_limits(db: Session) -> int:
    """Delete rate-limit records that can no longer affect any decision.

    A record is eligible only when it is older than the retention period and
    has no active lockout. Returns the number of deleted rows.
    """

    now = get_utc_now()
    cutoff = now - RATE_LIMIT_RETENTION

    deleted = (
        db.query(AuthAttempt)
        .filter(
            AuthAttempt.window_started_at < cutoff,
            or_(
                AuthAttempt.blocked_until.is_(None),
                AuthAttempt.blocked_until < now,
            ),
        )
        .delete(synchronize_session=False)
    )

    db.commit()

    return deleted


def maybe_cleanup_rate_limits(db: Session) -> None:
    """Run cleanup opportunistically, at most once per cleanup interval.

    Cleanup failures are logged and swallowed so they cannot break an
    unrelated authentication request.
    """

    global _last_cleanup_at

    now = get_utc_now()

    if _last_cleanup_at is not None and now - _last_cleanup_at < _CLEANUP_INTERVAL:
        return

    try:
        cleanup_expired_rate_limits(db)
        _last_cleanup_at = now
    except Exception:  # noqa: BLE001 - cleanup must not break auth
        db.rollback()
        logger.exception("Rate-limit cleanup failed")
