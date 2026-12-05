"""Registration endpoint must be throttled per client IP."""

import uuid

import pytest

from datetime import timedelta

from services import security_service


def test_signup_rejected_when_client_ip_unavailable(client, monkeypatch):
    monkeypatch.setattr("routers.auth.get_client_ip", lambda request: None)

    response = _signup(client, f"missing-ip-{uuid.uuid4().hex}@example.com")

    assert response.status_code == 503
    assert response.json()["detail"] == "Service temporarily unavailable. Please try again later."
    assert response.headers.get("retry-after") == "60"


def _signup(client, email):
    username = f"user-{uuid.uuid4().hex[:12]}"

    return client.post(
        "/auth/signup",
        json={
            "full_name": "Tester",
            "username": username,
            "email": email,
            "password": "Password123!",
        },
    )


def test_signup_requests_within_limit_are_allowed(client, monkeypatch):
    monkeypatch.setattr(security_service, "SIGNUP_RATE_LIMIT", 3)

    for index in range(3):
        email = f"allowed-{index}-{uuid.uuid4().hex}@example.com"

        response = _signup(client, email)

        assert response.status_code == 201, response.text


def test_signup_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(security_service, "SIGNUP_RATE_LIMIT", 3)

    for index in range(3):
        email = f"throttle-{index}-{uuid.uuid4().hex}@example.com"
        assert _signup(client, email).status_code == 201

    blocked = _signup(client, f"blocked-{uuid.uuid4().hex}@example.com")

    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers
    assert blocked.json()["detail"] == (
        "Too many registration attempts. Please try again later."
    )


def test_signup_rate_limit_is_shared_by_ip(client, monkeypatch):
    monkeypatch.setattr(security_service, "SIGNUP_RATE_LIMIT", 1)

    first = _signup(client, f"shared-a-{uuid.uuid4().hex}@example.com")
    second = _signup(client, f"shared-b-{uuid.uuid4().hex}@example.com")

    assert first.status_code == 201
    assert second.status_code == 429


def test_signup_rate_limit_window_expires(client, monkeypatch):
    monkeypatch.setattr(security_service, "SIGNUP_RATE_LIMIT", 1)
    monkeypatch.setattr(
        security_service, "SIGNUP_RATE_WINDOW", timedelta(seconds=0)
    )

    first = _signup(client, f"expire-a-{uuid.uuid4().hex}@example.com")
    second = _signup(client, f"expire-b-{uuid.uuid4().hex}@example.com")

    assert first.status_code == 201
    assert second.status_code == 201


def test_reserve_signup_attempt_handles_missing_client_ip(db_session):
    allowed, retry_after = security_service.reserve_signup_attempt(
        db_session, ""
    )

    assert allowed is True
    assert retry_after == 0