"""The profile endpoint is the whole dashboard, and stays backward compatible."""

from model import Lesson, LessonCompletion, Realm


ORIGINAL_FIELDS = (
    "id",
    "full_name",
    "email",
    "realm",
    "hp",
    "level",
    "completed_lessons",
    "realm_total_lessons",
    "realm_completed_lessons",
    "realm_progress_percent",
)


def _seed_realm(db_session, lessons=3):
    realm = Realm(
        name="Frontend",
        slug="frontend",
        description="front end",
        order_index=1,
    )
    db_session.add(realm)
    db_session.flush()

    for index in range(1, lessons + 1):
        db_session.add(
            Lesson(
                title=f"Lesson {index}",
                content="body",
                order_index=index,
                realm_id=realm.id,
            )
        )

    db_session.commit()
    db_session.refresh(realm)
    return realm


def test_dashboard_keeps_every_original_field(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="compat@example.com")

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    for field in ORIGINAL_FIELDS:
        assert field in body, f"original field {field} disappeared"


def test_dashboard_reports_health_xp_and_level(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="dash@example.com", hp=70, level=2, xp=120)

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    assert body["hp"] == 70
    assert body["max_hp"] == 100
    assert body["level"] == 2
    assert body["xp"] == 120
    assert body["xp_for_next_level"] == 200


def test_dashboard_reports_realm_and_overall_progress(
    client, db_session, make_user, auth_headers
):
    realm = _seed_realm(db_session, lessons=4)
    user = make_user(email="progress@example.com")
    user.current_realm_id = realm.id
    db_session.commit()

    lessons = (
        db_session.query(Lesson).order_by(Lesson.order_index).all()
    )
    for lesson in lessons[:3]:
        db_session.add(
            LessonCompletion(user_id=user.id, lesson_id=lesson.id)
        )
    db_session.commit()

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    assert body["completed_lessons"] == 3
    assert body["realm_total_lessons"] == 4
    assert body["realm_completed_lessons"] == 3
    assert body["realm_progress_percent"] == 75
    assert body["total_lessons"] == 4
    assert body["overall_progress_percent"] == 75


def test_dashboard_has_no_realm_before_one_is_chosen(
    client, db_session, make_user, auth_headers
):
    _seed_realm(db_session, lessons=3)
    user = make_user(email="norealm@example.com")

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    assert body["realm"] is None
    assert body["realm_total_lessons"] == 0
    assert body["realm_progress_percent"] == 0
    assert body["total_lessons"] == 3
    assert body["overall_progress_percent"] == 0


def test_dashboard_reports_zero_engagement_until_those_systems_exist(
    client, db_session, make_user, auth_headers
):
    _seed_realm(db_session, lessons=1)
    user = make_user(email="streak@example.com")
    lesson = db_session.query(Lesson).one()

    completed = client.post(
        f"/lessons/{lesson.id}/complete", headers=auth_headers(user)
    )
    assert completed.status_code == 200

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    assert body["completed_lessons"] == 1

    assert body["current_streak"] == 0
    assert body["longest_streak"] == 0
    assert body["total_active_days"] == 0
    assert body["started_lessons"] == 0
    assert body["learning_seconds"] == 0


def test_dashboard_requires_authentication(client):
    assert client.get("/profile/me").status_code == 401


def test_progress_ignores_optional_and_unpublished_lessons(
    client, db_session, make_user, auth_headers
):
    """The dashboard and the realm map must agree on what counts."""
    user = make_user(email="progress-basis@example.com")

    realm = Realm(
        name="Frontend",
        slug="frontend",
        description="front end",
        order_index=1,
    )
    db_session.add(realm)
    db_session.flush()

    required = Lesson(
        title="Required",
        content="body",
        order_index=1,
        realm_id=realm.id,
    )
    optional = Lesson(
        title="Optional",
        content="body",
        order_index=2,
        realm_id=realm.id,
        is_required=False,
    )
    hidden = Lesson(
        title="Hidden",
        content="body",
        order_index=3,
        realm_id=realm.id,
        is_published=False,
    )
    db_session.add_all([required, optional, hidden])
    db_session.commit()

    user.current_realm_id = realm.id
    db_session.commit()

    for lesson in (required, optional):
        assert client.post(
            f"/lessons/{lesson.id}/complete",
            headers=auth_headers(user),
        ).status_code == 200

    body = client.get("/profile/me", headers=auth_headers(user)).json()


    assert body["total_lessons"] == 1
    assert body["overall_progress_percent"] == 100
    assert body["realm_total_lessons"] == 1
    assert body["realm_progress_percent"] == 100


    assert body["completed_lessons"] == 2
