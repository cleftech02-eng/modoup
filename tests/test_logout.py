"""Logout revocation behavior."""

from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt
from sqlalchemy.exc import SQLAlchemyError

from config import get_settings


def _login(client, email, password="Password123!"):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


def test_logout_revokes_valid_token(client, make_user):
    user = make_user(email="logout@example.com")
    login = _login(client, "logout@example.com")
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/auth/logout", headers=headers)

    assert response.status_code == 200
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_repeated_logout_is_safe(client, make_user):
    make_user(email="repeat-logout@example.com")
    login = _login(client, "repeat-logout@example.com")
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post("/auth/logout", headers=headers)
    second = client.post("/auth/logout", headers=headers)

    assert first.status_code == 200
    assert second.status_code == 401


def test_logout_with_expired_token_is_rejected(client, make_user):
    user = make_user(email="expired-logout@example.com")
    settings = get_settings()
    token = jwt.encode(
        {
            "sub": str(user.id),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    response = client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_logout_with_missing_or_malformed_token_is_rejected(client):
    assert client.post("/auth/logout").status_code in (401, 403)

    response = client.post(
        "/auth/logout",
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert response.status_code == 401


def test_logout_database_failure_returns_503(client, make_user, monkeypatch):
    make_user(email="db-failure-logout@example.com")
    login = _login(client, "db-failure-logout@example.com")
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    monkeypatch.setattr(
        "sqlalchemy.orm.Session.commit",
        lambda self: (_ for _ in ()).throw(SQLAlchemyError("boom")),
    )

    response = client.post("/auth/logout", headers=headers)

    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]