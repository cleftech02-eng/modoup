"""The learning profile tracks HTML, CSS, JavaScript and Python.

Skills are derived from completed lessons and stored on ``user_skills`` so the
planned chat feature can read them without replaying every completion.
"""

from model import (
    LearningTrack,
    Lesson,
    LessonCompletion,
    Realm,
    TrackModule,
    UserSkill,
)

from services import skill_service

TECHNOLOGIES = ["HTML", "CSS", "JavaScript", "Python"]


def _realm(db_session):
    realm = Realm(
        name="Frontend",
        slug="frontend",
        description="test realm",
        order_index=1,
    )
    db_session.add(realm)
    db_session.flush()

    return realm


def _track(db_session, realm):
    track = LearningTrack(
        name="Frontend Development",
        slug="frontend",
        description="test track",
        order_index=1,
        realm_id=realm.id,
    )
    db_session.add(track)
    db_session.flush()

    return track


def _module(db_session, track, title, order):
    module = TrackModule(track_id=track.id, title=title, order_index=order)
    db_session.add(module)
    db_session.flush()

    return module


def _lesson(db_session, realm, module, order, title):
    lesson = Lesson(
        title=title,
        description="about the lesson",
        content="lesson body",
        order_index=order,
        realm_id=realm.id,
        module_id=module.id,
    )
    db_session.add(lesson)
    db_session.flush()

    return lesson


def _two_phase_course(db_session):
    realm = _realm(db_session)
    track = _track(db_session, realm)
    html = _module(db_session, track, "Phase 1 — HTML Fundamentals", 1)
    javascript = _module(db_session, track, "Phase 3 — JavaScript Fundamentals", 2)

    lessons = [
        _lesson(db_session, realm, html, 1, "Introduction to HTML"),
        _lesson(db_session, realm, html, 2, "Forms and Tables"),
        _lesson(db_session, realm, javascript, 3, "Introduction to JavaScript"),
    ]

    return realm, lessons


def test_profile_lists_the_four_technologies(client, db_session, make_user, auth_headers):
    _two_phase_course(db_session)
    user = make_user(email="profile-skills@example.com")

    body = client.get("/profile/me", headers=auth_headers(user)).json()

    assert [skill["technology"] for skill in body["skills"]] == TECHNOLOGIES


def test_completed_lessons_raise_only_the_matching_skill(
    client, db_session, make_user, auth_headers
):
    _, lessons = _two_phase_course(db_session)
    user = make_user(email="html-progress@example.com")
    db_session.add(LessonCompletion(user_id=user.id, lesson_id=lessons[0].id))
    db_session.commit()

    body = client.get("/profile/skills", headers=auth_headers(user)).json()
    skills = {skill["technology"]: skill for skill in body}

    assert skills["HTML"]["completed_lessons"] == 1
    assert skills["HTML"]["total_lessons"] == 2
    assert skills["HTML"]["progress_percent"] == 50
    assert skills["CSS"]["completed_lessons"] == 0
    assert skills["JavaScript"]["completed_lessons"] == 0


def test_skills_are_stored_on_the_profile(
    client, db_session, make_user, auth_headers
):
    _, lessons = _two_phase_course(db_session)
    user = make_user(email="stored-skills@example.com")
    db_session.add(LessonCompletion(user_id=user.id, lesson_id=lessons[0].id))
    db_session.commit()

    client.get("/profile/me", headers=auth_headers(user))

    stored = (
        db_session.query(UserSkill)
        .filter(UserSkill.user_id == user.id)
        .order_by(UserSkill.technology)
        .all()
    )

    assert len(stored) == 4
    assert {row.technology for row in stored} == set(TECHNOLOGIES)
    html = next(row for row in stored if row.technology == "HTML")
    assert (html.completed_lessons, html.total_lessons) == (1, 2)
    assert html.progress_percent == 50


def test_python_is_tracked_before_its_lessons_exist(
    client, db_session, make_user, auth_headers
):
    _two_phase_course(db_session)
    user = make_user(email="python-pending@example.com")

    body = client.get("/profile/skills", headers=auth_headers(user)).json()
    python = next(skill for skill in body if skill["technology"] == "Python")

    assert python["total_lessons"] == 0
    assert python["completed_lessons"] == 0
    assert python["progress_percent"] == 0
    assert python["level"] == 1


def test_react_lessons_count_as_javascript(db_session):
    realm = _realm(db_session)
    track = _track(db_session, realm)
    react = _module(db_session, track, "Phase 4 — React Development", 1)
    db_session.add(
        _lesson(db_session, realm, react, 1, "Components and JSX")
    )
    db_session.commit()

    assert skill_service.technology_for_lesson(
        db_session.query(Lesson).first()
    ) == "JavaScript"


def test_skill_level_grows_every_four_lessons(db_session):
    assert skill_service.skill_level(0) == 1
    assert skill_service.skill_level(3) == 1
    assert skill_service.skill_level(4) == 2
    assert skill_service.skill_level(8) == 3
    assert skill_service.skill_level(100) == skill_service.MAX_LEVEL
