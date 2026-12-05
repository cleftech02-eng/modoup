"""Email delivery for Modo Up platform communication.

Brevo is the preferred transactional provider. Resend remains available for
rollback when ``EMAIL_PROVIDER=resend``. Authentication flows must never depend
on this module being configured.
"""

import hashlib
import html
import logging
import secrets
from dataclasses import dataclass
from typing import Any

import requests

from config import get_settings

logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"
RESEND_API_URL = "https://api.resend.com/emails"
REQUEST_TIMEOUT = (5, 10)


class EmailNotConfigured(RuntimeError):
    """Raised when no email provider is configured or delivery fails."""


@dataclass
class EmailDeliveryResult:
    ok: bool
    provider: str = ""
    message_id: str | None = None
    error: str | None = None

    def __bool__(self) -> bool:
        return self.ok


def _provider_name() -> str:
    settings = get_settings()
    configured_provider = (getattr(settings, "EMAIL_PROVIDER", "") or "").strip().lower()

    if configured_provider in {"brevo", "resend"}:
        return configured_provider

    if getattr(settings, "BREVO_API_KEY", "") and getattr(settings, "MAIL_FROM", ""):
        return "brevo"

    if getattr(settings, "RESEND_API_KEY", "") and getattr(settings, "MAIL_FROM", ""):
        return "resend"

    return ""


def email_provider() -> str:
    return _provider_name()


def email_configured() -> bool:
    settings = get_settings()
    provider = _provider_name()

    if provider == "brevo":
        return bool(settings.BREVO_API_KEY and settings.MAIL_FROM)

    if provider == "resend":
        return bool(settings.RESEND_API_KEY and settings.MAIL_FROM)

    return False


def _recipient_reference(to: str) -> str:
    return hashlib.sha256(to.strip().lower().encode("utf-8")).hexdigest()[:12]


def _safe_error_text(value: Any) -> str:
    text = str(value or "")
    return text[:200]


def _brevo_payload(to: str, subject: str, text: str, html_content: str) -> dict[str, Any]:
    settings = get_settings()

    sender_name = (getattr(settings, "MAIL_FROM_NAME", "") or "Modo Up").strip()

    return {
        "sender": {
            "email": settings.MAIL_FROM,
            "name": sender_name,
        },
        "to": [{"email": to}],
        "subject": subject,
        "textContent": text,
        "htmlContent": html_content,
    }


def _resend_payload(to: str, subject: str, text: str, html_content: str) -> dict[str, Any]:
    settings = get_settings()

    return {
        "from": settings.MAIL_FROM,
        "to": [to],
        "subject": subject,
        "text": text,
        "html": html_content,
    }


def send_email(
    to: str,
    subject: str,
    text: str,
    html: str | None = None,
    *,
    event_type: str = "email",
    recipient_ref: str | None = None,
) -> EmailDeliveryResult:
    """Send one transactional email.

    The return value is truthy on success. Provider failures are logged without
    secrets and never raised.
    """

    if not to or "@" not in to:
        return EmailDeliveryResult(ok=False, provider=_provider_name(), error="invalid_recipient")

    if not email_configured():
        return EmailDeliveryResult(ok=False, provider=_provider_name(), error="not_configured")

    settings = get_settings()
    provider = _provider_name()
    html_content = html or text
    ref = recipient_ref or _recipient_reference(to)

    try:
        if provider == "brevo":
            response = requests.post(
                BREVO_API_URL,
                headers={
                    "api-key": settings.BREVO_API_KEY,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                json=_brevo_payload(to, subject, text, html_content),
                timeout=REQUEST_TIMEOUT,
            )
        else:
            response = requests.post(
                RESEND_API_URL,
                headers={
                    "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=_resend_payload(to, subject, text, html_content),
                timeout=REQUEST_TIMEOUT,
            )

        if response.status_code >= 400:
            logger.warning(
                "email_delivery_failed event=%s provider=%s recipient=%s status=%s detail=%s",
                event_type,
                provider,
                ref,
                response.status_code,
                _safe_error_text(response.text),
            )
            return EmailDeliveryResult(ok=False, provider=provider, error=f"http_{response.status_code}")

        message_id = None
        try:
            payload = response.json()
            if isinstance(payload, dict):
                message_id = payload.get("messageId") or payload.get("id")
        except ValueError:
            message_id = None

        logger.info(
            "email_delivery_accepted event=%s provider=%s recipient=%s message_id=%s",
            event_type,
            provider,
            ref,
            message_id,
        )

        return EmailDeliveryResult(ok=True, provider=provider, message_id=message_id)

    except requests.Timeout as exc:
        logger.warning(
            "email_delivery_timeout event=%s provider=%s recipient=%s error=%s",
            event_type,
            provider,
            ref,
            type(exc).__name__,
        )
        return EmailDeliveryResult(ok=False, provider=provider, error="timeout")

    except requests.RequestException as exc:
        logger.warning(
            "email_delivery_error event=%s provider=%s recipient=%s error=%s",
            event_type,
            provider,
            ref,
            type(exc).__name__,
        )
        return EmailDeliveryResult(ok=False, provider=provider, error=type(exc).__name__)

    except Exception as exc:  # noqa: BLE001 - email must never break user flows
        logger.warning(
            "email_delivery_error event=%s provider=%s recipient=%s error=%s",
            event_type,
            provider,
            ref,
            type(exc).__name__,
        )
        return EmailDeliveryResult(ok=False, provider=provider, error=type(exc).__name__)


def build_reset_link(token: str) -> str:
    settings = get_settings()

    base = (getattr(settings, "FRONTEND_URL", "") or "").rstrip("/")

    return f"{base}/reset-password.html?token={token}"


def make_unsubscribe_token() -> str:
    return secrets.token_urlsafe(32)


def hash_email_for_log(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()[:12]


def safe_html(value: str) -> str:
    return html.escape(value or "", quote=True)