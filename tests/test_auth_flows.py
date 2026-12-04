"""Password reset and Google sign-in flows, exercised at the API layer.

Nothing here talks to Gmail or Google: the reset message is captured and the
Google token verifier is replaced, which is exactly the boundary the routes
depend on.
"""

import re
from datetime import datetime, timedelta, timezone

import pytest

import model
from services import auth as auth_service
from services import password_reset as password_reset_service


@pytest.fixture
def reset_outbox(monkeypatch):
    sent = []

    monkeypatch.setattr(
        password_reset_service,
        "send_password_reset_email",
        lambda message: sent.append(message),
    )

    return sent


def _token_from(message) -> str:
    body = message.get_body(preferencelist=("plain",)).get_content()

    match = re.search(r"[?&]token=([A-Za-z0-9_\-]+)", body)

    assert match, "reset email did not contain a token"

    return match.group(1)


def test_password_reset_replaces_the_password_and_cannot_be_reused(
    client, make_user, reset_outbox
):
    make_user(email="reset@example.com", password="OldPassword1")

    request = client.post(
        "/auth/forgot-password",
        json={"email": "reset@example.com"},
    )

    assert request.status_code == 200
    assert len(reset_outbox) == 1

    token = _token_from(reset_outbox[0])

    reset = client.post(
        "/auth/reset-password",
        json={
            "token": token,
            "new_password": "NewPassword1",
            "confirm_password": "NewPassword1",
        },
    )

    assert reset.status_code == 200

    login = client.post(
        "/auth/login",
        data={"username": "reset@example.com", "password": "NewPassword1"},
    )

    assert login.status_code == 200

    reuse = client.post(
        "/auth/reset-password",
        json={
            "token": token,
            "new_password": "Another123",
            "confirm_password": "Another123",
        },
    )

    assert reuse.status_code == 400


def test_password_reset_rejects_an_expired_token(
    client, db_session, make_user, reset_outbox
):
    make_user(email="expired@example.com")

    client.post(
        "/auth/forgot-password",
        json={"email": "expired@example.com"},
    )

    token = _token_from(reset_outbox[0])

    record = db_session.query(model.PasswordReset).first()
    record.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db_session.commit()

    response = client.post(
        "/auth/reset-password",
        json={
            "token": token,
            "new_password": "Another123",
            "confirm_password": "Another123",
        },
    )

    assert response.status_code == 400
    assert "Invalid or expired" in response.json()["detail"]


def test_forgot_password_never_reveals_whether_an_account_exists(
    client, reset_outbox
):
    known = client.post(
        "/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )

    assert known.status_code == 200
    assert reset_outbox == []


def test_google_login_links_an_existing_account_with_the_same_email(
    client, db_session, make_user, monkeypatch
):
    user = make_user(email="google@example.com", password="Password123!")

    monkeypatch.setattr(
        auth_service,
        "verify_google_token",
        lambda token: {
            "google_id": "google-sub-1",
            "email": "google@example.com",
            "full_name": "Google User",
            "email_verified": True,
        },
    )

    response = client.post("/auth/google", json={"token": "stub-token"})

    assert response.status_code == 200
    assert response.json()["user"]["id"] == user.id
    assert response.json()["access_token"]

    db_session.refresh(user)

    assert user.google_id == "google-sub-1"
    assert user.is_verified is True


def test_google_login_rejects_an_invalid_token(client, monkeypatch):
    monkeypatch.setattr(auth_service, "verify_google_token", lambda token: None)

    response = client.post("/auth/google", json={"token": "nope"})

    assert response.status_code == 401
    assert "Invalid Google" in response.json()["detail"]


def test_google_login_refuses_a_different_google_identity(
    client, db_session, make_user, monkeypatch
):
    user = make_user(email="taken@example.com")
    user.google_id = "google-sub-owner"
    db_session.commit()

    monkeypatch.setattr(
        auth_service,
        "verify_google_token",
        lambda token: {
            "google_id": "google-sub-intruder",
            "email": "taken@example.com",
            "full_name": "Someone Else",
            "email_verified": True,
        },
    )

    response = client.post("/auth/google", json={"token": "stub-token"})

    assert response.status_code == 401
    assert "different Google account" in response.json()["detail"]
