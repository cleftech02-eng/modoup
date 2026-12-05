"""Lesson draft autosave endpoints."""

from model import Lesson, Realm


def _simple_lesson(db_session, realm=None):
    if realm is None:
        realm = Realm(name="R", slug="r", description="d", order_index=1)
        db_session.add(realm)
        db_session.flush()
    lesson = Lesson(
        title="L1",
        content="body",
        order_index=1,
        realm_id=realm.id,
        is_published=True,
        is_required=True,
    )
    db_session.add(lesson)
    db_session.commit()
    db_session.refresh(lesson)
    return lesson, realm


def test_draft_save_and_restore(client, db_session, make_user, auth_headers):
    user = make_user(email="draft@example.com")
    lesson, realm = _simple_lesson(db_session)
    user.current_realm_id = realm.id
    db_session.commit()

    headers = auth_headers(user)

    # No draft yet
    assert client.get(f"/lessons/{lesson.id}/draft", headers=headers).status_code == 404

    payload = {
        "files": [{"path": "index.html", "content": "<h1>hi</h1>"}],
        "selected_tab": "index.html",
        "hints_used": [1],
    }
    saved = client.put(f"/lessons/{lesson.id}/draft", json=payload, headers=headers)
    assert saved.status_code == 200
    body = saved.json()
    assert body["version"] == 1
    assert body["selected_tab"] == "index.html"
    assert body["files"][0]["content"] == "<h1>hi</h1>"

    fetched = client.get(f"/lessons/{lesson.id}/draft", headers=headers).json()
    assert fetched["version"] == 1
    assert fetched["files"] == payload["files"]

    # Second save increments version
    payload2 = dict(payload)
    payload2["selected_tab"] = "style.css"
    saved2 = client.put(
        f"/lessons/{lesson.id}/draft",
        json={**payload2, "base_version": 1},
        headers=headers,
    )
    assert saved2.status_code == 200
    assert saved2.json()["version"] == 2


def test_draft_conflict_returns_409(client, db_session, make_user, auth_headers):
    user = make_user(email="conflict@example.com")
    lesson, realm = _simple_lesson(db_session)
    user.current_realm_id = realm.id
    db_session.commit()

    headers = auth_headers(user)

    client.put(
        f"/lessons/{lesson.id}/draft",
        json={"files": [], "selected_tab": "a"},
        headers=headers,
    )
    client.put(
        f"/lessons/{lesson.id}/draft",
        json={"files": [], "selected_tab": "b", "base_version": 1},
        headers=headers,
    )

    # Stale base_version
    resp = client.put(
        f"/lessons/{lesson.id}/draft",
        json={"files": [], "selected_tab": "c", "base_version": 1},
        headers=headers,
    )
    assert resp.status_code == 409
    assert "server_draft" in resp.json()["detail"]


def test_draft_requires_auth(client, db_session):
    lesson, _ = _simple_lesson(db_session)
    assert client.get(f"/lessons/{lesson.id}/draft").status_code == 401
    assert client.put(f"/lessons/{lesson.id}/draft", json={}).status_code == 401