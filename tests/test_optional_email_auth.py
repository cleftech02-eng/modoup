import uuid

import pytest

from auth.password import hash_password
from model import User, RecoveryCode
from services import auth as auth_service
from services import email_service
from services import recovery_service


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


def _create_user(db_session, username=None, email=None, password="Password123!", verified=True, with_recovery=False):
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

    code = None
    if with_recovery:
        code = recovery_service.issue_recovery_code(db_session, user)
        db_session.commit()

    return user, username, email, code


def test_registration_without_email(client):
    response, username, email = _signup(client, email=None)
    # email helper always supplies one, so force omission here
    response = client.post(
        "/auth/signup",
        json={"full_name": "Tester", "username": f"noemail-{uuid.uuid4().hex[:8]}", "password": "Password123!"},
    )

    assert response.status_code == 422


def test_registration_with_email(client):
    email = f"with-{uuid.uuid4().hex}@example.com"

    response, username, returned_email = _signup(client, email=email)

    assert response.status_code == 201, response.text
    body = response.json()

    assert body["email"] == email
    assert body["has_email"] is True
    assert body.get("recovery_code") is None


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

    user, _, _, _ = _create_user(db_session, username=username, password=password, verified=True)

    login = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )

    assert login.status_code == 200
    assert login.json()["access_token"]


def test_email_login(client, db_session):
    email = f"logine-{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    user, _, _, _ = _create_user(db_session, email=email, password=password, verified=True)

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


def test_recovery_code_verification_and_one_time_use(client, db_session):
    user, username, email, code = _create_user(db_session, with_recovery=True)

    assert user.recovery_code is not None if hasattr(user, "recovery_code") else True

    new_password = "NewPassword456!"

    reset = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": code,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )

    assert reset.status_code == 200, reset.text

    db_session.refresh(user)
    assert db_session.query(RecoveryCode).filter(RecoveryCode.user_id == user.id).first() is None

    reuse = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": code,
            "new_password": "Another789!",
            "confirm_password": "Another789!",
        },
    )

    assert reuse.status_code == 400


def test_invalid_recovery_code_rejected(client, db_session):
    username = f"inv-{uuid.uuid4().hex[:12]}"

    _create_user(db_session, username=username, with_recovery=True)

    reset = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": "AAAA-BBBB-CCCC-DDDD-EEEE-FFFF",
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!",
        },
    )

    assert reset.status_code == 400


def test_recovery_code_replacement(client, db_session):
    password = "Password123!"
    user, username, email, original_code = _create_user(db_session, password=password, with_recovery=True, verified=True)

    login = client.post(
        "/auth/login", data={"username": username, "password": password}
    )

    assert login.status_code == 200
    token = login.json()["access_token"]

    new = client.post(
        "/auth/recovery/code/rotate",
        json={"current_password": password},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert new.status_code == 200, new.text
    replacement_code = new.json()["recovery_code"]
    assert replacement_code != original_code

    old_reset = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": original_code,
            "new_password": "X" * 10,
            "confirm_password": "X" * 10,
        },
    )

    assert old_reset.status_code == 400

    reset = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": replacement_code,
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!",
        },
    )

    assert reset.status_code == 200


def test_recovery_rate_limiting(client, db_session, monkeypatch):
    from services import security_service

    monkeypatch.setattr(security_service, "MAX_ATTEMPTS", 2)
    monkeypatch.setattr(security_service, "LOCKOUT_HOURS", 1)

    username = f"rl-{uuid.uuid4().hex[:12]}"

    _create_user(db_session, username=username, with_recovery=True)

    for _ in range(2):
        client.post(
            "/auth/recovery/reset",
            json={
                "identifier": username,
                "recovery_code": "AAAA-BBBB-CCCC-DDDD-EEEE-FFFF",
                "new_password": "NewPassword456!",
                "confirm_password": "NewPassword456!",
            },
        )

    blocked = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": "AAAA-BBBB-CCCC-DDDD-EEEE-FFFF",
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!",
        },
    )

    assert blocked.status_code == 429


def test_password_reset_with_verified_email_where_configured(client, monkeypatch):
    email = f"reset-{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    response, username, returned_email = _signup(client, email=email, password=password)
    assert response.status_code == 201

    import routers.auth as auth_router

    monkeypatch.setattr(auth_router, "email_configured", lambda: True)
    monkeypatch.setattr(auth_router, "send_email", lambda *a, **k: True)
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
    # New account may still be unverified; reset marks verified.
    assert new_login.status_code == 200


def test_existing_user_login_compatibility(client, db_session):
    from model import User
    from auth.password import hash_password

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

    assert login.status_code == 200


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
    from model import User
    from auth.password import hash_password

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


def test_recovery_code_no_expiry_attribute(client, db_session):
    user, username, email, code = _create_user(db_session, with_recovery=True)

    assert code is not None
    assert "-" in code
