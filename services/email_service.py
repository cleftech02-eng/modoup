import secrets
import hashlib
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from urllib.parse import urlencode

from config import get_settings

settings = get_settings()


def generate_verification_token() -> str:
    return secrets.token_urlsafe(32)


def hash_verification_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_verification_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=5)


def generate_password_reset_token() -> str:
    return secrets.token_urlsafe(32)


def hash_password_reset_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_password_reset_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=1)


def _frontend_url() -> str:
    return settings.FRONTEND_URL.rstrip("/")


def create_verification_link(token: str) -> str:
    query = urlencode({"token": token})
    return f"{_frontend_url()}/verify-email.html?{query}"


def create_password_reset_link(token: str) -> str:
    query = urlencode({"token": token})
    return f"{_frontend_url()}/reset-password.html?{query}"


def build_verification_email(
    email: str,
    verification_link: str,
    full_name: str = "Learner"
) -> EmailMessage:

    message = EmailMessage()
    message["Subject"] = "Verify your MODO UP account"
    message["From"] = settings.MAIL_FROM
    message["To"] = email

    message.set_content(
        f"""
Hello {full_name},

Welcome to MODO UP!

Please verify your email by clicking the link below:

{verification_link}

This link expires in 5 hours.

If you did not create a MODO UP account, ignore this email.

MODO UP Team
"""
    )

    return message


def build_password_reset_email(
    email: str,
    reset_link: str
) -> EmailMessage:

    message = EmailMessage()
    message["Subject"] = "Reset your MODO UP password"
    message["From"] = settings.MAIL_FROM
    message["To"] = email

    message.set_content(
        f"""
Hello,

We received a request to reset your MODO UP password.

Use the link below to reset it:

{reset_link}

This link expires in 1 hour.

If you did not request a password reset, ignore this email.

MODO UP Team
"""
    )

    return message


def _send_email(message: EmailMessage) -> None:
    with smtplib.SMTP(
        settings.MAIL_SERVER,
        settings.MAIL_PORT,
        timeout=30
    ) as server:

        server.starttls()

        server.login(
            settings.MAIL_USERNAME,
            settings.MAIL_PASSWORD
        )

        server.send_message(message)


def send_verification_email(message: EmailMessage) -> None:
    _send_email(message)


def send_password_reset_email(message: EmailMessage) -> None:
    _send_email(message)
