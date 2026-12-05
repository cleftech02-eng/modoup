"""Expired rate-limit cleanup must be safe and bounded."""

from datetime import datetime, timedelta, timezone

import pytest

import model
from services import security_service


@pytest.fixture(autouse=True)
def _reset_cleanup_timer(monkeypatch):
    monkeypatch.setattr(security_service, "_last_cleanup_at", None)
    yield
    monkeypatch.setattr(security_service, "_last_cleanup_at", None)


def test_cleanup_deletes_expired_signup_records(db_session):
    expired = model.AuthAttempt(
        action="signup",
        identifier="expired-signup",
        attempts=5,
        window_started_at=datetime.now(timezone.utc) - timedelta(hours=25),
    )
    db_session.add(expired)
    db_session.commit()

    deleted = security_service.cleanup_expired_rate_limits(db_session)

    assert deleted >= 1
    assert (
        db_session.query(model.AuthAttempt)
        .filter_by(identifier="expired-signup")
        .count()
        == 0
    )


def test_cleanup_preserves_recent_signup_records(db_session):
    recent = model.AuthAttempt(
        action="signup",
        identifier="recent-signup",
        attempts=2,
        window_started_at=datetime.now(timezone.utc) - timedelta(minutes=5),
    )
    db_session.add(recent)
    db_session.commit()

    security_service.cleanup_expired_rate_limits(db_session)

    assert (
        db_session.query(model.AuthAttempt)
        .filter_by(identifier="recent-signup")
        .count()
        == 1
    )


def test_cleanup_preserves_other_actions_when_recent(db_session):
    recent_login = model.AuthAttempt(
        action="login",
        identifier="recent-login",
        attempts=1,
        window_started_at=datetime.now(timezone.utc) - timedelta(minutes=5),
    )
    db_session.add(recent_login)
    db_session.commit()

    security_service.cleanup_expired_rate_limits(db_session)

    assert (
        db_session.query(model.AuthAttempt)
        .filter_by(identifier="recent-login")
        .count()
        == 1
    )


def test_cleanup_preserves_active_lockouts(db_session):
    locked = model.AuthAttempt(
        action="login",
        identifier="locked-login",
        attempts=5,
        window_started_at=datetime.now(timezone.utc) - timedelta(hours=25),
        blocked_until=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    db_session.add(locked)
    db_session.commit()

    security_service.cleanup_expired_rate_limits(db_session)

    assert (
        db_session.query(model.AuthAttempt)
        .filter_by(identifier="locked-login")
        .count()
        == 1
    )


def test_cleanup_is_safe_to_repeat(db_session):
    expired = model.AuthAttempt(
        action="signup",
        identifier="repeat-signup",
        attempts=1,
        window_started_at=datetime.now(timezone.utc) - timedelta(hours=25),
    )
    db_session.add(expired)
    db_session.commit()

    first = security_service.cleanup_expired_rate_limits(db_session)
    second = security_service.cleanup_expired_rate_limits(db_session)

    assert first >= 1
    assert second == 0


def test_cleanup_database_failure_does_not_raise(db_session, monkeypatch):
    def _boom(*args, **kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(db_session, "query", _boom)

    # Should swallow the error.
    security_service.maybe_cleanup_rate_limits(db_session)


def test_maybe_cleanup_does_not_run_excessively(db_session, monkeypatch):
    security_service._last_cleanup_at = datetime.now(timezone.utc)

    expired = model.AuthAttempt(
        action="signup",
        identifier="throttled-signup",
        attempts=1,
        window_started_at=datetime.now(timezone.utc) - timedelta(hours=25),
    )
    db_session.add(expired)
    db_session.commit()

    security_service.maybe_cleanup_rate_limits(db_session)

    # Cleanup was skipped because the interval has not elapsed.
    assert (
        db_session.query(model.AuthAttempt)
        .filter_by(identifier="throttled-signup")
        .count()
        == 1
    )


def test_rate_limiting_still_works_after_cleanup(db_session, monkeypatch):
    monkeypatch.setattr(security_service, "SIGNUP_RATE_LIMIT", 1)
    monkeypatch.setattr(security_service, "SIGNUP_RATE_WINDOW", timedelta(seconds=0))

    allowed, _ = security_service.reserve_signup_attempt(db_session, "192.0.2.10")
    assert allowed is True

    # Force cleanup; a zero-second window record is not expired by retention.
    security_service.cleanup_expired_rate_limits(db_session)

    allowed2, _ = security_service.reserve_signup_attempt(db_session, "192.0.2.10")
    assert allowed2 is True