import pytest
import uuid

from auth.password import hash_password
from model import PasswordReset, User


def _make_user(db_session, email=None, password="Password123!"):
    email = email or f"user-{uuid.uuid4().hex}@example.com"

    user = User(
        full_name="Tester",
        username=f"user-{uuid.uuid4().hex[:8]}",
        email=email,
        password_hash=hash_password(password),
        is_verified=True,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user, email, password


def test_reset_request_does_not_reveal_account_existence(client, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    sent = []

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(
        email_service,
        "send_email",
        lambda **kwargs: sent.append(kwargs) or True,
    )
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    unknown = client.post(
        "/auth/recovery/email/request",
        json={"identifier": f"nobody-{uuid.uuid4().hex}@example.com"},
    )

    assert unknown.status_code == 200
    assert sent == []
    assert unknown.json() == {
        "message": "If an account exists, a reset link has been sent."
    }


def test_reset_request_sends_link_for_existing_account(client, db_session, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    sent = []

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(
        email_service,
        "send_email",
        lambda **kwargs: sent.append(kwargs) or True,
    )
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    user, email, _ = _make_user(db_session)

    response = client.post(
        "/auth/recovery/email/request",
        json={"identifier": email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "If an account exists, a reset link has been sent."
    }
    assert len(sent) == 1
    assert "reset-password.html?token=" in sent[0]["text"]

    db_session.refresh(user)
    record = (
        db_session.query(PasswordReset)
        .filter(PasswordReset.user_id == user.id)
        .first()
    )
    assert record is not None


def test_failed_delivery_stores_no_token_and_stays_neutral(client, db_session, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "send_email", lambda *a, **k: False)

    user, email, _ = _make_user(db_session)

    response = client.post(
        "/auth/recovery/email/request",
        json={"identifier": email},
    )

    assert response.status_code == 200
    # Anonymous failures look exactly like a successful request.
    assert response.json() == {
        "message": "If an account exists, a reset link has been sent."
    }

    record = (
        db_session.query(PasswordReset)
        .filter(PasswordReset.user_id == user.id)
        .first()
    )
    assert record is None


def test_reset_confirm_requires_matching_passwords(client, db_session):
    user, email, _ = _make_user(db_session)

    from services.password_reset import issue_password_reset

    token = issue_password_reset(db_session, user)

    response = client.post(
        "/auth/recovery/email/confirm",
        json={
            "token": token,
            "new_password": "NewPassword456!",
            "confirm_password": "Different789!",
        },
    )

    assert response.status_code == 400
    assert "match" in response.json()["detail"].lower()

    # The token was not consumed by a rejected confirmation.
    from services.password_reset import consume_password_reset

    assert consume_password_reset(db_session, token) is not None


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
