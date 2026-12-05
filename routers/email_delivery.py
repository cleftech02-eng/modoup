import hashlib
import hmac
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from auth.dependencies import require_admin
from config import get_settings
from database import get_db
from model import EmailDeliveryEvent, User

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Email Delivery"])


def _webhook_secret() -> str:
    return (get_settings().BREVO_WEBHOOK_SECRET or "").strip()


def _authorized_webhook(request: Request) -> bool:
    secret = _webhook_secret()
    if not secret:
        return False

    authorization = request.headers.get("Authorization", "")
    if authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        if token and hmac.compare_digest(token, secret):
            return True

    header_secret = request.headers.get("X-Brevo-Webhook-Secret", "").strip()
    if header_secret and hmac.compare_digest(header_secret, secret):
        return True

    return False


def _normalize_event(value: str | None) -> str:
    value = (value or "").strip().lower()
    return value or "unknown"


def _event_timestamp(payload: dict) -> int | None:
    for key in ("ts_event", "ts", "timestamp"):
        value = payload.get(key)
        if value is None:
            continue
        try:
            number = int(value)
        except (TypeError, ValueError):
            continue
        # Brevo ts_epoch is milliseconds; normalize any 13-digit value.
        if number > 10_000_000_000:
            number //= 1000
        return number

    value = payload.get("ts_epoch")
    if value is None:
        return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    if number > 10_000_000_000:
        number //= 1000
    return number


def _recipient_hash(email: str | None) -> str | None:
    if not email:
        return None
    return hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()


def _message_id(payload: dict) -> str | None:
    for key in ("message-id", "message_id", "messageId", "id"):
        value = payload.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _process_event(db: Session, payload: dict) -> None:
    if not isinstance(payload, dict):
        return

    message_id = _message_id(payload)
    if not message_id:
        return

    event = _normalize_event(payload.get("event"))
    recipient_email = payload.get("email")
    recipient_hash = _recipient_hash(recipient_email if isinstance(recipient_email, str) else None)
    new_ts = _event_timestamp(payload)

    error = None
    if event in {"hard_bounce", "soft_bounce", "blocked", "invalid_email", "spam", "error", "deferred"}:
        error = payload.get("reason") or payload.get("description")
        if error is not None:
            error = str(error)[:500]

    record = db.query(EmailDeliveryEvent).filter(
        EmailDeliveryEvent.brevo_message_id == message_id
    ).first()

    if record is None:
        record = EmailDeliveryEvent(
            brevo_message_id=message_id,
            email_type="transactional",
            recipient_hash=recipient_hash,
            status=event,
            last_event=event,
            event_ts=new_ts,
            error=error,
        )
        db.add(record)
        db.commit()
        return

    # Idempotency: ignore an identical redelivery.
    if record.last_event == event and record.event_ts == new_ts:
        return

    # Out-of-order protection: do not let an older or timestampless event
    # overwrite a newer delivery/bounce state.
    if record.event_ts is not None and new_ts is not None and new_ts < record.event_ts:
        return
    if record.event_ts is not None and new_ts is None:
        return

    record.status = event
    record.last_event = event
    if new_ts is not None:
        record.event_ts = new_ts
    if error is not None:
        record.error = error
    if recipient_hash and not record.recipient_hash:
        record.recipient_hash = recipient_hash

    db.commit()


@router.post("/webhooks/brevo", status_code=status.HTTP_202_ACCEPTED)
async def brevo_webhook(request: Request, db: Session = Depends(get_db)):
    if not _authorized_webhook(request):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook credentials")

    try:
        payload = await request.json()
    except Exception:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload")

    if isinstance(payload, list):
        for item in payload:
            _process_event(db, item if isinstance(item, dict) else {})
    elif isinstance(payload, dict):
        # Brevo may wrap a single event or send a list under "events".
        if isinstance(payload.get("events"), list):
            for item in payload["events"]:
                _process_event(db, item if isinstance(item, dict) else {})
        else:
            _process_event(db, payload)
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payload structure")

    return {"accepted": True}


@router.get("/admin/email-deliveries")
def list_email_deliveries(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    limit = max(1, min(limit, 200))
    rows = (
        db.query(EmailDeliveryEvent)
        .order_by(EmailDeliveryEvent.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": row.id,
            "email_type": row.email_type,
            "brevo_message_id": row.brevo_message_id,
            "recipient_hash": row.recipient_hash,
            "status": row.status,
            "last_event": row.last_event,
            "error": row.error,
            "event_ts": row.event_ts,
            "created_at": row.created_at,
            "updated_at": row.updated_at,
        }
        for row in rows
    ]
