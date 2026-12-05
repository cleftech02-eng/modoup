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
from schemes.user import SignupOut, Token, UserCreate, UserOut
from schemes.auth import (
    EmailRecoveryConfirm,
    EmailRecoveryRequest,
    RecoveryCodeOut,
    RecoveryResetRequest,
    RotateRecoveryCodeRequest,
)
from services import auth
from services.email_service import build_reset_link, email_configured, send_email
from services import email_verification as email_verification_service
from services.password_reset import consume_password_reset, issue_password_reset
from services.recovery_service import (
    consume_recovery_code,
    issue_recovery_code,
    reset_with_recovery_code,
)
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
RECOVERY_ACTION = "recovery"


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
        user, recovery_code = auth.register_user(db, data)

        return SignupOut(
            **UserOut.model_validate(user).model_dump(),
            recovery_code=recovery_code,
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
    # until the email link is consumed. Legacy accounts without a pending
    # verification record are not locked out during the transition.
    if not user.is_verified and user.email:
        pending = (
            db.query(EmailVerification)
            .filter(
                EmailVerification.user_id == user.id,
                EmailVerification.used_at.is_(None),
            )
            .first()
        )

        if pending is not None:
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




@router.post("/recovery/reset")
def recovery_reset(
    data: RecoveryResetRequest,
    db: Session = Depends(get_db),
):
    """Reset a password using a one-time recovery code (no email required)."""

    identifier = str(data.identifier or "").strip().lower()

    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )

    maybe_cleanup_rate_limits(db)

    allowed, retry_after = check_rate_limit(db, RECOVERY_ACTION, identifier)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    success = reset_with_recovery_code(
        db, identifier, data.recovery_code, data.new_password
    )

    if not success:
        blocked = record_failed_attempt(db, RECOVERY_ACTION, identifier)

        if blocked:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed attempts. Please try again later.",
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid recovery code or account",
        )

    reset_attempts(db, RECOVERY_ACTION, identifier)

    return {"message": "Password updated. You can now log in."}


@router.post("/recovery/code/ensure", response_model=RecoveryCodeOut)
def ensure_recovery_code(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):


    
    user, code = auth.ensure_recovery_code(db, current_user)

    if code is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A recovery code already exists. Use replace if needed.",
        )

    return RecoveryCodeOut(
        recovery_code=code,
        message="Save this recovery code somewhere safe. It will not be shown again.",
    )


@router.post("/recovery/code/rotate", response_model=RecoveryCodeOut)
def rotate_recovery_code(
    data: RotateRecoveryCodeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.password_hash or not verify_password(
        data.current_password, current_user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )

    new_code = issue_recovery_code(db, current_user)

    db.commit()

    return RecoveryCodeOut(
        recovery_code=new_code,
        message="Save this recovery code somewhere safe. It will not be shown again.",
    )


def _issue_email_password_reset(db: Session, identifier: str) -> tuple[bool, int]:
    user = auth.find_user_by_identifier(db, identifier)

    if user is None or not user.email:
        return True, 0

    from services.password_reset import issue_password_reset
    from services.email_templates import password_reset_email
    from services.link_request_limits import release_link_request, reserve_link_request

    allowed, retry_after = reserve_link_request(db, "password_reset", user.email)
    if not allowed:
        return False, retry_after

    token = issue_password_reset(db, user)
    link = build_reset_link(token)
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
        release_link_request(db, "password_reset", user.email)
        logger.warning(
            "password_reset_email_delivery_failed user_id=%s error=%s",
            user.id,
            getattr(result, "error", None),
        )

    return True, 0


@router.post("/recovery/email/request")
def email_recovery_request(
    data: EmailRecoveryRequest,
    db: Session = Depends(get_db),
):
    identifier = str(data.identifier or "").strip()

    maybe_cleanup_rate_limits(db)

    allowed, _ = check_rate_limit(db, "email_recovery", identifier)

    if not allowed:
        return {
            "message": "If the account exists, a reset link has been sent."
        }

    sent, retry_after = _issue_email_password_reset(db, identifier)

    if not sent:
        minutes = max(1, (retry_after + 59) // 60)
        return {
            "message": f"Too many password reset requests. Please try again in {minutes} minute(s)."
        }

    return {
        "message": "If the account exists, a reset link has been sent."
    }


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
    user.is_verified = True
    db.add(user)
    db.commit()

    return {"message": "Password updated. You can now log in."}


# ---------------------------------------------------------------------------
# Email verification endpoints
# ---------------------------------------------------------------------------


def _verification_resend(db: Session, email: str) -> tuple[bool, int]:
    user = auth.find_user_by_identifier(db, email)

    if user is None or not user.email or user.is_verified:
        # Preserve a consistent response without revealing account existence.
        return True, 0

    from services import email_verification as ev_service
    from services.email_templates import verification_email
    from services.link_request_limits import release_link_request, reserve_link_request

    allowed, retry_after = reserve_link_request(db, "email_verification", user.email)
    if not allowed:
        return False, retry_after

    token = ev_service.issue_email_verification(db, user)
    link = ev_service.build_verification_link(token)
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

    return True, 0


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

    sent, retry_after = _verification_resend(db, email)

    if not sent:
        minutes = max(1, (retry_after + 59) // 60)
        return {
            "message": f"Too many verification link requests. Please try again in {minutes} minute(s)."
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
