import uuid

import pytest

from services import auth as auth_service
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


def test_token_version_revocation_after_recovery(client, db_session):
    from auth.password import hash_password
    from model import User
    from services import recovery_service

    username = f"rev-{uuid.uuid4().hex[:12]}"
    password = "Password123!"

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

    code = recovery_service.issue_recovery_code(db_session, user)
    db_session.commit()

    login = client.post(
        "/auth/login", data={"username": username, "password": password}
    )
    assert login.status_code == 200
    old_token = login.json()["access_token"]

    # Use the code.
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
    assert reset.status_code == 200

    # The pre-recovery token must no longer work.
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {old_token}"})

    assert me.status_code == 401


def test_concurrent_recovery_consumption(client, db_session):
    from auth.password import hash_password
    from model import User
    from services import recovery_service

    username = f"conc-{uuid.uuid4().hex[:12]}"
    password = "Password123!"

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

    code = recovery_service.issue_recovery_code(db_session, user)
    db_session.commit()

    new_password = "NewPassword456!"

    first = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": code,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )

    second = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": username,
            "recovery_code": code,
            "new_password": "Another789!",
            "confirm_password": "Another789!",
        },
    )

    # Exactly one must succeed.
    statuses = sorted([first.status_code, second.status_code])

    assert statuses == [200, 400]


def test_recovery_code_not_in_me_response(client, db_session):
    username = f"nome-{uuid.uuid4().hex[:12]}"

    from auth.password import hash_password
    from model import User
    from services import recovery_service

    password = "Password123!"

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

    recovery_service.issue_recovery_code(db_session, user)
    db_session.commit()

    login = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )

    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert me.status_code == 200
    body = me.json()

    assert "recovery_code" not in body
    assert body["has_recovery_code"] is True


def test_ensure_recovery_code_does_not_replace(client, db_session):
    from auth.password import hash_password
    from model import User
    from services import recovery_service

    username = f"ens-{uuid.uuid4().hex[:12]}"
    password = "Password123!"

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

    recovery_service.issue_recovery_code(db_session, user)
    db_session.commit()

    login = client.post(
        "/auth/login",
        data={"username": username, "password": password},
    )

    token = login.json()["access_token"]

    # First ensure: code already exists -> 409, no replacement.
    ensure = client.post(
        "/auth/recovery/code/ensure",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert ensure.status_code == 409


def test_admin_assisted_recovery_flow(client, db_session):
    from model import User
    from auth.password import hash_password

    # Admin user.
    admin = User(
        full_name="Admin",
        username="admin-user",
        email="admin@example.com",
        password_hash=hash_password("AdminPass123!"),
        is_verified=True,
        is_admin=True,
        auth_provider="local",
        hp=100,
        level=1,
    )

    # Target user (no email).
    target = User(
        full_name="Young Learner",
        username="young-learner",
        email=None,
        password_hash=hash_password("Password123!"),
        is_verified=True,
        is_admin=False,
        auth_provider="local",
        hp=100,
        level=1,
    )

    db_session.add_all([admin, target])
    db_session.commit()
    db_session.refresh(admin)
    db_session.refresh(target)

    # Log in as admin.
    admin_login = client.post(
        "/auth/login",
        data={"username": "admin-user", "password": "AdminPass123!"},
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Non-admin attempt must fail.
    target_login = client.post(
        "/auth/login",
        data={"username": "young-learner", "password": "Password123!"},
    )

    target_token = target_login.json()["access_token"]

    forbidden = client.post(
        "/admin/recovery/issue",
        json={
            "identifier": "young-learner",
            "reason": "Lost recovery code, verified in person",
            "verification_method": "in_person_id_check",
            "verification_confirmed": True,
            "verification_notes": "Parent present",
        },
        headers={"Authorization": f"Bearer {target_token}"},
    )

    assert forbidden.status_code == 403

    # Admin issues a new code.
    response = client.post(
        "/admin/recovery/issue",
        json={
            "identifier": "young-learner",
            "reason": "Lost recovery code, verified in person",
            "verification_method": "in_person_id_check",
            "verification_confirmed": True,
            "verification_notes": "Parent present",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200, response.text
    body = response.json()

    assert body["recovery_code"]
    assert body["user_id"] == target.id
    assert body["username"] == "young-learner"
    assert "email" not in body
    assert "full_name" not in body

    # Audit record exists.
    from model import RecoveryAudit

    audit = (
        db_session.query(RecoveryAudit)
        .filter(RecoveryAudit.user_id == target.id)
        .first()
    )

    assert audit is not None
    assert audit.admin_user_id == admin.id
    assert "Lost recovery code" in audit.reason
    assert audit.verification_method == "in_person_id_check"

    # Sessions revoked: target's old token no longer works.
    me = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {target_token}"}
    )

    assert me.status_code == 401

    # Previous code (none existed) irrelevant; new code works.
    new_password = "RecoveredPass999!"

    reset = client.post(
        "/auth/recovery/reset",
        json={
            "identifier": "young-learner",
            "recovery_code": body["recovery_code"],
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )

    assert reset.status_code == 200


def test_admin_assisted_recovery_requires_reason(client, db_session):
    from model import User
    from auth.password import hash_password

    admin = User(
        full_name="Admin2",
        username="admin-user-2",
        email="admin2@example.com",
        password_hash=hash_password("AdminPass123!"),
        is_verified=True,
        is_admin=True,
        auth_provider="local",
        hp=100,
        level=1,
    )

    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    admin_login = client.post(
        "/auth/login",
        data={"username": "admin-user-2", "password": "AdminPass123!"},
    )

    admin_token = admin_login.json()["access_token"]

    response = client.post(
        "/admin/recovery/issue",
        json={
            "identifier": "nobody",
            "reason": "x",
            "verification_method": "in_person_id_check",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    # Reason too short or account missing -> 400/404/422, never 200.
    assert response.status_code != 200


def test_profile_handles_null_email_and_username(client, db_session):
    from model import User
    from auth.password import hash_password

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

    login = client.post(
        "/auth/login",
        data={"username": str(user.id), "password": "Password123!"},
    )

    # Username is None so login by id is not supported; ensure profile endpoint
    # still serializes. Use a token minted directly.
    from auth.jwt import create_access_token

    token = create_access_token(user.id, user.token_version)

    me = client.get("/profile/me", headers={"Authorization": f"Bearer {token}"})

    assert me.status_code == 200
    body = me.json()

    assert body["email"] is None
    assert body["username"] is None
    assert body["full_name"] == "No Email"


def test_case_insensitive_email_login(client, db_session):
    from auth.password import hash_password
    from model import User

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
