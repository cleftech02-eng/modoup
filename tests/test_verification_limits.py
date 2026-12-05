"""Registration, verification links and the five-send resend limit.

The mail-provider call is replaced by a capture list in every test: no test
talks to a provider, and the exact message the app would have sent is inspectable.
"""

import re
import uuid
from datetime import datetime, timedelta, timezone

import pytest

import model
from services import verification_service


@pytest.fixture
def outbox(monkeypatch):
    """Capture verification messages instead of sending them."""

    sent: list = []

    def _capture(message):
        sent.append(message)

    monkeypatch.setattr(verification_service, "send_verification_email", _capture)

    return sent


@pytest.fixture
def no_cooldown(monkeypatch):
    """Remove the one-minute cooldown so a limit test does not have to wait."""

    monkeypatch.setattr(
        verification_service,
        "RESEND_COOLDOWN",
        timedelta(seconds=0),
    )


def _token_from(message) -> str:
    body = message.get_body(preferencelist=("plain",)).get_content()

    match = re.search(r"[?&]token=([A-Za-z0-9_\-]+)", body)

    assert match, "verification email did not contain a token"

    return match.group(1)


def _signup(client, email="new.player@example.com"):
    return client.post(
        "/auth/signup",
        json={
            "full_name": "New Player",
            "email": email,
            "password": "Password123!",
        },
    )


def _resend(client, email):
    return client.post(
        "/auth/resend-verification",
        json={"email": email},
    )


def test_signup_sends_one_verification_email(client, outbox):
    response = _signup(client)

    assert response.status_code == 201

    body = response.json()

    assert body["email_sent"] is True
    assert body["is_verified"] is False
    assert len(outbox) == 1
    assert "token=" in outbox[0].get_body(
        preferencelist=("plain",)
    ).get_content()


def test_signup_rejects_a_duplicate_email(client, outbox):
    assert _signup(client).status_code == 201

    duplicate = _signup(client)

    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "Email already registered"


def test_verification_link_verifies_once(client, outbox):
    _signup(client)
    token = _token_from(outbox[0])

    first = client.get(f"/auth/verify-email?token={token}")

    assert first.status_code == 200
    assert "verified" in first.json()["message"]

    reused = client.get(f"/auth/verify-email?token={token}")

    assert reused.status_code == 400
    assert "already been used" in reused.json()["detail"]


def test_verification_rejects_an_unknown_token(client):
    response = client.get("/auth/verify-email?token=not-a-real-token")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid verification link"


def test_verification_rejects_an_expired_token(client, db_session, outbox):
    _signup(client)
    token = _token_from(outbox[0])

    record = db_session.query(model.EmailVerification).first()
    record.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db_session.commit()

    response = client.get(f"/auth/verify-email?token={token}")

    assert response.status_code == 400
    assert "expired" in response.json()["detail"]


def test_five_sends_allowed_and_the_sixth_is_rejected(
    client, outbox, no_cooldown
):
    email = "limit@example.com"

    assert _signup(client, email).status_code == 201

    for index in range(4):
        response = _resend(client, email)

        assert response.status_code == 200, response.text
        # The registration email is send 1, so the first resend is send 2.
        assert response.json()["sends_used"] == index + 2
        assert response.json()["sends_remaining"] == 3 - index

    assert len(outbox) == 5

    sixth = _resend(client, email)

    assert sixth.status_code == 429
    assert sixth.json()["detail"]["sends_remaining"] == 0
    assert sixth.json()["detail"]["retry_after_seconds"] > 0
    assert len(outbox) == 5


def test_limit_window_resets_after_twenty_four_hours(
    client, db_session, outbox, no_cooldown
):
    email = "window@example.com"

    _signup(client, email)

    for _ in range(4):
        assert _resend(client, email).status_code == 200

    assert _resend(client, email).status_code == 429

    record = (
        db_session.query(model.EmailSendLimit)
        .filter(model.EmailSendLimit.purpose == "verification")
        .first()
    )
    record.window_started_at = datetime.now(timezone.utc) - timedelta(hours=25)
    db_session.commit()

    reset = _resend(client, email)

    assert reset.status_code == 200
    assert reset.json()["sends_used"] == 1 + 1
    assert reset.json()["sends_remaining"] == 3


def test_resend_is_rate_limited_by_a_cooldown(client, outbox):
    email = "cooldown@example.com"

    _signup(client, email)

    response = _resend(client, email)

    assert response.status_code == 429
    assert response.json()["detail"]["retry_after_seconds"] > 0
    assert len(outbox) == 1


def test_resend_answer_is_identical_for_unknown_addresses(
    client, db_session, outbox, no_cooldown
):
    registered = "known@example.com"

    _signup(client, registered)

    known = _resend(client, registered)
    unknown = _resend(client, "stranger@example.com")

    assert known.status_code == unknown.status_code == 200
    assert known.json()["message"] == unknown.json()["message"]
    assert known.json()["sends_remaining"] == unknown.json()["sends_remaining"]

    counted = (
        db_session.query(model.EmailSendLimit)
        .filter(model.EmailSendLimit.purpose == "verification")
        .count()
    )

    # Both addresses are counted, including the one without an account.
    assert counted == 2


def test_unverified_account_cannot_log_in_until_verified(client, outbox):
    email = "verify.me@example.com"

    _signup(client, email)

    blocked = client.post(
        "/auth/login",
        data={"username": email, "password": "Password123!"},
    )

    assert blocked.status_code == 403
    assert "verify your email" in blocked.json()["detail"].lower()

    token = _token_from(outbox[0])

    assert client.get(f"/auth/verify-email?token={token}").status_code == 200

    allowed = client.post(
        "/auth/login",
        data={"username": email, "password": "Password123!"},
    )

    assert allowed.status_code == 200
    assert allowed.json()["access_token"]


def test_resend_still_accepts_the_legacy_query_form(
    client, outbox, no_cooldown
):
    email = "legacy@example.com"

    _signup(client, email)

    response = client.post(
        f"/auth/resend-verification?email={email}"
    )

    assert response.status_code == 200
    assert response.json()["sends_remaining"] == 3
    assert len(outbox) == 2


def test_resend_rotates_the_token_so_the_old_link_dies(
    client, outbox, no_cooldown
):
    email = "rotate@example.com"

    _signup(client, email)
    first_token = _token_from(outbox[0])

    assert _resend(client, email).status_code == 200

    second_token = _token_from(outbox[1])

    assert second_token != first_token

    assert client.get(f"/auth/verify-email?token={first_token}").status_code == 400
    assert client.get(f"/auth/verify-email?token={second_token}").status_code == 200


def test_signup_reports_false_when_verification_email_fails(client, monkeypatch):
    monkeypatch.setattr(
        verification_service,
        "deliver_verification",
        lambda db, user, token: False,
    )

    response = client.post(
        "/auth/signup",
        json={
            "full_name": "Failure Tester",
            "email": f"fail-{uuid.uuid4().hex}@example.com",
            "password": "Password123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email_sent"] is False
