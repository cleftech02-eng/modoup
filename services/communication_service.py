"""Platform communication helpers for MODO UP.

This service keeps email delivery optional and learner-controlled. It never
changes authentication behaviour.
"""

from sqlalchemy.orm import Session

from model import User
from services import email_service
from services.email_templates import (
    achievement_email,
    announcement_email,
    lesson_completed_email,
    milestone_email,
    security_notice_email,
    welcome_email,
)


OPTIONAL_PREFERENCE_FIELDS = (
    "notify_lesson_completion",
    "notify_achievements",
    "notify_milestones",
    "notify_reminders",
    "subscribe_announcements",
)


def ensure_unsubscribe_token(user: User) -> str:
    if not user.email_unsubscribe_token:
        user.email_unsubscribe_token = email_service.make_unsubscribe_token()
    return user.email_unsubscribe_token


def preferences_payload(user: User) -> dict:
    token = ensure_unsubscribe_token(user)
    settings_base = None
    try:
        from config import get_settings

        settings_base = get_settings().BASE_URL.rstrip("/")
    except Exception:  # noqa: BLE001
        settings_base = ""

    unsubscribe_url = f"{settings_base}/email/unsubscribe?token={token}" if settings_base else None

    return {
        "email": user.email,
        "notify_lesson_completion": bool(user.notify_lesson_completion),
        "notify_achievements": bool(user.notify_achievements),
        "notify_milestones": bool(user.notify_milestones),
        "notify_reminders": bool(user.notify_reminders),
        "subscribe_announcements": bool(user.subscribe_announcements),
        "unsubscribe_url": unsubscribe_url,
    }


def update_preferences(user: User, payload: dict) -> User:
    for field in OPTIONAL_PREFERENCE_FIELDS:
        if field in payload and payload[field] is not None:
            setattr(user, field, bool(payload[field]))
    return user


def send_welcome_email(user: User) -> bool:
    if not user.email or not email_service.email_configured():
        return False

    message = welcome_email(user.full_name)
    result = email_service.send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="welcome",
        recipient_ref=str(user.id),
    )
    return bool(result)


def send_lesson_completed_email(user: User, lesson_title: str, xp_reward: int) -> bool:
    if (
        not user.email
        or not user.notify_lesson_completion
        or not email_service.email_configured()
    ):
        return False

    message = lesson_completed_email(user.full_name, lesson_title, xp_reward)
    result = email_service.send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="lesson_completed",
        recipient_ref=str(user.id),
    )
    return bool(result)


def send_achievement_emails(user: User, badges: list) -> int:
    if not user.email or not user.notify_achievements or not email_service.email_configured():
        return 0

    sent = 0
    for badge in badges or []:
        message = achievement_email(
            user.full_name,
            getattr(badge, "name", None) or getattr(badge, "badge", {}).get("name", "Achievement"),
            getattr(badge, "description", None)
            or getattr(getattr(badge, "badge", None), "description", None)
            or "",
        )
        result = email_service.send_email(
            to=user.email,
            subject=message["subject"],
            text=message["text"],
            html=message["html"],
            event_type="achievement_unlocked",
            recipient_ref=str(user.id),
        )
        if result:
            sent += 1
    return sent


def send_milestone_email(user: User, level: int) -> bool:
    if not user.email or not user.notify_milestones or not email_service.email_configured():
        return False

    message = milestone_email(user.full_name, level)
    result = email_service.send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="milestone",
        recipient_ref=str(user.id),
    )
    return bool(result)


def send_security_notice(user: User, event: str) -> bool:
    if not user.email or not email_service.email_configured():
        return False

    message = security_notice_email(user.full_name, event)
    result = email_service.send_email(
        to=user.email,
        subject=message["subject"],
        text=message["text"],
        html=message["html"],
        event_type="security_notice",
        recipient_ref=str(user.id),
    )
    return bool(result)


def send_announcement(
    db: Session, subject: str, content: str
) -> dict[str, int]:
    if not email_service.email_configured():
        return {"eligible": 0, "sent": 0, "failed": 0}

    eligible_users = (
        db.query(User)
        .filter(
            User.email.isnot(None),
            User.subscribe_announcements.is_(True),
        )
        .all()
    )

    sent = 0
    failed = 0
    for user in eligible_users:
        token = ensure_unsubscribe_token(user)
        db.add(user)
        message = announcement_email(subject, content, _unsubscribe_url(token))
        result = email_service.send_email(
            to=user.email,
            subject=message["subject"],
            text=message["text"],
            html=message["html"],
            event_type="announcement",
            recipient_ref=str(user.id),
        )
        if result:
            sent += 1
        else:
            failed += 1

    try:
        db.commit()
    except Exception:  # noqa: BLE001
        db.rollback()

    return {"eligible": len(eligible_users), "sent": sent, "failed": failed}


def _unsubscribe_url(token: str) -> str:
    try:
        from config import get_settings

        base = get_settings().BASE_URL.rstrip("/")
    except Exception:  # noqa: BLE001
        base = ""
    return f"{base}/email/unsubscribe?token={token}"


def unsubscribe_by_token(db: Session, token: str) -> User | None:
    user = db.query(User).filter(User.email_unsubscribe_token == token).first()
    if user is None:
        return None

    user.notify_lesson_completion = False
    user.notify_achievements = False
    user.notify_milestones = False
    user.notify_reminders = False
    user.subscribe_announcements = False
    db.add(user)
    db.commit()
    return user