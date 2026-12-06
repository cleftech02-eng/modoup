import pytest
import uuid

from auth.password import hash_password
from model import User
from services.password_reset import issue_password_reset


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


def _verified_user(db_session, username=None, password="Password123!"):
    username = username or f"user-{uuid.uuid4().hex[:12]}"

    user = User(
        full_name="Tester",
        username=username,
        email=f"{username}@example.com",
        password_hash=hash_password(password),
        is_verified=True,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user, username, password


def test_duplicate_username_case_insensitive(client):
    base = f"dupcase-{uuid.uuid4().hex[:12]}"

    first, _, _ = _signup(client, username=base)
    assert first.status_code == 201

    second, _, _ = _signup(client, username=base.upper())

    assert second.status_code == 400


def test_duplicate_email_case_insensitive(client):
    email = f"dupcase-{uuid.uuid4().hex}@example.com"

    first, _, _ = _signup(client, email=email)
    assert first.status_code == 201

    second, _, _ = _signup(client, email=email.upper())

    assert second.status_code == 400


def test_token_version_revocation_after_password_reset(client, db_session):
    user, username, password = _verified_user(db_session)

    login = client.post(
        "/auth/login", data={"username": username, "password": password}
    )
    assert login.status_code == 200
    old_token = login.json()["access_token"]

    token = issue_password_reset(db_session, user)

    new_password = "NewPassword456!"

    reset = client.post(
        "/auth/recovery/email/confirm",
        json={
            "token": token,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )
    assert reset.status_code == 200

    # Sessions minted before the reset must stop working.
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {old_token}"})
    assert me.status_code == 401

    new_login = client.post(
        "/auth/login", data={"username": username, "password": new_password}
    )
    assert new_login.status_code == 200


def test_concurrent_reset_token_consumption(client, db_session):
    user, username, password = _verified_user(db_session)

    token = issue_password_reset(db_session, user)

    first = client.post(
        "/auth/recovery/email/confirm",
        json={
            "token": token,
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!",
        },
    )
    second = client.post(
        "/auth/recovery/email/confirm",
        json={
            "token": token,
            "new_password": "Another789!",
            "confirm_password": "Another789!",
        },
    )

    # Exactly one consumption wins.
    assert sorted([first.status_code, second.status_code]) == [200, 400]


def test_me_response_has_no_recovery_fields(client, db_session):
    user, username, password = _verified_user(db_session)

    login = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert me.status_code == 200
    body = me.json()

    assert "recovery_code" not in body
    assert "has_recovery_code" not in body


def test_recovery_code_endpoints_are_retired(client):
    for path in ("/auth/recovery/reset", "/auth/recovery/code/rotate"):
        response = client.post(path, json={})
        assert response.status_code in (404, 405), (path, response.status_code)


def test_admin_assisted_recovery_endpoint_is_retired(client):
    response = client.post("/admin/recovery/issue", json={})

    assert response.status_code in (401, 404, 405)


def test_password_reset_request_is_account_neutral(client, monkeypatch):
    import routers.auth as auth_router
    import services.email_service as email_service

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service, "send_email", lambda *a, **k: True)

    response = client.post(
        "/auth/recovery/email/request",
        json={"identifier": f"missing-{uuid.uuid4().hex}@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "If an account exists, a reset link has been sent."}


def test_profile_handles_null_email_and_username(client, db_session):
    user = User(
        full_name="No Email",
        username=None,
        email=None,
        password_hash=hash_password("Password123!"),
        is_verified=True,
        auth_provider="local",
        hp=100,
        level=1,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    from auth.jwt import create_access_token

    token = create_access_token(user.id, user.token_version)

    me = client.get("/profile/me", headers={"Authorization": f"Bearer {token}"})

    assert me.status_code == 200
    body = me.json()

    assert body["email"] is None
    assert body["username"] is None
    assert body["full_name"] == "No Email"


def test_case_insensitive_email_login(client, db_session):
    email = f"MixedCase-{uuid.uuid4().hex}@Example.COM"
    password = "Password123!"

    user = User(
        full_name="Tester",
        username=f"mixed-{uuid.uuid4().hex[:8]}",
        email=email,
        password_hash=hash_password(password),
        is_verified=True,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()

    login = client.post(
        "/auth/login",
        data={"username": email.lower(), "password": password},
    )

    assert login.status_code == 200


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
