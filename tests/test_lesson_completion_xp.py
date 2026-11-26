"""Completion must award XP once, through the ledger, and never touch HP."""

from model import Lesson, PlayerStats, Realm, XpTransaction


def _seed_lesson(db_session, order_index=1):
    realm = Realm(
        name=f"Realm {order_index}",
        slug=f"realm-{order_index}",
        description="test realm",
    )
    db_session.add(realm)
    db_session.flush()

    lesson = Lesson(
        title=f"Lesson {order_index}",
        content="lesson body",
        order_index=order_index,
        realm_id=realm.id,
    )
    db_session.add(lesson)
    db_session.commit()
    db_session.refresh(lesson)

    return lesson


def test_completing_a_lesson_awards_xp_once(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="complete@example.com")
    lesson = _seed_lesson(db_session)

    response = client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    )

    assert response.status_code == 200

    db_session.refresh(user)
    assert user.xp == 10
    assert user.level == 1

    # HP is health now and is untouched by learning.
    assert user.hp == user.max_hp
    assert response.json()["hp"] == user.max_hp

    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 1
    )

    # A replay is rejected and pays nothing.
    replay = client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    )

    assert replay.status_code == 400
    db_session.refresh(user)
    assert user.xp == 10
    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 1
    )


def test_completion_updates_player_stats(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="stats@example.com")
    lesson = _seed_lesson(db_session)

    response = client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    )
    assert response.status_code == 200

    stats = (
        db_session.query(PlayerStats).filter_by(user_id=user.id).one()
    )
    assert stats.total_lessons_completed == 1
    assert stats.last_completion_at is not None


def test_second_lesson_moves_the_player_towards_level_two(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="two@example.com")
    first = _seed_lesson(db_session, order_index=1)
    second = _seed_lesson(db_session, order_index=2)

    for lesson in (first, second):
        assert client.post(
            f"/lessons/{lesson.id}/complete",
            headers=auth_headers(user),
        ).status_code == 200

    db_session.refresh(user)
    assert user.xp == 20
    assert user.level == 1
