"""Asynchronous dispatch for authentication link emails.

The provider's HTTP call used to happen inside the request, so a slow Brevo
response held the user's password-reset or verification request open, and a
registered address answered measurably later than an unknown one. Here the
request only generates the token and hands a job to FastAPI's background task
list; the provider call, the token write and the rate-limit release happen
after the response has been sent.

Order matters for safety: the token is stored **after** the provider accepts
the message, exactly as before. A failed delivery therefore never replaces a
link the user can still use, and a failed job releases the rate-limit slot it
reserved.

Queue limitations (this is not a durable queue)
-----------------------------------------------
* The "queue" is the request's own ``BackgroundTasks`` list, held in the worker
  process. A crash, deploy or Render restart between the response and the job
  drops that job silently. The reserved slot is then spent without an email.
* One attempt per job and no retry: a provider error is logged and the slot is
  released, and the user can ask for a new link.
* Duplicate suppression is per process. A job is identified by purpose, user and
  token, so the same link is never mailed twice; two different links are two
  different jobs, which is what the rate limits already bound.

A durable queue (Celery/RQ with Redis, or a jobs table plus a worker process)
would remove those limits but needs either money or a schema change. Moving to
one later means replacing ``enqueue`` with a broker publish; callers do not
change.
"""

import hashlib
import logging
import time
from contextlib import contextmanager
from dataclasses import dataclass

from fastapi import BackgroundTasks

from services.email_service import EmailDeliveryResult

logger = logging.getLogger(__name__)

PURPOSE_PASSWORD_RESET = "password_reset"
PURPOSE_EMAIL_VERIFICATION = "email_verification"

# A job is only ever scheduled once per token, so a short window is enough to
# catch a double-scheduled task without touching legitimate repeat requests.
DEDUPE_TTL_SECONDS = 600
DEDUPE_MAX_ENTRIES = 512

_recent_jobs: dict[str, float] = {}


@dataclass(frozen=True)
class LinkEmailJob:
    """Everything a queued link email needs, captured before the response."""

    purpose: str
    user_id: int
    email: str
    raw_token: str
    subject: str
    text: str
    html: str
    recipient_ref: str

    def idempotency_key(self) -> str:
        """Stable, non-secret key. The token itself never reaches a log."""

        material = f"{self.purpose}:{self.user_id}:{self.raw_token}"
        return hashlib.sha256(material.encode("utf-8")).hexdigest()[:32]


@contextmanager
def job_session():
    """Database session for a queued job.

    Production opens a fresh session because FastAPI closes the request's
    session before background tasks run. Tests replace this with their
    transactional session.
    """

    from database import SessionLocal

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _is_duplicate(key: str) -> bool:
    now = time.monotonic()
    cutoff = now - DEDUPE_TTL_SECONDS

    for existing_key, seen_at in list(_recent_jobs.items()):
        if seen_at < cutoff:
            _recent_jobs.pop(existing_key, None)

    if key in _recent_jobs:
        return True

    if len(_recent_jobs) >= DEDUPE_MAX_ENTRIES:
        _recent_jobs.clear()

    _recent_jobs[key] = now
    return False


def enqueue(background: BackgroundTasks | None, job: LinkEmailJob) -> bool:
    """Queue ``job`` for delivery. Returns False when it was a duplicate.

    Without a background task list the message is sent inline so callers that
    are not handling a request still deliver their mail.
    """

    if _is_duplicate(job.idempotency_key()):
        logger.info(
            "link_email_deduplicated purpose=%s user_id=%s", job.purpose, job.user_id
        )
        return False

    if background is None:
        run(job)
        return True

    background.add_task(run, job)
    return True


def run(job: LinkEmailJob) -> None:
    """Deliver one link email, then store the token or release the slot."""

    from services.email_service import send_email

    try:
        result = send_email(
            to=job.email,
            subject=job.subject,
            text=job.text,
            html=job.html,
            event_type=job.purpose,
            recipient_ref=job.recipient_ref,
        )
    except Exception as exc:  # noqa: BLE001 - a job must never raise
        logger.warning(
            "link_email_dispatch_error purpose=%s user_id=%s error=%s",
            job.purpose,
            job.user_id,
            type(exc).__name__,
        )
        result = EmailDeliveryResult(ok=False, error=type(exc).__name__)

    try:
        with job_session() as db:
            if not result:
                _release(db, job, getattr(result, "error", None))
                return
            _store_token(db, job)
    except Exception as exc:  # noqa: BLE001 - a job must never raise
        logger.warning(
            "link_email_job_failed purpose=%s user_id=%s error=%s",
            job.purpose,
            job.user_id,
            type(exc).__name__,
        )


def _release(db, job: LinkEmailJob, error) -> None:
    from services.link_request_limits import release_link_request

    try:
        release_link_request(db, job.purpose, job.email)
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "link_email_release_failed purpose=%s user_id=%s error=%s",
            job.purpose,
            job.user_id,
            type(exc).__name__,
        )

    logger.warning(
        "link_email_delivery_failed purpose=%s user_id=%s error=%s",
        job.purpose,
        job.user_id,
        error,
    )


def _store_token(db, job: LinkEmailJob) -> None:
    from model import User

    user = db.get(User, job.user_id)

    if user is None:
        logger.warning(
            "link_token_store_skipped purpose=%s user_id=%s reason=missing_user",
            job.purpose,
            job.user_id,
        )
        return

    if job.purpose == PURPOSE_PASSWORD_RESET:
        from services.password_reset import store_password_reset

        store_password_reset(db, user, job.raw_token)
        return

    from services.email_verification import store_email_verification

    store_email_verification(db, user, job.raw_token)
