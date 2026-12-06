import hashlib
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user, oauth2_scheme
from auth.jwt import create_access_token
from auth.password import verify_password
from config import get_settings
from database import get_db
from model import EmailVerification, RevokedToken, User
from schemes.user import Token, UserCreate, UserOut
from schemes.auth import EmailRecoveryConfirm, EmailRecoveryRequest
from services import auth
from services.email_service import build_reset_link, email_configured, send_email
from services import email_verification as email_verification_service
from services.password_reset import consume_password_reset
from services.security_service import (
    check_rate_limit,
    get_client_ip,
    maybe_cleanup_rate_limits,
    record_failed_attempt,
    reset_attempts,
    reserve_signup_attempt,
)

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Auth"])

LOGIN_ACTION = "login"

RESET_REQUEST_MESSAGE = (
    "If an account exists, a reset link has been sent."
)


class GoogleAuthRequest(BaseModel):
    token: str


@router.get("/")
def root():
    return {"message": "Welcome to Modo Up API"}


@router.post(
    "/signup",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    data: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    client_ip = get_client_ip(request)

    if client_ip is None:
        logger.warning("PROXY_CONFIG_REVIEW_REQUIRED: signup request without resolved client IP")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service temporarily unavailable. Please try again later.",
            headers={"Retry-After": "60"},
        )

    maybe_cleanup_rate_limits(db)

    allowed, retry_after = reserve_signup_attempt(db, client_ip)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many registration attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    try:
        user = auth.register_user(db, data)

        return UserOut.model_validate(user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    maybe_cleanup_rate_limits(db)

    identifier = str(form.username or "").strip()

    allowed, retry_after = check_rate_limit(db, LOGIN_ACTION, identifier)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    user = auth.find_user_by_identifier(db, identifier)

    if (
        not user
        or not user.password_hash
        or not verify_password(form.password, user.password_hash)
    ):
        blocked = record_failed_attempt(db, LOGIN_ACTION, identifier)

        if blocked:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed login attempts. Please try again later.",
            )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    # New accounts created through standard registration remain unverified
    # until the email link is consumed. Unverified accounts with an email on
    # file cannot sign in until verification completes. Accounts without an
    # email (legacy username-only accounts) remain allowed.
    if not user.is_verified and user.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please check your inbox or resend the verification link.",
        )

    reset_attempts(db, LOGIN_ACTION, identifier)

    return Token(access_token=create_access_token(user.id, user.token_version))


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

        db.add(
            RevokedToken(
                token_hash=hashlib.sha256(token.encode("utf-8")).hexdigest(),
                expires_at=expires_at,
            )
        )
        db.commit()

    except IntegrityError:
        db.rollback()

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Logout revocation failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service temporarily unavailable. Please try again later.",
            headers={"Retry-After": "60"},
        )

    return {"message": "Successfully logged out."}


@router.get("/google/client-id")
def google_client_id():
    return {"client_id": settings.GOOGLE_CLIENT_ID}


@router.post("/google")
def google_login(
    request: GoogleAuthRequest,
    db: Session = Depends(get_db),
):
    try:
        user, access_token = auth.authenticate_google_user(
            db=db,
            google_token=request.token,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "username": user.username,
            "email": user.email,
            "is_verified": user.is_verified,
            "hp": user.hp,
            "level": user.level,
        },
    }




def _issue_email_password_reset(db: Session, identifier: str) -> str:
    """Attempt an email-only reset and return the internal outcome.

    The reason is for server logs only. The HTTP response never varies with
    it, so a caller cannot learn whether an address belongs to an account.
    """

    user = auth.find_user_by_identifier(db, identifier)

    if user is None or not user.email:
        return "unknown_account"

    from services.password_reset import (
        generate_password_reset_token,
        store_password_reset,
    )
    from services.email_templates import password_reset_email
    from services.link_request_limits import release_link_request, reserve_link_request

    allowed, _retry_after = reserve_link_request(db, "password_reset", user.email)

    if not allowed:
        return "rate_limited"

    raw_token = generate_password_reset_token()
    link = build_reset_link(raw_token)
    message = password_reset_email(user.full_name, link)

    result = send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="password_reset",
        recipient_ref=str(user.id),
    )

    if not result:
        # Hand the reserved attempt back and leave any previously issued
        # link untouched, so a failed send never costs a usable reset link.
        release_link_request(db, "password_reset", user.email)
        logger.warning(
            "password_reset_email_delivery_failed user_id=%s error=%s",
            user.id,
            getattr(result, "error", None),
        )
        return "delivery_failed"

    try:
        store_password_reset(db, user, raw_token)
    except Exception as exc:  # noqa: BLE001 - recovery must never break the request
        db.rollback()
        release_link_request(db, "password_reset", user.email)
        logger.warning(
            "password_reset_token_store_failed user_id=%s error=%s",
            user.id,
            type(exc).__name__,
        )
        return "store_failed"

    return "sent"

