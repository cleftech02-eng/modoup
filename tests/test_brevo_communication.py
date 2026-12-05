import uuid
from types import SimpleNamespace

import pytest
import requests

from services import communication_service
from services import email_service


def _fake_settings(**overrides):
    values = {
        "BREVO_API_KEY": "brevo-test-key",
        "RESEND_API_KEY": "",
        "MAIL_FROM": "sender@example.com",
        "MAIL_FROM_NAME": "Modo Up",
        "EMAIL_PROVIDER": "brevo",
        "BASE_URL": "https://modoup-1.onrender.com",
        "FRONTEND_URL": "https://modoup.vercel.app",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _response(status_code=200, payload=None, text=""):
    class Response:
        def __init__(self):
            self.status_code = status_code
            self._payload = payload or {}
            self.text = text or ""

        def json(self):
            return self._payload

    return Response()


def test_brevo_success_captures_message_id(monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["headers"] = kwargs.get("headers", {})
        captured["json"] = kwargs.get("json", {})
        return _response(200, {"messageId": "brevo-msg-123"})

    monkeypatch.setattr(email_service.requests, "post", fake_post)

    result = email_service.send_email(
        "learner@example.com",
        "Hello",
        "plain text",
        html="<p>hello</p>",
        event_type="test",
    )

    assert result.ok is True
    assert result.message_id == "brevo-msg-123"
    assert captured["url"] == email_service.BREVO_API_URL
    assert captured["headers"]["api-key"] == "brevo-test-key"
    assert captured["json"]["sender"]["email"] == "sender@example.com"
    assert captured["json"]["to"] == [{"email": "learner@example.com"}]


def test_brevo_invalid_api_key(monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(
        email_service.requests, "post", lambda *a, **k: _response(401, text="unauthorized")
    )

    result = email_service.send_email("learner@example.com", "Hello", "text")

    assert result.ok is False
    assert result.message_id is None


def test_brevo_timeout(monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    def raise_timeout(*a, **k):
        raise requests.exceptions.Timeout("timed out")

    monkeypatch.setattr(email_service.requests, "post", raise_timeout)

    result = email_service.send_email("learner@example.com", "Hello", "text")

    assert result.ok is False
    assert result.error == "timeout"


def test_user_without_email_skips_welcome(db_session):
    user = db_session.query(__import__("model").User).first()
    # create minimal user without email
    from model import User
    from auth.password import hash_password

    user = User(full_name="No Email", username=f"noemail-{uuid.uuid4().hex[:8]}", password_hash=hash_password("Password123!"))
    db_session.add(user)
    db_session.commit()

    assert communication_service.send_welcome_email(user) is False


def test_disabled_notifications_skip_lesson_email(db_session):
    from model import User
    from auth.password import hash_password

    user = User(
        full_name="Pref User",
        username=f"pref-{uuid.uuid4().hex[:8]}",
        email=f"pref-{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("Password123!"),
        notify_lesson_completion=False,
    )
    db_session.add(user)
    db_session.commit()

    assert communication_service.send_lesson_completed_email(user, "Lesson 1", 10) is False


def test_welcome_email_trigger_on_signup(client, monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs.get("json", {})))
        return _response(200, {"messageId": "welcome-1"})

    monkeypatch.setattr(email_service.requests, "post", fake_post)

    email = f"welcome-{uuid.uuid4().hex}@example.com"
    response = client.post(
        "/auth/signup",
        json={"full_name": "Welcome User", "username": f"w-{uuid.uuid4().hex[:8]}", "email": email, "password": "Password123!"},
    )

    assert response.status_code == 201
    assert any(call[1].get("subject") == "Welcome to MODO UP" for call in calls)


def test_announcement_requires_admin(client, make_user, auth_headers):
    user = make_user(email=f"learner-{uuid.uuid4().hex}@example.com")
    headers = auth_headers(user)

    response = client.post(
        "/admin/announcements",
        json={"subject": "Hello", "content": "World"},
        headers=headers,
    )

    assert response.status_code == 403


def test_announcement_admin_success(client, make_user, auth_headers, monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)
    monkeypatch.setattr(email_service.requests, "post", lambda *a, **k: _response(200, {"messageId": "ann-1"}))

    admin = make_user(email=f"admin-{uuid.uuid4().hex}@example.com", is_admin=True)
    headers = auth_headers(admin)

    # Opt in a recipient.
    from model import User

    recipient = make_user(email=f"recipient-{uuid.uuid4().hex}@example.com")
    recipient.subscribe_announcements = True
    # ensure token not needed

    response = client.post(
        "/admin/announcements",
        json={"subject": "Hello", "content": "World"},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["eligible"] >= 1
    assert body["sent"] >= 1


def test_unsubscribe_endpoint(db_session, client):
    from model import User
    from auth.password import hash_password

    user = User(
        full_name="Unsub User",
        username=f"unsub-{uuid.uuid4().hex[:8]}",
        email=f"unsub-{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("Password123!"),
        subscribe_announcements=True,
        notify_lesson_completion=True,
    )
    user.email_unsubscribe_token = "unsubscribe-token-1234567890"
    db_session.add(user)
    db_session.commit()

    response = client.get("/email/unsubscribe?token=unsubscribe-token-1234567890")

    assert response.status_code == 200
    db_session.refresh(user)
    assert user.subscribe_announcements is False
    assert user.notify_lesson_completion is False


def test_duplicate_lesson_completion_does_not_repeat_email(client, db_session, monkeypatch):
    monkeypatch.setattr(email_service, "get_settings", lambda: _fake_settings())
    monkeypatch.setattr(email_service, "_provider_name", lambda: "brevo")
    monkeypatch.setattr(email_service, "email_configured", lambda: True)

    calls = []

    def fake_post(url, **kwargs):
        calls.append(kwargs.get("json", {}).get("subject"))
        return _response(200, {"messageId": "lesson-1"})

    monkeypatch.setattr(email_service.requests, "post", fake_post)

    from model import Realm, LearningTrack, TrackModule, Lesson, User
    from auth.password import hash_password

    realm = Realm(name="R", slug=f"r-{uuid.uuid4().hex[:6]}", description="r", order_index=1)
    db_session.add(realm)
    db_session.flush()
    track = LearningTrack(name="T", slug=f"t-{uuid.uuid4().hex[:6]}", description="t", order_index=1, realm_id=realm.id)
    db_session.add(track)
    db_session.flush()
    module = TrackModule(track_id=track.id, title="M", order_index=1)
    db_session.add(module)
    db_session.flush()
    lesson = Lesson(title="Lesson X", content="body", order_index=1, realm_id=realm.id, module_id=module.id, xp_reward=5)
    db_session.add(lesson)
    db_session.commit()

    user = User(
        full_name="Learner",
        username=f"learner-{uuid.uuid4().hex[:8]}",
        email=f"learner-{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("Password123!"),
        notify_lesson_completion=True,
    )
    db_session.add(user)
    db_session.commit()

    # Enable preference via service to be safe.
    user.notify_lesson_completion = True
    db_session.commit()

    from auth.jwt import create_access_token

    headers = {"Authorization": f"Bearer {create_access_token(user.id)}"}

    first = client.post(f"/lessons/{lesson.id}/complete", headers=headers)
    assert first.status_code == 200

    second = client.post(f"/lessons/{lesson.id}/complete", headers=headers)
    assert second.status_code == 400

    lesson_subjects = [s for s in calls if s == "Lesson completed on MODO UP"]
    assert len(lesson_subjects) <= 1