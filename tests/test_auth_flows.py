"""Google sign-in flows, exercised at the API layer."""

import pytest

import model
from services import auth as auth_service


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
