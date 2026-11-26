"""CORS origins and email links must come from configuration, not constants."""

from config import get_settings
from services.email_service import (
    create_password_reset_link,
    create_verification_link,
)


def test_email_links_use_the_configured_base_url(monkeypatch):
    # Trailing slash must not produce a double slash in the link.
    monkeypatch.setattr(
        get_settings(),
        "BASE_URL",
        "https://api.modoup.example/",
    )

    assert create_verification_link("abc") == (
        "https://api.modoup.example/auth/verify-email?token=abc"
    )
    assert create_password_reset_link("xyz") == (
        "https://api.modoup.example/auth/reset-password?token=xyz"
    )


def test_cors_allows_a_configured_origin(client):
    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:3000"
    )


def test_cors_rejects_an_unconfigured_origin(client):
    response = client.options(
        "/",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert "access-control-allow-origin" not in response.headers