@router.post("/recovery/email/request")
def email_recovery_request(
    data: EmailRecoveryRequest,
    db: Session = Depends(get_db),
):
    identifier = str(data.identifier or "").strip()

    # Every branch below returns the same body. Abuse protection and delivery
    # still run, but the response cannot be used to test whether an address is
    # registered, throttled or broken at the provider.
    try:
        maybe_cleanup_rate_limits(db)

        allowed, _ = check_rate_limit(db, "email_recovery", identifier)

        if allowed:
            outcome = _issue_email_password_reset(db, identifier)

            if outcome != "sent":
                logger.warning("password_reset_request outcome=%s", outcome)
        else:
            logger.warning("password_reset_request outcome=throttled")
    except SQLAlchemyError:
        db.rollback()
        logger.exception("password_reset_request_failed")

    return {"message": RESET_REQUEST_MESSAGE}


@router.post("/recovery/email/confirm")
def email_recovery_confirm(
    data: EmailRecoveryConfirm,
    db: Session = Depends(get_db),
):
    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )

    user = consume_password_reset(db, data.token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    from auth.password import hash_password

    user.password_hash = hash_password(data.new_password)
    user.token_version = (user.token_version or 0) + 1
    db.add(user)
    db.commit()

    return {"message": "Password updated. You can now log in."}


# ---------------------------------------------------------------------------
# Email verification endpoints
# ---------------------------------------------------------------------------


def _verification_resend(db: Session, email: str) -> tuple[bool, int, bool]:
    user = auth.find_user_by_identifier(db, email)

    if user is None or not user.email or user.is_verified:
        # Preserve a consistent response without revealing account existence.
        return True, 0, False

    from services import email_verification as ev_service
    from services.email_templates import verification_email
    from services.link_request_limits import release_link_request, reserve_link_request

    allowed, retry_after = reserve_link_request(db, "email_verification", user.email)
    if not allowed:
        return False, retry_after, False

    raw_token = ev_service.generate_email_verification_token()
    link = ev_service.build_verification_link(raw_token)
    message = verification_email(user.full_name, link)

    result = send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="email_verification",
        recipient_ref=str(user.id),
    )

    if not result:
        release_link_request(db, "email_verification", user.email)
        logger.warning(
            "verification_email_delivery_failed user_id=%s error=%s",
            user.id,
            getattr(result, "error", None),
        )
        return False, 0, True

    try:
        ev_service.store_email_verification(db, user, raw_token)
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "verification_token_store_failed user_id=%s error=%s",
            user.id,
            type(exc).__name__,
        )
        return False, 0, True

    return True, 0, False


@router.get("/verify-email")
def verify_email_get(token: str = Query(...), db: Session = Depends(get_db)):
    user = email_verification_service.consume_email_verification(db, token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    return {"message": "Email verified. You can now log in.", "verified": True}


@router.post("/verify-email")
def verify_email_post(
    token: str = Body(..., embed=True),
    db: Session = Depends(get_db),
):
    user = email_verification_service.consume_email_verification(db, token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    return {"message": "Email verified. You can now log in.", "verified": True}


@router.post("/verification/resend")
def verification_resend(data: dict = Body(default={}), db: Session = Depends(get_db)):
    email = str((data or {}).get("email", "")).strip()

    maybe_cleanup_rate_limits(db)

    allowed, _ = check_rate_limit(db, "verification_resend", email)

    if not allowed:
        return {"message": "If the account exists, a verification link has been sent."}

    sent, retry_after, delivery_failed = _verification_resend(db, email)

    if not sent and retry_after > 0:
        minutes = max(1, (retry_after + 59) // 60)
        return {
            "message": f"Too many verification link requests. Please try again in {minutes} minute(s)."
        }

    if not sent and delivery_failed:
        return {
            "message": "We could not send the verification link right now. Please try again later.",
            "delivery_failed": True,
        }

    return {"message": "If the account exists, a verification link has been sent."}


@router.post("/resend-verification")
def resend_verification_alias(data: dict = Body(default={}), db: Session = Depends(get_db)):
    return verification_resend(data, db)


@router.post("/verify-email/resend")
def verify_email_resend_alias(data: dict = Body(default={}), db: Session = Depends(get_db)):
    return verification_resend(data, db)


# ---------------------------------------------------------------------------
# Password reset aliases
# ---------------------------------------------------------------------------


@router.post("/password-reset/request")
def password_reset_request_alias(data: EmailRecoveryRequest, db: Session = Depends(get_db)):
    return email_recovery_request(data, db)


@router.post("/forgot-password")
def forgot_password_alias(data: EmailRecoveryRequest, db: Session = Depends(get_db)):
    return email_recovery_request(data, db)


@router.post("/password-reset/confirm")
def password_reset_confirm_alias(data: EmailRecoveryConfirm, db: Session = Depends(get_db)):
    return email_recovery_confirm(data, db)


@router.post("/reset-password")
def reset_password_alias(data: EmailRecoveryConfirm, db: Session = Depends(get_db)):
    return email_recovery_confirm(data, db)
