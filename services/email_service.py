import hashlib
import html as _html
import logging
import secrets
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from urllib.parse import urlencode

import resend

from config import get_settings

settings = get_settings()

logger = logging.getLogger(__name__)


class EmailConfigurationError(Exception):
    """Resend is not configured or its configuration is invalid."""


class EmailDeliveryError(Exception):
    """The email provider rejected or could not deliver the message."""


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


def _settings() -> "Settings":  # type: ignore[name-defined]
    return get_settings()


def _frontend_url() -> str:
    return get_settings().FRONTEND_URL.rstrip("/")


def create_verification_link(token: str) -> str:
    query = urlencode({"token": token})
    return f"{_frontend_url()}/verify-email.html?{query}"


def create_password_reset_link(token: str) -> str:
    query = urlencode({"token": token})
    return f"{_frontend_url()}/reset-password.html?{query}"


_BRAND_BLUE = "#1a6bff"
_BRAND_VIOLET = "#8b3dff"
_BRAND_BG = "#050818"


def _html_shell(title: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title}</title>
</head>
<body style="margin:0;padding:0;background:{_BRAND_BG};font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#e8ecff;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{_BRAND_BG};padding:32px 16px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:linear-gradient(160deg,rgba(18,26,70,.95),rgba(8,12,38,.98));border:1px solid rgba(70,110,255,.5);border-radius:20px;overflow:hidden;">
          <tr>
            <td style="padding:28px 32px 8px;text-align:center;">
              <div style="font-family:'Plus Jakarta Sans',system-ui,sans-serif;font-weight:800;font-size:26px;letter-spacing:-.02em;">
                <span style="color:{_BRAND_BLUE};">MODO</span> <span style="color:#ffffff;">UP</span>
              </div>
              <div style="height:3px;width:60px;margin:12px auto 0;background:linear-gradient(90deg,{_BRAND_BLUE},{_BRAND_VIOLET});border-radius:3px;"></div>
            </td>
          </tr>
          <tr>
            <td style="padding:24px 32px 32px;">
              {body_html}
            </td>
          </tr>
          <tr>
            <td style="padding:16px 32px 24px;text-align:center;color:#9aa3c7;font-size:12px;border-top:1px solid rgba(130,150,255,.18);">
              If you did not request this email, you can safely ignore it.<br>
              MODO UP Team
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def build_verification_email(
    email: str,
    verification_link: str,
    full_name: str = "Learner",
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = "Verify your MODO UP account"
    message["From"] = get_settings().MAIL_FROM
    message["To"] = email

    plain = f"""Hello {full_name},

Welcome to MODO UP!

Please verify your email by clicking the link below:

{verification_link}

This link expires in 5 hours.

If you did not create a MODO UP account, ignore this email.

MODO UP Team
"""

    safe_name = _html.escape(full_name)
    safe_link = _html.escape(verification_link)

    html = _html_shell(
        "Verify your MODO UP account",
        f"""
        <h1 style="margin:0 0 12px;font-size:22px;color:#ffffff;">Welcome, {safe_name}!</h1>
        <p style="margin:0 0 20px;line-height:1.6;color:#c3c9e6;">
          Thanks for joining MODO UP. Please verify your email address to activate your account.
        </p>
        <p style="text-align:center;margin:24px 0;">
          <a href="{safe_link}" style="display:inline-block;padding:14px 28px;border-radius:12px;background:linear-gradient(90deg,{_BRAND_BLUE},{_BRAND_VIOLET});color:#ffffff;text-decoration:none;font-weight:600;">Verify my email</a>
        </p>
        <p style="margin:20px 0 0;font-size:13px;color:#9aa3c7;line-height:1.5;">
          Or copy and paste this link into your browser:<br>
          <span style="word-break:break-all;color:#6ea0ff;">{safe_link}</span>
        </p>
        <p style="margin:20px 0 0;font-size:13px;color:#9aa3c7;">
          This link expires in 5 hours.
        </p>
        """,
    )

    message.set_content(plain)
    message.add_alternative(html, subtype="html")

    return message


def build_password_reset_email(
    email: str,
    reset_link: str,
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = "Reset your MODO UP password"
    message["From"] = get_settings().MAIL_FROM
    message["To"] = email

    plain = f"""Hello,

We received a request to reset your MODO UP password.

Use the link below to reset it:

{reset_link}

This link expires in 1 hour.

If you did not request a password reset, ignore this email.

MODO UP Team
"""

    safe_link = _html.escape(reset_link)

    html = _html_shell(
        "Reset your MODO UP password",
        f"""
        <h1 style="margin:0 0 12px;font-size:22px;color:#ffffff;">Reset your password</h1>
        <p style="margin:0 0 20px;line-height:1.6;color:#c3c9e6;">
          We received a request to reset the password for your MODO UP account.
        </p>
        <p style="text-align:center;margin:24px 0;">
          <a href="{safe_link}" style="display:inline-block;padding:14px 28px;border-radius:12px;background:linear-gradient(90deg,{_BRAND_BLUE},{_BRAND_VIOLET});color:#ffffff;text-decoration:none;font-weight:600;">Reset my password</a>
        </p>
        <p style="margin:20px 0 0;font-size:13px;color:#9aa3c7;line-height:1.5;">
          Or copy and paste this link into your browser:<br>
          <span style="word-break:break-all;color:#6ea0ff;">{safe_link}</span>
        </p>
        <p style="margin:20px 0 0;font-size:13px;color:#9aa3c7;">
          This link expires in 1 hour.
        </p>
        """,
    )

    message.set_content(plain)
    message.add_alternative(html, subtype="html")

    return message


def _extract_bodies(message: EmailMessage) -> tuple[str, str | None]:
    plain_part = message.get_body(preferencelist=("plain",))
    html_part = message.get_body(preferencelist=("html",))

    plain_text = plain_part.get_content() if plain_part is not None else ""
    html_text = html_part.get_content() if html_part is not None else None

    return plain_text, html_text


def _send_email(message: EmailMessage) -> None:
    current = get_settings()

    api_key = (current.RESEND_API_KEY or "").strip()
    if not api_key:
        logger.error("RESEND_API_KEY is not configured")
        raise EmailConfigurationError(
            "Email delivery is not configured. Missing RESEND_API_KEY."
        )

    sender = (current.MAIL_FROM or "").strip()
    if not sender:
        logger.error("MAIL_FROM is not configured")
        raise EmailConfigurationError(
            "Email delivery is not configured. Missing MAIL_FROM."
        )

    resend.api_key = api_key

    to_address = str(message["To"]).strip()
    subject = str(message["Subject"]).strip()

    plain_text, html_text = _extract_bodies(message)

    params = {
        "from": sender,
        "to": [to_address],
        "subject": subject,
        "text": plain_text,
    }

    if html_text:
        params["html"] = html_text

    try:
        resend.Emails.send(params)
    except Exception as exc:  # noqa: BLE001 - provider errors vary
        logger.exception("Resend email delivery failed")
        raise EmailDeliveryError(
            "We could not send the email right now. Please try again later."
        ) from exc


def send_verification_email(message: EmailMessage) -> None:
    _send_email(message)


def send_password_reset_email(message: EmailMessage) -> None:
    _send_email(message)
