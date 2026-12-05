import hashlib
import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, exceptions, jwt
from sqlalchemy.orm import Session
from config import get_settings
from database import get_db
from model import User, RevokedToken

logger = logging.getLogger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    settings = get_settings()
    error = _unauthorized()

    
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )

    except exceptions.ExpiredSignatureError:
        logger.warning("JWT validation failed: expired token")
        raise error

    except exceptions.JWTClaimsError:
        logger.warning("JWT validation failed: invalid claims")
        raise error

    except JWTError as exc:
        message = str(exc).lower()

        if "signature" in message:
            reason = "invalid signature"
        else:
            reason = "invalid token"

        logger.warning("JWT validation failed: %s", reason)
        raise error

    
    subject = payload.get("sub")

    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        logger.warning("JWT validation failed: missing or invalid user id")
        raise error

    # --- Revoked-token protection ----------------------------------------
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    revoked_token = (
        db.query(RevokedToken)
        .filter(RevokedToken.token_hash == token_hash)
        .first()
    )

    if revoked_token is not None:
        logger.warning("JWT validation failed: revoked token")
        raise error

    
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        logger.warning("JWT validation failed: user not found")
        raise error

    # --- Session generation ----------------------------------------------
    # A password recovery bumps the stored version, so tokens minted before it
    # stop working even though their signature is still valid. Tokens issued
    # before this claim existed carry no "ver" and map to version 0.
    try:
        token_version = int(payload.get("ver", 0))
    except (TypeError, ValueError):
        logger.warning("JWT validation failed: invalid token version")
        raise error

    if token_version != int(user.token_version or 0):
        logger.warning("JWT validation failed: token version superseded")
        raise error

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required",
        )

    return current_user
