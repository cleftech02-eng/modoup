import re
from sqlalchemy import func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging

from model import Activity, User
from auth.password import hash_password
from auth.jwt import create_access_token
from schemes.user import UserCreate
from services.google_auth import verify_google_token
from services.recovery_service import issue_recovery_code

logger = logging.getLogger(__name__)


def normalize_username(value: str) -> str:
    return str(value).strip().lower()


def username_taken(db: Session, username: str, exclude_user_id: int | None = None) -> bool:
    username = normalize_username(username)

    query = db.query(User).filter(User.username == username)

    if exclude_user_id is not None:
        query = query.filter(User.id != exclude_user_id)

    return query.first() is not None


def email_taken(db: Session, email: str | None, exclude_user_id: int | None = None) -> bool:
    if not email:
        return False

    email = str(email).strip().lower()

    query = db.query(User).filter(func.lower(User.email) == email)

    if exclude_user_id is not None:
        query = query.filter(User.id != exclude_user_id)

    return query.first() is not None


def find_user_by_identifier(db: Session, identifier: str) -> User | None:
    """Resolve an account by username or email (case-insensitive)."""

    value = str(identifier or "").strip()

    if not value:
        return None

    lowered = value.lower()

    if "@" in lowered:
        return db.query(User).filter(func.lower(User.email) == lowered).first()

    return db.query(User).filter(func.lower(User.username) == lowered).first()


def generate_username_from_email(db: Session, email: str) -> str:
    """Derive a unique username from an email address, with a numeric suffix."""

    local_part = (email or "").split("@", 1)[0].lower()
    base = re.sub(r"[^a-z0-9_.-]", "", local_part) or "player"
    base = base[:20]

    candidate = base

    if not username_taken(db, candidate):
        return candidate

    for counter in range(2, 10000):
        candidate = f"{base}{counter}"

        if len(candidate) > 32:
            candidate = f"{base[:20]}{counter}"

        if not username_taken(db, candidate):
            return candidate

    return f"player{secrets_suffix()}"


def secrets_suffix() -> str:
    import secrets

    return str(secrets.randbelow(100000))


def register_user(db: Session, user_data: UserCreate) -> tuple[User, str | None]:
    """Create a local account in an unverified state.

    Returns ``(user, None)``. Verification is completed through the email link
    flow; recovery codes are not issued during normal registration.
    """

    email = str(user_data.email).strip().lower()

    if email_taken(db, email):
        raise ValueError("That email is already registered.")

    username = user_data.username

    if username:
        username = normalize_username(username)

        if username_taken(db, username):
            raise ValueError("That username is already taken.")
    else:
        username = generate_username_from_email(db, email)

    new_user = User(
        full_name=user_data.full_name.strip(),
        username=username,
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

        if username_taken(db, username):
            raise ValueError("That username is already taken.")

        if email_taken(db, email):
            raise ValueError("That email is already registered.")

        raise ValueError("Could not create the account. Please try again.")

    # Issue a verification token and send the verification email. Email
    # delivery must never block registration, but auth emails do not depend on
    # marketing preferences.
    try:
        from services import email_verification as ev_service
        from services import email_service
        from services.email_templates import verification_email
        from services.link_request_limits import release_link_request, reserve_link_request

        allowed, _ = reserve_link_request(db, "email_verification", new_user.email)
        if not allowed:
            logger.warning("verification_email_link_request_cooldown user_id=%s", new_user.id)
        else:
            token = ev_service.issue_email_verification(db, new_user)
            link = ev_service.build_verification_link(token)
            message = verification_email(new_user.full_name, link)
            result = email_service.send_email(
                to=new_user.email,
                subject=message["subject"],
                text=message["text"],
                html=message["html"],
                event_type="email_verification",
                recipient_ref=str(new_user.id),
            )

            if not result:
                release_link_request(db, "email_verification", new_user.email)
                logger.warning(
                    "verification_email_delivery_failed user_id=%s error=%s",
                    new_user.id,
                    getattr(result, "error", None),
                )
    except Exception:  # noqa: BLE001
        logger.warning("verification_email_delivery_exception user_id=%s", new_user.id)

    # Platform welcome email is optional and must never block registration.
    try:
        from services import communication_service

        communication_service.send_welcome_email(new_user)
    except Exception:  # noqa: BLE001
        pass

    return new_user, None


def authenticate_local_user(db: Session, identifier: str, password: str) -> User | None:
    user = find_user_by_identifier(db, identifier)

    if user is None or not user.password_hash:
        return None

    from auth.password import verify_password

    if not verify_password(password, user.password_hash):
        return None

    return user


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
        return user, create_access_token(user.id, user.token_version)

    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        if not _link_google_identity(existing_user, google_id):
            raise ValueError(
                "This email is already linked to a different Google account."
            )

        if not existing_user.username:
            existing_user.username = generate_username_from_email(db, email)

        db.commit()
        db.refresh(existing_user)

        return existing_user, create_access_token(
            existing_user.id, existing_user.token_version
        )

    new_user = User(
        full_name=full_name,
        username=generate_username_from_email(db, email),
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

    return new_user, create_access_token(new_user.id, new_user.token_version)


def ensure_recovery_code(db: Session, user: User) -> tuple[User, str | None]:
    """Issue a recovery code only when the account does not already have one.

    Never silently replaces an existing code; callers must use the explicit
    rotation endpoint (which requires the current password) for that.
    """

    from model import RecoveryCode

    existing = (
        db.query(RecoveryCode)
        .filter(RecoveryCode.user_id == user.id)
        .first()
    )

    if existing is not None:
        return user, None

    code = issue_recovery_code(db, user)

    db.commit()

    return user, code
