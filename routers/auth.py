from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from database import get_db
from model import User, EmailVerification
from auth.password import verify_password
from auth.jwt import create_access_token
from auth.dependencies import get_current_user
from services.email_service import build_verification_email, hash_verification_token
from schemes.user import Token, UserCreate, UserOut
from services import auth
from pydantic import BaseModel
from services.auth import authenticate_google_user
import hashlib
from jose import jwt
from auth.dependencies import oauth2_scheme
from model import RevokedToken
from schemes.password_reset import (
    ForgotPasswordRequest,
    ResetPasswordRequest
)

from services.password_reset import (
    request_password_reset,
    reset_user_password
)

from services.security_service import (
    check_rate_limit,
    record_failed_attempt,
    reset_attempts,
)
from config import get_settings

from services.email_service import (
    hash_verification_token,
    generate_verification_token,
    get_verification_expiry,
    create_verification_link,
    build_verification_email,
    send_verification_email,
)

import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)
settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Auth"])


LOGIN_ACTION = "login"


@router.get("/")
def root():
    return {
        "message": "Welcome to Modo Up API"
    }
class GoogleAuthRequest(BaseModel):
    token: str

@router.post(
    "/signup",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED
)
def signup(data: UserCreate, db: Session = Depends(get_db)):
    try:
        user = auth.register_user(db, data)
        return user

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    identifier = form.username.strip().lower()


    allowed, retry_after = check_rate_limit(db, LOGIN_ACTION, identifier)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )


    user = db.query(User).filter(User.email == identifier).first()

    if not user or not user.password_hash or not verify_password(
        form.password, user.password_hash
    ):
        blocked = record_failed_attempt(db, LOGIN_ACTION, identifier)

        if blocked:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed login attempts. Please try again later.",
            )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )


    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in."
        )


    reset_attempts(db, LOGIN_ACTION, identifier)


    return Token(
        access_token=create_access_token(user.id)
    )


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    expires_at = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc
    )


    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


    revoked_token = RevokedToken(
        token_hash=token_hash,
        expires_at=expires_at
    )

    db.add(revoked_token)
    db.commit()

    return {
        "message": "Successfully logged out."
    }


@router.get("/verify-email")
def verify_email(
    token: str,
    db: Session = Depends(get_db)
):

    token_hash = hash_verification_token(token)


    verification = db.query(EmailVerification).filter(
        EmailVerification.token_hash == token_hash
    ).first()

    if not verification:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification link"
        )


    if verification.used_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This verification link has already been used"
        )


    now = datetime.now(timezone.utc)
    expires_at = verification.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now >= expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification link has expired"
        )


    user = db.query(User).filter(
        User.id == verification.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


    user.is_verified = True
    verification.used_at = now

    db.commit()

    return {
        "message": "Email successfully verified. You can now log in."
    }
@router.post("/forgot-password", status_code=status.HTTP_200_OK)
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    request_password_reset(
        db=db,
        email=str(request.email)
    )

    return {
        "message": "If an account exists with that email, a password reset link will be sent."
    }

@router.post("/resend-verification")
def resend_verification(
    email: str,
    db: Session = Depends(get_db)
):
    normalized_email = email.strip().lower()

    user = db.query(User).filter(
        User.email == normalized_email
    ).first()

    if not user or user.is_verified:
        return {
            "message": "If the account exists, a verification email will be sent."
        }

    verification = db.query(EmailVerification).filter(
        EmailVerification.user_id == user.id
    ).first()

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Verification record not found."
        )

    raw_token = generate_verification_token()

    verification.token_hash = hash_verification_token(raw_token)
    verification.expires_at = get_verification_expiry()
    verification.used_at = None
    verification.resend_count += 1

    db.commit()

    verification_link = create_verification_link(raw_token)

    email_message = build_verification_email(
        email=user.email,
        verification_link=verification_link,
        full_name=user.full_name
    )

    try:
        send_verification_email(email_message)

    except Exception:
        logger.exception(
            "Verification resend failed for %s",
            normalized_email
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to send verification email. Please try again later."
        )

    return {
        "message": "Verification email sent successfully."
    }

@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    success = reset_user_password(
        db=db,
        token=request.token,
        new_password=request.new_password
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset link."
        )

    return {
        "message": "Your password has been reset successfully. You can now log in."
    }

@router.post("/google")
def google_login(
    request: GoogleAuthRequest,
    db: Session = Depends(get_db)
):
    try:
        user, access_token = authenticate_google_user(
            db=db,
            google_token=request.token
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
                "level": user.level
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )
