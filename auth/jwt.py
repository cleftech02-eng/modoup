import logging
import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from config import get_settings

logger = logging.getLogger(__name__)


def create_access_token(user_id: int) -> str:
    """Create a signed JWT for ``user_id`` using the active application settings."""

    settings = get_settings()

    issued_at = datetime.now(timezone.utc)
    expire = issued_at + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": expire,
        # A unique id keeps two tokens issued in the same second distinct, so
        # revoking one (logout) never accidentally invalidates the other.
        "jti": uuid.uuid4().hex,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def verify_token(token: str) -> dict | None:
    """Decode and validate a JWT, returning its payload or ``None``.

    Failure reasons are logged without ever including the token, its signature
    or the configured secret.
    """

    settings = get_settings()

    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

    except Exception as exc:  # pragma: no cover - exercised via dependencies
        _log_jwt_failure(exc)
        return None


def _log_jwt_failure(exc: Exception) -> None:
    name = type(exc).__name__.lower()

    if "expired" in name:
        reason = "expired token"
    elif "signature" in str(exc).lower():
        reason = "invalid signature"
    elif "claim" in name or "claim" in str(exc).lower():
        reason = "invalid claims"
    else:
        reason = "invalid token"

    logger.warning("JWT validation failed: %s", reason)
