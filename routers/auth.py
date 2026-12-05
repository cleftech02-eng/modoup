import hashlib
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from pydantic import BaseModel, EmailStr
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, oauth2_scheme
from auth.jwt import create_access_token
from auth.password import verify_password
from config import get_settings
from database import get_db
from model import EmailVerification, RevokedToken, User
from schemes.auth import ResendVerificationOut, ResendVerificationRequest
from schemes.password_reset import ForgotPasswordRequest, ResetPasswordRequest
from schemes.user import SignupOut, Token, UserCreate, UserOut
from services import auth
from services.email_service import hash_verification_token
from services.password_reset import request_password_reset, reset_user_password
from services.security_service import (
    check_rate_limit,
    get_client_ip,
    maybe_cleanup_rate_limits,
    record_failed_attempt,
    reset_attempts,
    reserve_signup_attempt,
)
from services.verification_service import (
    MAX_PASSWORD_RESET_SENDS,
    PASSWORD_RESET_PURPOSE,
    PASSWORD_RESET_WINDOW,
    EmailDeliveryFailed,
    SendCooldown,
    SendLimitReached,
    normalize_email,
    release_send,
    resend_verification,
    reserve_send,
)

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Auth"])

LOGIN_ACTION = "login"
GENERIC_RESEND_MESSAGE = (
    "If this address belongs to an unverified account, a verification email "
    "has been sent. You can request up to 5 emails per 24 hours."
)


class GoogleAuthRequest(BaseModel):
    token: str


@router.get("/")
def root():
    return {"message": "Welcome to Modo Up API"}


@router.post(
    "/signup",
    response_model=SignupOut,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    data: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    """Create an account and send the first verification email.

    ``email_sent`` is false when the provider rejected the message or the send
    quota was already spent, so the client can tell the user the truth instead
    of showing a success screen for an email that never left.
    """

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
        user, email_sent = auth.register_user(db, data)

        return SignupOut(
            **UserOut.model_validate(user).model_dump(),
            email_sent=email_sent,
        )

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

    identifier = normalize_email(form.username)

    allowed, retry_after = check_rate_limit(db, LOGIN_ACTION, identifier)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.query(User).filter(User.email == identifier).first()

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
            detail="Incorrect email or password",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in.",
        )

    reset_attempts(db, LOGIN_ACTION, identifier)

    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Revoke this token server-side so a copied JWT stops working."""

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
        # The token was already revoked; logout remains idempotent.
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


@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    """Consume a verification token exactly once."""

    verification = (
        db.query(EmailVerification)
        .filter(
            EmailVerification.token_hash == hash_verification_token(token)
        )
        .first()
    )

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification link",
        )

    if verification.used_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This verification link has already been used",
        )

    now = datetime.now(timezone.utc)
    expires_at = verification.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now >= expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification link has expired",
        )

    user = db.query(User).filter(User.id == verification.user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.is_verified = True
    verification.used_at = now

    db.commit()

    return {
        "message": "Email successfully verified. You can now log in.",
    }


@router.post(
    "/resend-verification",
    response_model=ResendVerificationOut,
)
def resend_verification_email(
    payload: ResendVerificationRequest | None = Body(default=None),
    email: EmailStr | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Send another verification email, within the five-per-24-hours limit.

    The response shape and message are the same whether or not the address has
    an account, so this endpoint cannot be used to discover registered emails.

    The address is read from a JSON body, and from ``?email=`` for backwards
    compatibility with clients built before this endpoint was repaired.
    """

    address = payload.email if payload is not None else email

    if address is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="An email address is required.",
        )

    try:
        quota = resend_verification(db, str(address))

    except SendLimitReached as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "message": str(error),
                "sends_remaining": 0,
                "retry_after_seconds": error.retry_after_seconds,
            },
            headers={"Retry-After": str(error.retry_after_seconds)},
        )

    except SendCooldown as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "message": str(error),
                "sends_remaining": error.quota.sends_remaining,
                "retry_after_seconds": error.retry_after_seconds,
            },
            headers={"Retry-After": str(error.retry_after_seconds)},
        )

    except EmailDeliveryFailed as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        )

    return ResendVerificationOut(
        message=GENERIC_RESEND_MESSAGE,
        # Resends already used, plus the registration email that came before.
        sends_used=quota.sends_used + 1,
        sends_remaining=quota.sends_remaining,
        retry_after_seconds=quota.retry_after_seconds,
    )


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db),
):
    """Mail a reset link. The answer never reveals whether the account exists."""

    email = str(request.email)

    try:
        reserve_send(
            db,
            email,
            purpose=PASSWORD_RESET_PURPOSE,
            max_sends=MAX_PASSWORD_RESET_SENDS,
            window=PASSWORD_RESET_WINDOW,
        )

    except (SendLimitReached, SendCooldown):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password reset requests. Please try again later.",
        )

    status = request_password_reset(db=db, email=email)

    if status in {"failed", "no_user"}:
        # Do not consume a password-reset slot for a nonexistent account or a
        # provider failure.
        release_send(db, email, purpose=PASSWORD_RESET_PURPOSE)

    return {
        "message": (
            "If an account exists with that email, a password reset link "
            "will be sent. Check your inbox and spam folder."
        )
    }


@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    if not reset_user_password(
        db=db,
        token=request.token,
        new_password=request.new_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset link.",
        )

    return {
        "message": (
            "Your password has been reset successfully. You can now log in."
        )
    }


@router.get("/google/client-id")
def google_client_id():
    """Public Google OAuth client id for the browser button.

    A client id is public by design; the secret never leaves the server.
    """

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
            "email": user.email,
            "is_verified": user.is_verified,
            "hp": user.hp,
            "level": user.level,
        },
    }
