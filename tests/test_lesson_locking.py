"""Locked lessons are locked on the server, not just greyed out in the UI."""

from model import Activity, Lesson, LessonCompletion, Realm, XpTransaction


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


def test_locked_lesson_bodies_are_never_sent(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-body@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    user.current_realm_id = realm.id
    db_session.commit()

    body = client.get("/lessons", headers=auth_headers(user)).json()

    assert body[0]["state"] == "available"
    assert body[0]["locked"] is False
    assert body[0]["content"] == f"body for lesson 1"

    assert body[1]["state"] == "locked"
    assert body[1]["locked"] is True
    assert body[1]["content"] == ""


    assert db_session.get(Lesson, second.id).content == "body for lesson 2"


def test_a_locked_lesson_cannot_be_completed(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-complete@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    db_session.commit()

    refused = client.post(
        f"/lessons/{second.id}/complete",
        headers=auth_headers(user),
    )

    assert refused.status_code == 403


    assert (
        db_session.query(LessonCompletion).filter_by(user_id=user.id).count()
        == 0
    )
    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 0
    )
    db_session.refresh(user)
    assert user.xp == 0


    allowed = client.post(
        f"/lessons/{first.id}/complete",
        headers=auth_headers(user),
    )
    assert allowed.status_code == 200

    now_allowed = client.post(
        f"/lessons/{second.id}/complete",
        headers=auth_headers(user),
    )
    assert now_allowed.status_code == 200
    db_session.refresh(user)
    assert user.xp == 20


def test_completing_a_lesson_in_a_closed_realm_is_refused(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-realm@example.com")
    realm = _realm(db_session, is_available=False)
    lesson = _lesson(db_session, realm, 1)
    db_session.commit()

    response = client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    )

    assert response.status_code == 403
    assert db_session.query(LessonCompletion).count() == 0
    assert db_session.query(Activity).filter_by(user_id=user.id).count() == 0


def test_an_unpublished_lesson_cannot_be_completed(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-unpublished@example.com")
    realm = _realm(db_session)
    hidden = _lesson(db_session, realm, 1, published=False)
    db_session.commit()

    response = client.post(
        f"/lessons/{hidden.id}/complete",
        headers=auth_headers(user),
    )

    assert response.status_code == 403
    assert db_session.query(LessonCompletion).count() == 0


def test_the_lesson_reward_comes_from_the_lesson(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-reward@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1, xp_reward=25)
    db_session.commit()

    assert client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    ).status_code == 200

    db_session.refresh(user)
    assert user.xp == 25
    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).one().amount
        == 25
    )


def test_a_lesson_worth_no_xp_is_completed_without_a_ledger_row(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lock-zero@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1, xp_reward=0)
    db_session.commit()

    response = client.post(
        f"/lessons/{lesson.id}/complete",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert db_session.query(LessonCompletion).filter_by(user_id=user.id).count() == 1
    assert db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 0
    db_session.refresh(user)
    assert user.xp == 0
