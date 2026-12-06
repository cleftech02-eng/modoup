import uuid

import pytest

from auth.password import hash_password
from model import User
from services import auth as auth_service
from services import email_service


def _signup(client, username=None, email=None, password="Password123!"):
    username = username or f"user-{uuid.uuid4().hex[:12]}"
    email = email or f"{username}-{uuid.uuid4().hex[:8]}@example.com"

    payload = {
        "full_name": "Tester",
        "username": username,
        "email": email,
        "password": password,
        "confirm_password": password,
    }

    return client.post("/auth/signup", json=payload), username, email


def _create_user(db_session, username=None, email=None, password="Password123!", verified=True):
    username = username or f"user-{uuid.uuid4().hex[:12]}"
    email = email or f"{username}-{uuid.uuid4().hex[:8]}@example.com"

    user = User(
        full_name="Tester",
        username=username,
        email=email,
        password_hash=hash_password(password),
        is_verified=verified,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user, username, email


def test_registration_without_email(client):
    response = client.post(
        "/auth/signup",
        json={
            "full_name": "Tester",
            "username": f"noemail-{uuid.uuid4().hex[:8]}",
            "password": "Password123!",
        },
    )

    assert response.status_code == 422


def test_registration_with_email(client):
    email = f"with-{uuid.uuid4().hex}@example.com"

    response, username, returned_email = _signup(client, email=email)

    assert response.status_code == 201, response.text
    body = response.json()

    assert body["email"] == email
    assert body["has_email"] is True
    assert "recovery_code" not in body
    assert "has_recovery_code" not in body


def test_duplicate_username_rejected(client):
    username = f"dup-{uuid.uuid4().hex[:12]}"

    first, _, _ = _signup(client, username=username)
    assert first.status_code == 201

    second, _, _ = _signup(client, username=username)

    assert second.status_code == 400
    assert "username" in second.json()["detail"].lower()


def test_duplicate_email_rejected_when_supplied(client):
    email = f"dup-{uuid.uuid4().hex}@example.com"

    first, _, _ = _signup(client, email=email)
    assert first.status_code == 201

    second, _, _ = _signup(client, email=email)

    assert second.status_code == 400
    assert "email" in second.json()["detail"].lower()


def test_username_login(client, db_session):
    username = f"loginu-{uuid.uuid4().hex[:12]}"
    password = "Password123!"

    _create_user(db_session, username=username, password=password, verified=True)

    login = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )

    assert login.status_code == 200
    assert login.json()["access_token"]


def test_email_login(client, db_session):
    email = f"logine-{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    _create_user(db_session, email=email, password=password, verified=True)

    login = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )

    assert login.status_code == 200
    assert login.json()["access_token"]


def test_invalid_login_is_generic(client):
    response = client.post(
        "/auth/login",
        data={"username": "nobody", "password": "Password123!"},
    )

    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()


def test_password_reset_with_verified_email_where_configured(client, monkeypatch):
    email = f"reset-{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    response, username, returned_email = _signup(client, email=email, password=password)
    assert response.status_code == 201

    import routers.auth as auth_router

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "send_email", lambda *a, **k: True)

    request = client.post(
        "/auth/recovery/email/request",
        json={"identifier": email},
    )

    assert request.status_code == 200
    assert "reset link" in request.json()["message"].lower()


def test_email_reset_confirm_flow(client, db_session, monkeypatch):
    email = f"reset2-{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    response, username, returned_email = _signup(client, email=email, password=password)
    assert response.status_code == 201

    user = auth_service.find_user_by_identifier(db_session, email)
    assert user is not None

    from services.password_reset import issue_password_reset

    token = issue_password_reset(db_session, user)

    new_password = "NewPassword456!"

    confirm = client.post(
        "/auth/recovery/email/confirm",
        json={
            "token": token,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )

    assert confirm.status_code == 200, confirm.text

    old_login = client.post(
        "/auth/login", data={"username": email, "password": password}
    )
    assert old_login.status_code in (401, 403)

    new_login = client.post(
        "/auth/login", data={"username": email, "password": new_password}
    )
    # Password reset does not verify the email address, so the account remains
    # subject to the verification policy.
    assert new_login.status_code == 403


def test_unverified_email_account_cannot_log_in(client, db_session):
    user = User(
        full_name="Legacy",
        email="Legacy@Example.com",
        password_hash=hash_password("Password123!"),
        is_verified=False,
        auth_provider="local",
        hp=100,
        level=1,
    )

    db_session.add(user)
    db_session.commit()

    login = client.post(
        "/auth/login",
        data={"username": "legacy@example.com", "password": "Password123!"},
    )

    assert login.status_code == 403


def test_google_authentication(client, monkeypatch):
    monkeypatch.setattr(
        auth_service,
        "verify_google_token",
        lambda token: {
            "google_id": "google-sub-x",
            "email": "googlex@example.com",
            "full_name": "Google X",
            "email_verified": True,
        },
    )

    response = client.post("/auth/google", json={"token": "stub"})

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["user"]["username"]


def test_existing_user_progress_remains_intact(client, db_session):
    user = User(
        full_name="Progress",
        username="progress-user",
        email="progress@example.com",
        password_hash=hash_password("Password123!"),
        is_verified=True,
        auth_provider="local",
        hp=77,
        level=4,
        xp=1234,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.hp == 77
    assert user.level == 4
    assert user.xp == 1234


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
