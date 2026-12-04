"""Choosing a realm on the map registers the student's track in one write."""

import pytest

import model


@pytest.fixture
def code_realm(db_session):
    realm = model.Realm(
        name="Realm of Code",
        slug="code",
        description="Build for the web.",
        order_index=1,
        is_available=True,
        xp_reward=120,
    )
    db_session.add(realm)
    db_session.commit()
    db_session.refresh(realm)

    return realm


@pytest.fixture
def empty_realm(db_session):
    realm = model.Realm(
        name="Realm of Design",
        slug="design",
        description="Shape the interface.",
        order_index=2,
        is_available=True,
        xp_reward=90,
    )
    db_session.add(realm)
    db_session.commit()
    db_session.refresh(realm)

    return realm


@pytest.fixture
def front_end_track(db_session, code_realm):
    track = model.LearningTrack(
        name="Front End",
        slug="front-end",
        description="HTML, CSS, JavaScript.",
        order_index=1,
        is_published=True,
        xp_reward=500,
        realm_id=code_realm.id,
    )
    db_session.add(track)
    db_session.commit()
    db_session.refresh(track)

    return track


def test_selecting_a_realm_registers_its_track(
    client, db_session, make_user, auth_headers, code_realm, front_end_track
):
    user = make_user(email="mapper@example.com")

    response = client.post(
        "/realms/select",
        json={"realm_id": code_realm.id},
        headers=auth_headers(user),
    )

    assert response.status_code == 200, response.text

    body = response.json()

    assert body["current_realm_id"] == code_realm.id
    assert body["selected_track_id"] == front_end_track.id

    db_session.refresh(user)

    assert user.current_realm_id == code_realm.id
    assert user.selected_track_id == front_end_track.id

    activity = (
        db_session.query(model.Activity)
        .filter(model.Activity.user_id == user.id)
        .one()
    )

    assert code_realm.name in activity.message


def test_a_realm_without_a_track_still_saves_the_realm(
    client, db_session, make_user, auth_headers, empty_realm
):
    user = make_user(email="designer@example.com")

    response = client.post(
        "/realms/select",
        json={"realm_id": empty_realm.id},
        headers=auth_headers(user),
    )

    assert response.status_code == 200, response.text

    db_session.refresh(user)

    assert user.current_realm_id == empty_realm.id
    assert user.selected_track_id is None


def test_selecting_an_unknown_realm_is_a_clean_404(
    client, make_user, auth_headers
):
    user = make_user(email="lost@example.com")

    response = client.post(
        "/realms/select",
        json={"realm_id": 987654},
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_track_summaries_expose_their_realm(
    client, make_user, auth_headers, code_realm, front_end_track
):
    user = make_user(email="track@example.com")

    response = client.get("/learning-tracks", headers=auth_headers(user))

    assert response.status_code == 200

    [summary] = response.json()

    assert summary["realm_id"] == code_realm.id
    assert summary["slug"] == "front-end"
