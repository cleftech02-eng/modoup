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