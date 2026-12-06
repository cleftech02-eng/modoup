"""Verification-resend parity and cooldown tests.

Every outcome of POST /auth/verification/resend must look identical from
outside: unknown address, registered-but-unverified, already verified,
throttled and delivery failure.
"""

import re
import uuid
from contextlib import contextmanager

import pytest

from services import email_dispatch
from services.email_service import EmailDeliveryResult
from services.email_verification import consume_email_verification

TOKEN_RE = re.compile(r"token=([A-Za-z0-9_\-]+)")
MESSAGE = "If an account exists, a verification link has been sent."


@pytest.fixture(autouse=True)
def _clear_dedupe():
    email_dispatch._recent_jobs.clear()
    yield
    email_dispatch._recent_jobs.clear()


@pytest.fixture(autouse=True)
def _job_session(monkeypatch, db_session):
    """Queued jobs share the test's transactional session."""

    @contextmanager
    def _session():
        yield db_session

    monkeypatch.setattr(email_dispatch, "job_session", _session)


@pytest.fixture
def sender(monkeypatch):
    """Record outbound mail instead of calling Brevo."""

    state = {"ok": True, "calls": []}

    def fake_send(**kwargs):
        state["calls"].append(kwargs)
        return EmailDeliveryResult(
            ok=state["ok"],
            provider="brevo",
            error=None if state["ok"] else "http_500",
        )

    monkeypatch.setattr("services.email_service.send_email", fake_send)
    return state


def _unverified(make_user, prefix="resend"):
    email = f"{prefix}-{uuid.uuid4().hex[:8]}@example.com"
    user = make_user(email=email, is_verified=False)
    return user, email


def test_unknown_address_gets_neutral_body(client, sender):
    response = client.post(
        "/auth/verification/resend",
        json={"email": f"ghost-{uuid.uuid4().hex[:8]}@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": MESSAGE}
    assert sender["calls"] == []


def test_unverified_account_success_matches_unknown(client, sender, make_user):
    _user, email = _unverified(make_user)
    sender["ok"] = True

    known = client.post("/auth/verification/resend", json={"email": email})
    unknown = client.post(
        "/auth/verification/resend",
        json={"email": f"ghost-{uuid.uuid4().hex[:8]}@example.com"},
    )

    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json() == {"message": MESSAGE}
    assert len(sender["calls"]) == 1
    assert sender["calls"][0]["event_type"] == "email_verification"


def test_delivery_failure_matches_unknown(client, sender, make_user):
    _user, email = _unverified(make_user)
    sender["ok"] = False

    failed = client.post("/auth/verification/resend", json={"email": email})
    unknown = client.post(
        "/auth/verification/resend",
        json={"email": f"ghost-{uuid.uuid4().hex[:8]}@example.com"},
    )

    assert failed.status_code == unknown.status_code == 200
    assert failed.json() == unknown.json() == {"message": MESSAGE}
    assert "delivery_failed" not in failed.json()


def test_already_verified_matches_unknown(client, sender, make_user):
    email = f"done-{uuid.uuid4().hex[:8]}@example.com"
    make_user(email=email, is_verified=True)

    verified = client.post("/auth/verification/resend", json={"email": email})
    unknown = client.post(
        "/auth/verification/resend",
        json={"email": f"ghost-{uuid.uuid4().hex[:8]}@example.com"},
    )

    assert verified.status_code == unknown.status_code == 200
    assert verified.json() == unknown.json() == {"message": MESSAGE}
    assert sender["calls"] == []


def test_all_outcomes_share_one_response_shape(client, sender, make_user):
    bodies = []

    bodies.append(
        client.post(
            "/auth/verification/resend",
            json={"email": f"ghost-{uuid.uuid4().hex[:8]}@example.com"},
        ).json()
    )

    _user, ok_email = _unverified(make_user, prefix="shape-ok")
    sender["ok"] = True
    bodies.append(
        client.post("/auth/verification/resend", json={"email": ok_email}).json()
    )

    _user2, bad_email = _unverified(make_user, prefix="shape-bad")
    sender["ok"] = False
    bodies.append(
        client.post("/auth/verification/resend", json={"email": bad_email}).json()
    )

    verified_email = f"shape-verified-{uuid.uuid4().hex[:8]}@example.com"
    make_user(email=verified_email, is_verified=True)
    bodies.append(
        client.post(
            "/auth/verification/resend", json={"email": verified_email}
        ).json()
    )

    assert all(body == {"message": MESSAGE} for body in bodies)


def test_fourth_request_is_throttled_without_revealing_it(client, sender, make_user):
    _user, email = _unverified(make_user, prefix="cooldown")
    sender["ok"] = True

    responses = [
        client.post("/auth/verification/resend", json={"email": email})
        for _ in range(5)
    ]

    assert all(response.status_code == 200 for response in responses)
    assert all(response.json() == {"message": MESSAGE} for response in responses)
    assert len(sender["calls"]) == 3


def test_failed_delivery_keeps_an_existing_usable_link(
    client, sender, make_user, db_session
):
    user, email = _unverified(make_user, prefix="keep")

    sender["ok"] = True
    client.post("/auth/verification/resend", json={"email": email})
    first_link = TOKEN_RE.search(sender["calls"][0]["text"]).group(1)

    sender["ok"] = False
    client.post("/auth/verification/resend", json={"email": email})

    assert consume_email_verification(db_session, first_link).id == user.id


def test_failed_delivery_does_not_consume_the_allowance(client, sender, make_user):
    _user, email = _unverified(make_user, prefix="release")
    sender["ok"] = False

    for _ in range(3):
        client.post("/auth/verification/resend", json={"email": email})

    sender["ok"] = True

    assert len(sender["calls"]) == 3
    response = client.post("/auth/verification/resend", json={"email": email})
    assert response.json() == {"message": MESSAGE}
    # A fourth attempt only exists because the three failures were released.
    assert len(sender["calls"]) == 4


def test_aliases_share_the_neutral_behaviour(client, sender, make_user):
    _user, email = _unverified(make_user, prefix="alias")
    sender["ok"] = True

    for path in ("/auth/resend-verification", "/auth/verify-email/resend"):
        response = client.post(path, json={"email": email})
        assert response.status_code == 200
        assert response.json() == {"message": MESSAGE}
