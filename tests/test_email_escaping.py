"""HTML escaping in email templates."""

import html as _html

import pytest

from services.email_service import build_verification_email, build_password_reset_email


def _html_body(message):
    return message.get_body(preferencelist=("html",)).get_content()


def test_verification_email_escapes_malicious_full_name():
    malicious = '<script>alert("x")</script>'
    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
        full_name=malicious,
    )

    body = _html_body(message)

    assert malicious not in body
    assert _html.escape(malicious) in body


def test_verification_email_renders_normal_name():
    message = build_verification_email(
        email="user@example.com",
        verification_link="https://modoup.vercel.app/verify-email.html?token=abc",
        full_name="Ada Lovelace",
    )

    body = _html_body(message)

    assert "Ada Lovelace" in body


def test_password_reset_email_escapes_link():
    link = 'https://modoup.vercel.app/reset-password.html?token=abc&x=<y>'
    message = build_password_reset_email(
        email="user@example.com",
        reset_link=link,
    )

    body = _html_body(message)

    assert "<y>" not in body
    assert _html.escape(link) in body


def test_verification_email_escapes_attribute_breakout():
    link = 'https://example.com/verify?token=abc" onmouseover="alert(1)'
    message = build_verification_email(
        email="user@example.com",
        verification_link=link,
        full_name='"><img src=x onerror=alert(1)>',
    )

    body = _html_body(message)

    assert _html.escape(link) in body
    assert _html.escape('"><img src=x onerror=alert(1)>') in body
    assert '&quot;' in body