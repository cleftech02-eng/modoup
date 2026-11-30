"""The realm map decides access server-side; the client only renders it."""

from model import Lesson, LessonCompletion, Realm
from services.realm_service import (
    AVAILABLE,
    COMPLETED,
    IN_PROGRESS,
    LOCKED,
    compute_node_states,
)


def _realm(db, name="Frontend", slug="frontend", order=1, **kwargs):
    realm = Realm(
        name=name,
        slug=slug,
        description=f"{name} realm",
        order_index=order,
        **kwargs,
    )
    db.add(realm)
    db.flush()
    return realm


def _lesson(
    db,
    realm,
    order,
    *,
    title=None,
    required=True,
    published=True,
    prerequisite_lesson_id=None,
    xp_reward=10,
):
    lesson = Lesson(
        title=title or f"Lesson {order}",
        content=f"body for lesson {order}",
        description=f"about lesson {order}",
        order_index=order,
        realm_id=realm.id,
        is_required=required,
        is_published=published,
        prerequisite_lesson_id=prerequisite_lesson_id,
        xp_reward=xp_reward,
    )
    db.add(lesson)
    db.flush()
    return lesson


def _complete(db, user, lesson):
    db.add(LessonCompletion(user_id=user.id, lesson_id=lesson.id))
    db.commit()


def _map(client, user, headers, realm_id=None):
    url = "/realms/map" if realm_id is None else f"/realms/{realm_id}/map"
    return client.get(url, headers=headers)


def _states(body):
    return [node["state"] for node in body["nodes"]]


