"""The reset request must return one neutral response for every outcome."""

import hashlib
import uuid
from contextlib import contextmanager

import pytest

from auth.password import hash_password
from model import EmailSendLimit, PasswordReset, User
from services import email_dispatch
from services.email_service import EmailDeliveryResult

NEUTRAL_MESSAGE = "If an account exists, a reset link has been sent."
NEUTRAL_BODY = {"message": NEUTRAL_MESSAGE}

REQUEST_PATHS = [
    "/auth/recovery/email/request",
    "/auth/password-reset/request",
    "/auth/forgot-password",
]


def _make_user(db_session, email=None):
    email = email or f"user-{uuid.uuid4().hex}@example.com"

    user = User(
        full_name="Tester",
        username=f"user-{uuid.uuid4().hex[:8]}",
        email=email,
        password_hash=hash_password("Password123!"),
        is_verified=True,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user, email


def _stub_delivery(monkeypatch, *, ok, calls=None):
    """Replace the provider call made by the queued dispatch job."""

    def fake_send(**kwargs):
        if calls is not None:
            calls.append(kwargs)
        return EmailDeliveryResult(
            ok=ok, provider="brevo", error=None if ok else "http_500"
        )

    monkeypatch.setattr("services.email_service.send_email", fake_send)
    monkeypatch.setattr("routers.auth.email_configured", lambda: True)


@pytest.fixture(autouse=True)
def _clear_dedupe():
    email_dispatch._recent_jobs.clear()
    yield
    email_dispatch._recent_jobs.clear()


@pytest.fixture(autouse=True)
def _job_session(monkeypatch, db_session):
    """Queued jobs share the test's transactional session."""

    @contextmanager
    def _session():
        yield db_session

    monkeypatch.setattr(email_dispatch, "job_session", _session)


def _email_hash(email):
    return hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()


@pytest.mark.parametrize("path", REQUEST_PATHS)
def test_unknown_and_registered_requests_return_identical_responses(
    client, db_session, monkeypatch, path
):
    delivered_calls = []
    _stub_delivery(monkeypatch, ok=True, calls=delivered_calls)

    unknown = client.post(
        path, json={"identifier": f"missing-{uuid.uuid4().hex}@example.com"}
    )

    user, email = _make_user(db_session)
    delivered = client.post(path, json={"identifier": email})

    failed_calls = []
    _stub_delivery(monkeypatch, ok=False, calls=failed_calls)

    user2, email2 = _make_user(db_session)
    failed = client.post(path, json={"identifier": email2})

    assert unknown.status_code == delivered.status_code == failed.status_code == 200
    assert unknown.json() == delivered.json() == failed.json() == NEUTRAL_BODY

    # Delivery is still attempted for the accounts that exist, and only those.
    assert len(delivered_calls) == 1 and delivered_calls[0]["to"] == email
    assert len(failed_calls) == 1 and failed_calls[0]["to"] == email2


def test_throttled_request_returns_the_same_response_and_skips_delivery(
    client, db_session, monkeypatch
):
    calls = []
    _stub_delivery(monkeypatch, ok=True, calls=calls)

    user, email = _make_user(db_session)

    for _ in range(5):
        response = client.post("/auth/recovery/email/request", json={"identifier": email})
        assert response.status_code == 200
        assert response.json() == NEUTRAL_BODY

    assert len(calls) == 5

    sixth = client.post("/auth/recovery/email/request", json={"identifier": email})
    unknown = client.post(
        "/auth/recovery/email/request",
        json={"identifier": f"missing-{uuid.uuid4().hex}@example.com"},
    )

    assert sixth.status_code == 200
    assert sixth.json() == unknown.json() == NEUTRAL_BODY
    # The cooldown blocks the send instead of announcing itself in the response.
    assert len(calls) == 5

    row = (
        db_session.query(EmailSendLimit)
        .filter_by(purpose="password_reset", email_hash=_email_hash(email))
        .first()
    )
    assert row is not None
    assert row.send_count == 5


def test_rate_limit_message_does_not_reveal_a_cooldown(client, db_session, monkeypatch):
    _stub_delivery(monkeypatch, ok=True)

    user, email = _make_user(db_session)

    for _ in range(6):
        response = client.post("/auth/recovery/email/request", json={"identifier": email})
        assert response.json() == NEUTRAL_BODY

    body = response.text.lower()

    for leaked in ("too many", "cooldown", "minute", "retry", "delivery_failed"):
        assert leaked not in body


def test_failed_delivery_keeps_a_previously_usable_reset_link(
    client, db_session, monkeypatch
):
    user, email = _make_user(db_session)

    from services.password_reset import consume_password_reset, issue_password_reset

    token = issue_password_reset(db_session, user)

    _stub_delivery(monkeypatch, ok=False)

    response = client.post("/auth/recovery/email/request", json={"identifier": email})
    assert response.json() == NEUTRAL_BODY

    records = db_session.query(PasswordReset).filter(PasswordReset.user_id == user.id).all()
    assert len(records) == 1
    assert records[0].token_hash == hashlib.sha256(token.encode("utf-8")).hexdigest()

    consumed = consume_password_reset(db_session, token)
    assert consumed is not None
    assert consumed.id == user.id


def test_failed_delivery_releases_the_reserved_attempt(client, db_session, monkeypatch):
    user, email = _make_user(db_session)

    _stub_delivery(monkeypatch, ok=False)

    client.post("/auth/recovery/email/request", json={"identifier": email})

    row = (
        db_session.query(EmailSendLimit)
        .filter_by(purpose="password_reset", email_hash=_email_hash(email))
        .first()
    )
    assert row is not None
    assert row.send_count == 0


def test_delivery_failure_does_not_expose_provider_details(
    client, db_session, monkeypatch
):
    user, email = _make_user(db_session)

    monkeypatch.setattr(
        "services.email_service.send_email",
        lambda **kwargs: EmailDeliveryResult(
            ok=False, provider="brevo", error="http_401_invalid_api_key"
        ),
    )
    monkeypatch.setattr("routers.auth.email_configured", lambda: True)

    response = client.post("/auth/recovery/email/request", json={"identifier": email})

    assert response.status_code == 200
    assert response.json() == NEUTRAL_BODY

    body = response.text.lower()

    for leaked in ("brevo", "http_401", "api_key", "provider", "delivery_failed", "error"):
        assert leaked not in body
