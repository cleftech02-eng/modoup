import logging

from config import check_proxy_configuration


class FakeSettings:
    def __init__(self, environment, forwarded_allow_ips):
        self.ENVIRONMENT = environment
        self.FORWARDED_ALLOW_IPS = forwarded_allow_ips


def test_production_missing_configuration(caplog):
    with caplog.at_level(logging.WARNING):
        check_proxy_configuration(FakeSettings("production", ""))
    assert "PROXY_CONFIG_MISSING" in caplog.text


def test_production_loopback_only(caplog):
    with caplog.at_level(logging.WARNING):
        check_proxy_configuration(FakeSettings("production", "127.0.0.1,::1"))
    assert "PROXY_CONFIG_LOOPBACK_ONLY" in caplog.text


def test_production_wildcard(caplog):
    with caplog.at_level(logging.CRITICAL):
        check_proxy_configuration(FakeSettings("production", "*"))
    assert "PROXY_CONFIG_WILDCARD_UNSAFE" in caplog.text


def test_production_configured_range_requires_review(caplog):
    with caplog.at_level(logging.WARNING):
        check_proxy_configuration(FakeSettings("production", "10.0.0.0/8"))
    assert "PROXY_CONFIG_REVIEW_REQUIRED" in caplog.text


def test_local_development_is_quiet(caplog):
    with caplog.at_level(logging.WARNING):
        check_proxy_configuration(FakeSettings("development", ""))
    assert "PROXY_CONFIG_MISSING" not in caplog.text
    assert "PROXY_CONFIG_REVIEW_REQUIRED" not in caplog.text


def test_warning_does_not_include_secret_values(caplog):
    secret = "super-secret-value"
    with caplog.at_level(logging.WARNING):
        check_proxy_configuration(FakeSettings("production", secret))
    assert secret not in caplog.text