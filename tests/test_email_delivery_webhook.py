import hashlib
import uuid

from auth.password import hash_password
from model import User, EmailDeliveryEvent


def _secret(monkeypatch):
    import routers.email_delivery as mod

    monkeypatch.setattr(mod, "_webhook_secret", lambda: "test-secret")
    return "test-secret"


def test_webhook_requires_secret(client):
    r = client.post("/webhooks/brevo", json={"event": "delivered", "message-id": "m1"})
    assert r.status_code == 401


def test_webhook_rejects_wrong_secret(client, monkeypatch):
    _secret(monkeypatch)
    r = client.post(
        "/webhooks/brevo",
        json={"event": "delivered", "message-id": "m1"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert r.status_code == 401


def test_webhook_bearer_auth(client, monkeypatch, db_session):
    secret = _secret(monkeypatch)
    r = client.post(
        "/webhooks/brevo",
        json={"event": "delivered", "email": "a@example.com", "message-id": "m2", "ts_event": 100},
        headers={"Authorization": f"Bearer {secret}"},
    )
    assert r.status_code == 202
    row = db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="m2").first()
    assert row is not None
    assert row.status == "delivered"


def test_webhook_custom_header_auth(client, monkeypatch, db_session):
    secret = _secret(monkeypatch)
    r = client.post(
        "/webhooks/brevo",
        json={"event": "request", "message-id": "m3", "ts_event": 100},
        headers={"X-Brevo-Webhook-Secret": secret},
    )
    assert r.status_code == 202


def test_webhook_uses_message_id_not_webhook_id(client, monkeypatch, db_session):
    _secret(monkeypatch)
    r = client.post(
        "/webhooks/brevo",
        json={"event": "delivered", "id": "webhook-id", "message-id": "real-message", "ts_event": 100},
        headers={"Authorization": "Bearer test-secret"},
    )
    assert r.status_code == 202
    assert db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="real-message").first() is not None
    assert db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="webhook-id").first() is None


def test_webhook_idempotent(client, monkeypatch, db_session):
    _secret(monkeypatch)
    payload = {"event": "delivered", "message-id": "m4", "ts_event": 100}
    h = {"Authorization": "Bearer test-secret"}
    assert client.post("/webhooks/brevo", json=payload, headers=h).status_code == 202
    assert client.post("/webhooks/brevo", json=payload, headers=h).status_code == 202
    assert db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="m4").count() == 1


def test_webhook_out_of_order(client, monkeypatch, db_session):
    _secret(monkeypatch)
    h = {"Authorization": "Bearer test-secret"}
    client.post("/webhooks/brevo", json={"event": "delivered", "message-id": "m5", "ts_event": 200}, headers=h)
    client.post("/webhooks/brevo", json={"event": "request", "message-id": "m5", "ts_event": 100}, headers=h)
    row = db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="m5").first()
    assert row.status == "delivered"


def test_webhook_millisecond_timestamp(client, monkeypatch, db_session):
    _secret(monkeypatch)
    h = {"Authorization": "Bearer test-secret"}
    r = client.post("/webhooks/brevo", json={"event": "request", "message-id": "m6", "ts_epoch": 1700000000123}, headers=h)
    assert r.status_code == 202
    row = db_session.query(EmailDeliveryEvent).filter_by(brevo_message_id="m6").first()
    assert row.event_ts == 1700000000


def test_webhook_missing_timestamp_does_not_crash(client, monkeypatch, db_session):
    _secret(monkeypatch)
    h = {"Authorization": "Bearer test-secret"}
    r = client.post("/webhooks/brevo", json={"event": "deferred", "message-id": "m7"}, headers=h)
    assert r.status_code == 202


def test_webhook_invalid_timestamp_ignored(client, monkeypatch, db_session):
    _secret(monkeypatch)
    h = {"Authorization": "Bearer test-secret"}
    r = client.post("/webhooks/brevo", json={"event": "blocked", "message-id": "m8", "ts_event": "not-a-number"}, headers=h)
    assert r.status_code == 202


def _admin_token(client, db_session):
    user = User(
        full_name="Admin",
        username=f"admin-{uuid.uuid4().hex[:8]}",
        email=f"admin-{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("AdminPass123!"),
        is_verified=True,
        is_admin=True,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    login = client.post("/auth/login", data={"username": user.username, "password": "AdminPass123!"})
    assert login.status_code == 200
    return login.json()["access_token"]


def test_admin_delivery_requires_auth(client):
    r = client.get("/admin/email-deliveries")
    assert r.status_code == 401


def test_admin_delivery_requires_admin(client, db_session):
    user = User(
        full_name="User",
        username=f"user-{uuid.uuid4().hex[:8]}",
        email=f"user-{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("Password123!"),
        is_verified=True,
        is_admin=False,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    login = client.post("/auth/login", data={"username": user.username, "password": "Password123!"})
    token = login.json()["access_token"]

    r = client.get("/admin/email-deliveries", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_admin_delivery_returns_records(client, monkeypatch, db_session):
    _secret(monkeypatch)
    h = {"Authorization": "Bearer test-secret"}
    client.post("/webhooks/brevo", json={"event": "hard_bounce", "message-id": "m9", "email": "a@example.com", "reason": "bad", "ts_event": 100}, headers=h)

    token = _admin_token(client, db_session)
    r = client.get("/admin/email-deliveries", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert any(item["brevo_message_id"] == "m9" for item in data)
    item = next(x for x in data if x["brevo_message_id"] == "m9")
    assert item["status"] == "hard_bounce"
    assert item["recipient_hash"] == hashlib.sha256(b"a@example.com").hexdigest()
    assert item["error"] == "bad"
    assert "message-id" not in item
