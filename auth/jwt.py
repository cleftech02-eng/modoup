import logging
import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from config import get_settings

logger = logging.getLogger(__name__)


def create_access_token(user_id: int, token_version: int = 0) -> str:
    """Create a signed JWT for ``user_id`` using the active application settings.

    ``token_version`` mirrors ``users.token_version``. Bumping the stored value
    (after a password recovery) invalidates every token issued before it.
    """

    settings = get_settings()

    issued_at = datetime.now(timezone.utc)
    expire = issued_at + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "ver": int(token_version or 0),
        "iat": issued_at,
        "exp": expire,
        "jti": uuid.uuid4().hex,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def verify_token(token: str) -> dict | None:
    settings = get_settings()
    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

    except Exception as exc: 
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
