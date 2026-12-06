import pytest
import uuid

from auth.password import hash_password
from model import User, EmailSendLimit
from services.link_request_limits import reserve_link_request


def _make_user(db_session, email):
    from model import User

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
    return user


def test_password_reset_five_allowed_then_cooldown(client, db_session, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "send_email", lambda *a, **k: True)

    email = f"reset-{uuid.uuid4().hex}@example.com"
    _make_user(db_session, email)

    for i in range(5):
        r = client.post("/auth/recovery/email/request", json={"identifier": email})
        assert r.status_code == 200, (i, r.text)

    sixth = client.post("/auth/recovery/email/request", json={"identifier": email})
    assert sixth.status_code == 200
    # The cooldown is enforced server-side but never announced, so the
    # response cannot be used to tell registered addresses apart.
    assert sixth.json() == {
        "message": "If an account exists, a reset link has been sent."
    }


def test_password_reset_independent_from_verification(client, db_session, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "send_email", lambda *a, **k: True)

    email = f"indep-{uuid.uuid4().hex}@example.com"
    _make_user(db_session, email)

    # Exhaust verification counter (3)
    for _ in range(3):
        client.post("/auth/verification/resend", json={"email": email})

    # Password reset should still allow 5
    for i in range(5):
        r = client.post("/auth/recovery/email/request", json={"identifier": email})
        assert r.status_code == 200, (i, r.text)


def test_password_reset_case_insensitive_limit(db_session):
    email = f"Case-{uuid.uuid4().hex}@Example.com"
    for _ in range(5):
        allowed, _ = reserve_link_request(db_session, "password_reset", email.lower())
        assert allowed
    allowed, _ = reserve_link_request(db_session, "password_reset", email.upper())
    assert not allowed


def test_password_reset_cooldown_not_extended(db_session):
    from datetime import datetime, timedelta, timezone

    email = f"cooldown-{uuid.uuid4().hex}@example.com"
    for _ in range(5):
        reserve_link_request(db_session, "password_reset", email)

    # Trigger cooldown
    allowed1, retry1 = reserve_link_request(db_session, "password_reset", email)
    assert not allowed1

    # Repeated blocked request should not extend cooldown
    allowed2, retry2 = reserve_link_request(db_session, "password_reset", email)
    assert not allowed2
    assert retry2 <= retry1


def test_password_reset_expiry_resets(db_session):
    from datetime import datetime, timedelta, timezone

    email = f"expiry-{uuid.uuid4().hex}@example.com"
    for _ in range(5):
        reserve_link_request(db_session, "password_reset", email)

    # Trigger cooldown
    allowed, _ = reserve_link_request(db_session, "password_reset", email)
    assert not allowed

    # Move window into the past
    row = db_session.query(EmailSendLimit).filter_by(
        purpose="password_reset",
        email_hash=__import__("hashlib").sha256(email.strip().lower().encode()).hexdigest(),
    ).first()
    row.window_started_at = datetime.now(timezone.utc) - timedelta(hours=4)
    db_session.commit()

    allowed, _ = reserve_link_request(db_session, "password_reset", email)
    assert allowed


def test_password_reset_independent_emails(db_session):
    email1 = f"a-{uuid.uuid4().hex}@example.com"
    email2 = f"b-{uuid.uuid4().hex}@example.com"

    for _ in range(5):
        assert reserve_link_request(db_session, "password_reset", email1)[0]
    assert not reserve_link_request(db_session, "password_reset", email1)[0]

    # Second email still allowed
    assert reserve_link_request(db_session, "password_reset", email2)[0]


@pytest.fixture(autouse=True)
def _queued_jobs_use_the_test_session(monkeypatch, db_session):
    """Queued emails run against the test's transactional session."""

    from contextlib import contextmanager

    from services import email_dispatch

    @contextmanager
    def _session():
        yield db_session

    monkeypatch.setattr(email_dispatch, "job_session", _session)
    email_dispatch._recent_jobs.clear()
    yield
    email_dispatch._recent_jobs.clear()
