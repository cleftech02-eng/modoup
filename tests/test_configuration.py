"""CORS origins and email links must come from configuration, not constants."""

from config import get_settings
from services.email_service import (
    create_password_reset_link,
    create_verification_link,
)


def test_email_links_use_the_configured_frontend_url(monkeypatch):
    """Verification and reset links must open the frontend routes, not the API."""

    monkeypatch.setattr(
        get_settings(),
        "FRONTEND_URL",
        "https://app.modoup.example/",
    )

    assert create_verification_link("abc") == (
        "https://app.modoup.example/verify-email.html?token=abc"
    )
    assert create_password_reset_link("xyz") == (
        "https://app.modoup.example/reset-password.html?token=xyz"
    )


def test_cors_allows_a_configured_origin(client):
    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:5176",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5176"
    )


def test_vite_dev_origins_are_always_allowed():


    settings = get_settings()
    original = settings.CORS_ORIGINS

    try:
        settings.CORS_ORIGINS = "https://app.example.com"
        origins = settings.cors_origins
    finally:
        settings.CORS_ORIGINS = original

    assert "https://app.example.com" in origins
    assert "http://localhost:5173" in origins
    assert "http://127.0.0.1:5173" in origins
    assert len(origins) == len(set(origins))


def test_frontend_dev_origins_are_always_allowed():
    """The static frontend's dev port must work even with CORS configured."""

    settings = get_settings()
    original = settings.CORS_ORIGINS

    try:
        settings.CORS_ORIGINS = "https://app.example.com"
        origins = settings.cors_origins
    finally:
        settings.CORS_ORIGINS = original

    assert "http://localhost:5176" in origins
    assert "http://127.0.0.1:5176" in origins
    assert len(origins) == len(set(origins))


def test_cors_preflight_allows_frontend_dev_origin(client):
    response = client.options(
        "/auth/login",
        headers={
            "Origin": "http://localhost:5176",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5176"


def test_cors_preflight_allows_vite_origins(client):
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
        response = client.options(
            "/auth/signup",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type,authorization",
            },
        )

        assert response.status_code == 200, origin
        assert response.headers["access-control-allow-origin"] == origin
        assert response.headers["access-control-allow-credentials"] == "true"

        methods = response.headers["access-control-allow-methods"]
        assert "POST" in methods and "GET" in methods and "OPTIONS" in methods

        allowed_headers = response.headers[
            "access-control-allow-headers"
        ].lower()
        assert "authorization" in allowed_headers
        assert "content-type" in allowed_headers


def test_cors_origin_header_is_sent_on_an_actual_post(client):
    response = client.post(
        "/auth/signup",
        json={},
        headers={"Origin": "http://localhost:5173"},
    )


    assert response.status_code == 422
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5173"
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
