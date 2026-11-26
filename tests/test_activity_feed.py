"""The activity feed must only ever return the caller's own events."""

from model import Activity


def test_feed_returns_only_the_callers_events(
    client, db_session, make_user, auth_headers
):
    alice = make_user(email="alice@example.com")
    bob = make_user(email="bob@example.com")

    db_session.add_all([
        Activity(
            user_id=alice.id,
            type="lesson_completed",
            message="alice finished a lesson",
        ),
        Activity(
            user_id=bob.id,
            type="lesson_completed",
            message="bob finished a lesson",
        ),
    ])
    db_session.commit()

    response = client.get("/activity", headers=auth_headers(alice))

    assert response.status_code == 200
    body = response.json()
    assert [row["user_id"] for row in body] == [alice.id]
    assert body[0]["message"] == "alice finished a lesson"


def test_feed_requires_authentication(client):
    assert client.get("/activity").status_code == 401


def test_feed_respects_limit(client, db_session, make_user, auth_headers):
    user = make_user(email="limit@example.com")

    db_session.add_all([
        Activity(
            user_id=user.id,
            type="lesson_completed",
            message=f"event {index}",
        )
        for index in range(5)
    ])
    db_session.commit()

    response = client.get("/activity?limit=2", headers=auth_headers(user))

    assert response.status_code == 200
    assert len(response.json()) == 2
