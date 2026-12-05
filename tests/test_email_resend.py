import pytest

import services.email_service as email_service
from services.email_service import (
    EmailConfigurationError,
    EmailDeliveryError,
    build_password_reset_email,
    build_verification_email,
    send_password_reset_email,
    send_verification_email,
)


@pytest.fixture
def configured_settings(monkeypatch):
    settings = email_service.get_settings()
    monkeypatch.setattr(settings, "RESEND_API_KEY", "re_test_key")
    monkeypatch.setattr(settings, "MAIL_FROM", "Modo Up <onboarding@resend.dev>")
    return settings


def test_send_verification_email_calls_resend(configured_settings, monkeypatch):
    captured = {}

    def fake_send(params):
        captured.update(params)
        return {"id": "msg_123"}

    monkeypatch.setattr("services.email_service.resend.Emails.send", fake_send)

    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
        full_name="Ada",
    )

    send_verification_email(message)

    assert captured["from"] == "Modo Up <onboarding@resend.dev>"
    assert captured["to"] == ["user@example.com"]
    assert captured["subject"] == "Verify your MODO UP account"
    assert "abc" in captured["text"]
    assert "html" in captured


def test_send_password_reset_email_calls_resend(configured_settings, monkeypatch):
    captured = {}

    def fake_send(params):
        captured.update(params)
        return {"id": "msg_456"}

    monkeypatch.setattr("services.email_service.resend.Emails.send", fake_send)

    message = build_password_reset_email(
        email="user@example.com",
        reset_link="https://modoup.vercel.app/reset-password.html?token=xyz",
    )

    send_password_reset_email(message)

    assert captured["to"] == ["user@example.com"]
    assert captured["subject"] == "Reset your MODO UP password"
    assert "xyz" in captured["text"]


def test_send_email_raises_delivery_error_on_provider_failure(
    configured_settings, monkeypatch
):
    def fake_send(params):
        raise RuntimeError("provider down")

    monkeypatch.setattr("services.email_service.resend.Emails.send", fake_send)

    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
    )

    with pytest.raises(EmailDeliveryError):
        send_verification_email(message)


def test_send_email_raises_configuration_error_when_api_key_missing(
    monkeypatch,
):
    settings = email_service.get_settings()
    monkeypatch.setattr(settings, "RESEND_API_KEY", "")
    monkeypatch.setattr(settings, "MAIL_FROM", "Modo Up <onboarding@resend.dev>")

    called = {"value": False}

    def fake_send(params):
        called["value"] = True
        return {"id": "msg"}

    monkeypatch.setattr("services.email_service.resend.Emails.send", fake_send)

    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
    )

    with pytest.raises(EmailConfigurationError):
        send_verification_email(message)

    assert called["value"] is False


def test_send_email_raises_configuration_error_when_sender_missing(
    monkeypatch,
):
    settings = email_service.get_settings()
    monkeypatch.setattr(settings, "RESEND_API_KEY", "re_test_key")
    monkeypatch.setattr(settings, "MAIL_FROM", "")

    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
    )

    with pytest.raises(EmailConfigurationError):
        send_verification_email(message)
