from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging

from model import Activity, User
from auth.password import hash_password
from auth.jwt import create_access_token
from schemes.user import UserCreate
from services import verification_service
from services.google_auth import verify_google_token

logger = logging.getLogger(__name__)


def register_user(db: Session, user_data: UserCreate) -> tuple[User, bool]:
    """Create an unverified local account and send its first verification email.

    Returns the new user and whether the verification email was accepted by
    the mail provider. The account is committed before any mail is attempted
    so a provider outage never leaves a half-created user behind.
    """

    email = str(user_data.email).strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise ValueError("Email already registered")

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=email,
        password_hash=hash_password(user_data.password),
        is_verified=False,
        auth_provider="local",
        hp=100,
        level=1,
    )

    try:
        db.add(new_user)
        db.flush()

        db.add(
            Activity(
                user_id=new_user.id,
                type="signup",
                message=f"{new_user.full_name} joined Modo Up!",
            )
        )

        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    email_sent = verification_service.send_initial_verification(db, new_user)

    return new_user, email_sent


def _link_google_identity(user: User, google_id: str) -> bool:
    """Attach a verified Google identity to an account with the same email.

    Google has already proven control of the mailbox (``email_verified`` is
    checked before this runs), so linking is safe and avoids a duplicate
    account. A different Google id on the record is a genuine conflict.
    """

    if user.google_id is not None:
        return user.google_id == google_id

    user.google_id = google_id
    user.is_verified = True

    if user.password_hash is None:
        user.auth_provider = "google"

    return True


def authenticate_google_user(
    db: Session,
    google_token: str,
) -> tuple[User, str]:
    """Verify a Google ID token and return the matching MODO UP session."""

    google_user = verify_google_token(google_token)

    if google_user is None:
        raise ValueError("Invalid Google authentication token")

    google_id = google_user["google_id"]
    email = google_user["email"]
    full_name = google_user["full_name"]

    user = db.query(User).filter(User.google_id == google_id).first()

    if user:
        return user, create_access_token(user.id)

    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        if not _link_google_identity(existing_user, google_id):
            raise ValueError(
                "This email is already linked to a different Google account."
            )

        db.commit()
        db.refresh(existing_user)

        return existing_user, create_access_token(existing_user.id)

    new_user = User(
        full_name=full_name,
        email=email,
        password_hash=None,
        google_id=google_id,
        auth_provider="google",
        is_verified=True,
        hp=100,
        level=1,
    )

    try:
        db.add(new_user)
        db.flush()

        db.add(
            Activity(
                user_id=new_user.id,
                type="signup",
                message=f"{new_user.full_name} joined Modo Up!",
            )
        )

        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Could not create Google account. Please try again.")

    return new_user, create_access_token(new_user.id)
