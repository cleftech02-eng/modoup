"""Client IP resolution must rely on Uvicorn, not forged headers."""

import ipaddress

from services.security_service import get_client_ip


class _Client:
    def __init__(self, host):
        self.host = host


class _Request:
    def __init__(self, host=None):
        self.client = _Client(host) if host is not None else None


def test_get_client_ip_accepts_ipv4_and_ipv6():
    assert get_client_ip(_Request("203.0.113.7")) == "203.0.113.7"
    assert get_client_ip(_Request("2001:db8::42")) == "2001:db8::42"


def test_get_client_ip_rejects_missing_and_invalid():
    assert get_client_ip(_Request(None)) is None
    assert get_client_ip(_Request("")) is None
    assert get_client_ip(_Request("not-an-ip")) is None
    assert get_client_ip(None) is None


def test_get_client_ip_does_not_parse_forwarded_headers():
    request = _Request("10.0.0.1")

    # Even if a forged forwarded header is present, the helper only trusts
    # Uvicorn's resolved client address.
    request.headers = {"x-forwarded-for": "203.0.113.99"}

    assert get_client_ip(request) == "10.0.0.1"


def test_local_development_address_is_accepted():
    assert get_client_ip(_Request("127.0.0.1")) == "127.0.0.1"
    assert get_client_ip(_Request("::1")) == "::1"

from types import SimpleNamespace


class _HeaderRequest:
    def __init__(self, host=None, headers=None):
        self.client = _Client(host) if host is not None else None
        self.headers = headers or {}


def test_production_requires_matching_origin_secret(monkeypatch):
    from services.security_service import get_client_ip

    monkeypatch.setattr(
        "services.security_service.get_settings",
        lambda: SimpleNamespace(
            ENVIRONMENT="production",
            CLOUDFLARE_ORIGIN_SECRET="top-secret",
        ),
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {"cf-connecting-ip": "203.0.113.7"},
            )
        )
        is None
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {
                    "x-modo-up-origin-secret": "wrong",
                    "cf-connecting-ip": "203.0.113.7",
                },
            )
        )
        is None
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {
                    "x-modo-up-origin-secret": "top-secret",
                    "cf-connecting-ip": "203.0.113.7",
                },
            )
        )
        == "203.0.113.7"
    )


def test_production_rejects_missing_or_invalid_cloudflare_ip(monkeypatch):
    from services.security_service import get_client_ip

    monkeypatch.setattr(
        "services.security_service.get_settings",
        lambda: SimpleNamespace(
            ENVIRONMENT="production",
            CLOUDFLARE_ORIGIN_SECRET="top-secret",
        ),
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {"x-modo-up-origin-secret": "top-secret"},
            )
        )
        is None
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {
                    "x-modo-up-origin-secret": "top-secret",
                    "cf-connecting-ip": "not-an-ip",
                },
            )
        )
        is None
    )


def test_production_ignores_spoofed_forwarded_headers(monkeypatch):
    from services.security_service import get_client_ip

    monkeypatch.setattr(
        "services.security_service.get_settings",
        lambda: SimpleNamespace(
            ENVIRONMENT="production",
            CLOUDFLARE_ORIGIN_SECRET="top-secret",
        ),
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {
                    "x-modo-up-origin-secret": "top-secret",
                    "cf-connecting-ip": "203.0.113.7",
                    "x-forwarded-for": "198.51.100.9",
                },
            )
        )
        == "203.0.113.7"
    )


def test_production_uses_true_client_ip_fallback(monkeypatch):
    from services.security_service import get_client_ip

    monkeypatch.setattr(
        "services.security_service.get_settings",
        lambda: SimpleNamespace(
            ENVIRONMENT="production",
            CLOUDFLARE_ORIGIN_SECRET="top-secret",
        ),
    )

    assert (
        get_client_ip(
            _HeaderRequest(
                "10.0.0.1",
                {
                    "x-modo-up-origin-secret": "top-secret",
                    "true-client-ip": "2001:db8::42",
                },
            )
        )
        == "2001:db8::42"
    )
