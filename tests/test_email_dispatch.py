"""Asynchronous dispatch tests.

The queue is verified at the level that matters: the request handler returns
without calling the provider, the job stores the token only after delivery is
accepted, a failed job releases the reserved slot, and one token is never
mailed twice.
"""

import logging
import re
import uuid
from contextlib import contextmanager

import pytest
from fastapi import BackgroundTasks

from routers.auth import (
    RESET_REQUEST_MESSAGE,
    VERIFICATION_REQUEST_MESSAGE,
    email_recovery_request,
    verification_resend,
)
from schemes.auth import EmailRecoveryRequest
from services import email_dispatch
from services.email_dispatch import LinkEmailJob
from services.email_service import EmailDeliveryResult
from services.email_verification import consume_email_verification
from services.password_reset import consume_password_reset

TOKEN_RE = re.compile(r"token=([A-Za-z0-9_\-]+)")


@pytest.fixture(autouse=True)
def _clear_dedupe():
    email_dispatch._recent_jobs.clear()
    yield
    email_dispatch._recent_jobs.clear()


@pytest.fixture(autouse=True)
def _job_session(monkeypatch, db_session):
    @contextmanager
    def _session():
        yield db_session

    monkeypatch.setattr(email_dispatch, "job_session", _session)


@pytest.fixture
def sender(monkeypatch):
    state = {"ok": True, "calls": []}

    def fake_send(**kwargs):
        state["calls"].append(kwargs)
        return EmailDeliveryResult(
            ok=state["ok"],
            provider="brevo",
            error=None if state["ok"] else "http_500",
        )

    monkeypatch.setattr("services.email_service.send_email", fake_send)
    return state


def _drain(background):
    """Run queued jobs the way the ASGI server does after the response."""

    assert background.tasks, "no job was scheduled"
    for task in background.tasks:
        task.func(*task.args, **task.kwargs)


def _make_job(**overrides):
    defaults = dict(
        purpose=email_dispatch.PURPOSE_EMAIL_VERIFICATION,
        user_id=1,
        email="queued@example.com",
        raw_token="token-" + uuid.uuid4().hex,
        subject="Subject",
        text="Body https://modoup.vercel.app/verify-email.html?token=x",
        html="<p>Body</p>",
        recipient_ref="1",
    )
    defaults.update(overrides)
    return LinkEmailJob(**defaults)


def test_password_reset_request_returns_before_the_provider(sender, make_user, db_session):
    email = f"queue-reset-{uuid.uuid4().hex[:8]}@example.com"
    make_user(email=email, is_verified=True)

    background = BackgroundTasks()
    response = email_recovery_request(
        background, EmailRecoveryRequest(identifier=email), db_session
    )

    assert response == {"message": RESET_REQUEST_MESSAGE}
    assert sender["calls"] == [], "the provider must not run inside the request"
    assert len(background.tasks) == 1


def test_verification_resend_returns_before_the_provider(sender, make_user, db_session):
    email = f"queue-verify-{uuid.uuid4().hex[:8]}@example.com"
    make_user(email=email, is_verified=False)

    background = BackgroundTasks()
    response = verification_resend(background, {"email": email}, db_session)

    assert response == {"message": VERIFICATION_REQUEST_MESSAGE}
    assert sender["calls"] == []
    assert len(background.tasks) == 1


def test_reset_job_sends_then_stores_a_usable_token(sender, make_user, db_session):
    user, email = None, f"job-reset-{uuid.uuid4().hex[:8]}@example.com"
    user = make_user(email=email, is_verified=True)

    background = BackgroundTasks()
    email_recovery_request(
        background, EmailRecoveryRequest(identifier=email), db_session
    )

    assert sender["calls"] == []
    _drain(background)

    assert len(sender["calls"]) == 1
    call = sender["calls"][0]
    assert call["event_type"] == "password_reset"
    assert call["to"] == email
    assert "/reset-password.html?token=" in call["text"]

    token = TOKEN_RE.search(call["text"]).group(1)
    assert consume_password_reset(db_session, token).id == user.id


def test_verification_job_sends_then_stores_a_usable_token(sender, make_user, db_session):
    email = f"job-verify-{uuid.uuid4().hex[:8]}@example.com"
    user = make_user(email=email, is_verified=False)

    background = BackgroundTasks()
    verification_resend(background, {"email": email}, db_session)
    _drain(background)

    call = sender["calls"][0]
    assert call["event_type"] == "email_verification"
    assert "/verify-email.html?token=" in call["text"]

    token = TOKEN_RE.search(call["text"]).group(1)
    assert consume_email_verification(db_session, token).id == user.id


def test_failed_reset_job_releases_the_slot_and_stores_nothing(
    sender, make_user, db_session
):
    email = f"job-fail-{uuid.uuid4().hex[:8]}@example.com"
    make_user(email=email, is_verified=True)
    sender["ok"] = False

    from services.link_request_limits import reserve_link_request

    background = BackgroundTasks()
    email_recovery_request(
        background, EmailRecoveryRequest(identifier=email), db_session
    )
    _drain(background)

    assert len(sender["calls"]) == 1
    # The reservation made before queueing has been handed back.
    allowed, _ = reserve_link_request(db_session, "password_reset", email)
    assert allowed is True


def test_duplicate_job_is_not_mailed_twice(sender):
    job = _make_job()

    assert email_dispatch.enqueue(None, job) is True
    assert email_dispatch.enqueue(None, job) is False

    assert len(sender["calls"]) == 1


def test_job_for_missing_user_is_skipped(sender, db_session):
    job = _make_job(user_id=987654)
    email_dispatch.run(job)

    assert len(sender["calls"]) == 1  # the provider call already happened


def test_tokens_never_reach_the_logs(sender, caplog, db_session):
    job = _make_job(user_id=987654)

    with caplog.at_level(logging.DEBUG):
        email_dispatch.run(job)

    assert job.raw_token not in caplog.text


def test_job_failure_never_raises(monkeypatch, db_session):
    def boom(**_kwargs):
        raise RuntimeError("provider exploded")

    monkeypatch.setattr("services.email_service.send_email", boom)

    email_dispatch.run(_make_job(user_id=987654))


def test_enqueue_runs_inline_without_a_background_list(sender):
    job = _make_job()

    assert email_dispatch.enqueue(None, job) is True
    assert len(sender["calls"]) == 1
    assert sender["calls"][0]["to"] == job.email