def test_a_fresh_player_sees_only_the_first_lesson_open(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-fresh@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    third = _lesson(db_session, realm, 3)
    user.current_realm_id = realm.id
    db_session.commit()

    response = _map(client, user, auth_headers(user))

    assert response.status_code == 200
    body = response.json()

    assert _states(body) == [AVAILABLE, LOCKED, LOCKED]
    assert [node["order_index"] for node in body["nodes"]] == [1, 2, 3]
    assert body["is_unlocked"] is True
    assert body["lock_reason"] is None
    assert body["progress"]["progress_percent"] == 0
    assert body["progress"]["is_completed"] is False


    assert [node["lesson_id"] for node in body["nodes"]] == [
        first.id,
        second.id,
        third.id,
    ]


def test_completing_a_lesson_opens_exactly_the_next_one(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-progress@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    _lesson(db_session, realm, 2)
    _lesson(db_session, realm, 3)
    user.current_realm_id = realm.id
    db_session.commit()

    _complete(db_session, user, first)

    body = _map(client, user, auth_headers(user)).json()

    assert _states(body) == [COMPLETED, AVAILABLE, LOCKED]
    assert body["progress"]["required_completed"] == 1
    assert body["progress"]["progress_percent"] == 33


def test_an_optional_lesson_does_not_hold_the_realm_open(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-optional@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    _lesson(db_session, realm, 2, required=False)
    third = _lesson(db_session, realm, 3)
    user.current_realm_id = realm.id
    db_session.commit()

    _complete(db_session, user, first)
    _complete(db_session, user, third)

    body = _map(client, user, auth_headers(user)).json()


    assert _states(body) == [COMPLETED, AVAILABLE, COMPLETED]
    assert body["progress"]["required_completed"] == 2
    assert body["progress"]["completed_lessons"] == 2
    assert body["progress"]["optional_lessons"] == 1
    assert body["progress"]["optional_completed"] == 0
    assert body["progress"]["progress_percent"] == 100
    assert body["progress"]["is_completed"] is True


def test_an_optional_lesson_is_counted_when_it_is_done(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-optional-done@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    optional = _lesson(db_session, realm, 2, required=False)
    user.current_realm_id = realm.id
    db_session.commit()

    _complete(db_session, user, first)
    _complete(db_session, user, optional)

    progress = _map(client, user, auth_headers(user)).json()["progress"]

    assert progress["completed_lessons"] == 2
    assert progress["required_completed"] == 1
    assert progress["optional_completed"] == 1

    assert progress["progress_percent"] == 100


def test_an_unpublished_lesson_stays_shut_and_blocks_nothing(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-unpublished@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    _lesson(db_session, realm, 2, published=False)
    _lesson(db_session, realm, 3)
    user.current_realm_id = realm.id
    db_session.commit()

    _complete(db_session, user, first)

    body = _map(client, user, auth_headers(user)).json()


    assert _states(body) == [COMPLETED, LOCKED, AVAILABLE]
    assert body["progress"]["total_lessons"] == 2


def test_an_explicit_prerequisite_from_another_realm_is_respected(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-cross-realm@example.com")
    other = _realm(db_session, name="Backend", slug="backend", order=2)
    gate = _lesson(db_session, other, 1)

    realm = _realm(db_session, name="DevOps", slug="devops", order=3)
    first = _lesson(db_session, realm, 1)
    _lesson(db_session, realm, 2, prerequisite_lesson_id=gate.id)
    user.current_realm_id = realm.id
    db_session.commit()

    _complete(db_session, user, first)
    assert _states(_map(client, user, auth_headers(user)).json()) == [
        COMPLETED,
        LOCKED,
    ]

    _complete(db_session, user, gate)
    assert _states(_map(client, user, auth_headers(user)).json()) == [
        COMPLETED,
        AVAILABLE,
    ]


def test_an_unavailable_realm_shuts_every_lesson(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-closed@example.com")
    realm = _realm(db_session, is_available=False)
    _lesson(db_session, realm, 1)
    _lesson(db_session, realm, 2)
    db_session.commit()

    body = _map(client, user, auth_headers(user), realm_id=realm.id).json()

    assert body["is_unlocked"] is False
    assert body["lock_reason"] == "realm_unavailable"
    assert _states(body) == [LOCKED, LOCKED]


def test_a_realm_opens_only_when_its_prerequisite_realm_is_complete(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-prereq@example.com")
    first_realm = _realm(db_session, name="Frontend", slug="frontend", order=1)
    lesson_a = _lesson(db_session, first_realm, 1)
    lesson_b = _lesson(db_session, first_realm, 2)

    second_realm = _realm(
        db_session,
        name="Backend",
        slug="backend",
        order=2,
        prerequisite_realm_id=first_realm.id,
    )
    _lesson(db_session, second_realm, 1)
    db_session.commit()

    body = _map(
        client, user, auth_headers(user), realm_id=second_realm.id
    ).json()

    assert body["is_unlocked"] is False
    assert body["lock_reason"] == "prerequisite_realm_incomplete"
    assert body["prerequisite_realm"]["slug"] == "frontend"
    assert _states(body) == [LOCKED]


    _complete(db_session, user, lesson_a)
    body = _map(
        client, user, auth_headers(user), realm_id=second_realm.id
    ).json()
    assert body["is_unlocked"] is False

    _complete(db_session, user, lesson_b)
    body = _map(
        client, user, auth_headers(user), realm_id=second_realm.id
    ).json()
    assert body["is_unlocked"] is True
    assert body["lock_reason"] is None
    assert _states(body) == [AVAILABLE]


def test_selecting_a_locked_realm_is_refused(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-select@example.com")
    realm = _realm(db_session)
    _lesson(db_session, realm, 1)
    closed = _realm(db_session, name="Closed", slug="closed", order=2, is_available=False)
    _lesson(db_session, closed, 1)
    db_session.commit()

    allowed = client.post(
        "/realms/select",
        json={"realm_id": realm.id},
        headers=auth_headers(user),
    )
    assert allowed.status_code == 200

    refused = client.post(
        "/realms/select",
        json={"realm_id": closed.id},
        headers=auth_headers(user),
    )
    assert refused.status_code == 403

    db_session.refresh(user)
    assert user.current_realm_id == realm.id


def test_the_map_needs_a_chosen_realm_and_a_real_one(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="map-missing@example.com")
    db_session.commit()

    assert _map(client, user, auth_headers(user)).status_code == 400

    missing = client.get("/realms/999999/map", headers=auth_headers(user))
    assert missing.status_code == 404


def test_realms_are_listed_in_map_order(
    client, db_session, make_user, auth_headers
):
    _realm(db_session, name="Third", slug="third", order=30)
    _realm(db_session, name="First", slug="first", order=10)
    _realm(db_session, name="Second", slug="second", order=20)
    db_session.commit()

    body = client.get("/realms").json()

    assert [realm["slug"] for realm in body] == ["first", "second", "third"]
    assert all("order_index" in realm for realm in body)
    assert all("xp_reward" in realm for realm in body)


def test_in_progress_is_reported_for_an_active_lesson(
    db_session, make_user
):
    """The session table arrives in a later phase; the rule already works."""
    user = make_user(email="map-in-progress@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    db_session.commit()

    lessons = [first, second]
    states = compute_node_states(
        lessons,
        completed_ids=set(),
        in_progress_ids={first.id},
    )

    assert [state for _, state in states] == [IN_PROGRESS, LOCKED]


    states = compute_node_states(
        lessons,
        completed_ids={first.id},
        in_progress_ids={first.id},
    )
    assert [state for _, state in states] == [COMPLETED, AVAILABLE]
