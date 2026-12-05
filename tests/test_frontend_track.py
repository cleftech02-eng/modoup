"""Frontend Development track: phases, examinations, badges and administration."""

from model import (
    AchievementBadge,
    Exercise,
    LearningTrack,
    Lesson,
    LessonCompletion,
    LessonContent,
    Project,
    ProjectSubmission,
    Quiz,
    QuizAttempt,
    QuizOption,
    QuizQuestion,
    Realm,
    TrackModule,
    UserBadge,
    XpTransaction,
)


def _realm(db, **kwargs):
    realm = Realm(
        name=kwargs.pop("name", "Frontend Development"),
        slug=kwargs.pop("slug", "frontend-development"),
        description="test realm",
        order_index=kwargs.pop("order_index", 1),
        **kwargs,
    )
    db.add(realm)
    db.flush()
    return realm


def _track(db, realm, **kwargs):
    track = LearningTrack(
        name=kwargs.pop("name", "Frontend Development"),
        slug=kwargs.pop("slug", "frontend"),
        description="track",
        order_index=kwargs.pop("order_index", 1),
        xp_reward=kwargs.pop("xp_reward", 500),
        realm_id=realm.id,
        **kwargs,
    )
    db.add(track)
    db.flush()
    return track


def _module(db, track, order=1, title=None):
    module = TrackModule(
        track_id=track.id,
        title=title or f"Phase {order}",
        order_index=order,
    )
    db.add(module)
    db.flush()
    return module


def _lesson(db, realm, module, order=1, **kwargs):
    lesson = Lesson(
        title=kwargs.pop("title", f"Lesson {order}"),
        content=kwargs.pop("content", "body"),
        order_index=order,
        realm_id=realm.id,
        module_id=module.id,
        **kwargs,
    )
    db.add(lesson)
    db.flush()
    return lesson


def _exam(db, module, questions=2, published=True):
    exam = Quiz(
        module_id=module.id,
        quiz_type="phase_exam",
        title=f"{module.title} Examination",
        passing_score=70,
        xp_reward=50,
        is_published=published,
        order_index=1,
    )
    db.add(exam)
    db.flush()

    pairs = []

    for index in range(1, questions + 1):
        question = QuizQuestion(
            quiz_id=exam.id,
            prompt=f"Exam question {index}",
            explanation=f"Explanation {index}",
            order_index=index,
            points=1,
        )
        db.add(question)
        db.flush()

        correct = QuizOption(
            question_id=question.id,
            text="correct",
            is_correct=True,
            order_index=1,
        )
        wrong = QuizOption(
            question_id=question.id,
            text="wrong",
            is_correct=False,
            order_index=2,
        )
        db.add_all([correct, wrong])
        db.flush()
        pairs.append((question, correct, wrong))

    return exam, pairs


def _project(db, track, module, **kwargs):
    project = Project(
        track_id=track.id,
        module_id=module.id,
        title=kwargs.pop("title", f"{module.title} Project"),
        xp_reward=kwargs.pop("xp_reward", 100),
        order_index=module.order_index,
        **kwargs,
    )
    db.add(project)
    db.flush()
    return project


def _complete(db, user, lessons):
    for lesson in lessons:
        db.add(LessonCompletion(user_id=user.id, lesson_id=lesson.id))
    db.commit()


def _answers(pairs, correct=True):
    return {
        "answers": [
            {"question_id": question.id, "option_ids": [good.id if correct else bad.id]}
            for question, good, bad in pairs
        ]
    }


def _two_phase_track(db):
    realm = _realm(db)
    track = _track(db, realm)
    first = _module(db, track, 1, "Phase 1")
    second = _module(db, track, 2, "Phase 2")
    lessons = [_lesson(db, realm, first, 1), _lesson(db, realm, first, 2)]
    _lesson(db, realm, second, 3)
    db.commit()
    return track, first, second, lessons





def test_phases_are_listed_with_the_second_one_locked(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="phases@example.com")
    track, first, second, _ = _two_phase_track(db_session)

    body = client.get(
        f"/learning-tracks/{track.id}/phases", headers=auth_headers(user)
    ).json()

    assert [phase["module_id"] for phase in body] == [first.id, second.id]
    assert body[0]["unlocked"] is True
    assert body[0]["lock_reason"] is None
    assert body[1]["unlocked"] is False
    assert body[1]["lock_reason"] == "phase_exam_missing"
    assert body[0]["completed"] is False


def test_exam_needs_every_lesson_first(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exam-gate@example.com")
    _, first, _, lessons = _two_phase_track(db_session)
    exam, _ = _exam(db_session, first)
    db_session.commit()

    headers = auth_headers(user)

    availability = client.get(f"/phases/{first.id}", headers=headers).json()
    assert availability["available"] is False
    assert "lessons_incomplete" in availability["reasons"]
    assert availability["lessons_remaining"] == 2

    blocked = client.get(f"/phases/{first.id}/exam", headers=headers)
    assert blocked.status_code == 403
    assert blocked.json()["detail"]["reasons"] == ["lessons_incomplete"]

    _complete(db_session, user, lessons)

    opened = client.get(f"/phases/{first.id}/exam", headers=headers)
    assert opened.status_code == 200
    body = opened.json()
    assert body["id"] == exam.id
    assert "is_correct" not in opened.text


def test_exam_is_graded_with_a_seventy_percent_pass_mark(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exam-grade@example.com")
    _, first, _, lessons = _two_phase_track(db_session)
    exam, pairs = _exam(db_session, first)
    db_session.commit()
    _complete(db_session, user, lessons)

    headers = auth_headers(user)

    failed = client.post(
        f"/phases/{first.id}/exam/submit",
        json=_answers(pairs, correct=False),
        headers=headers,
    )

    assert failed.status_code == 200
    body = failed.json()
    assert body["percentage"] == 0
    assert body["passed"] is False
    assert body["xp_awarded"] == 0
    assert body["results"][0]["explanation"] == "Explanation 1"

    passed = client.post(
        f"/phases/{first.id}/exam/submit",
        json=_answers(pairs),
        headers=headers,
    ).json()

    assert passed["percentage"] == 100
    assert passed["passed"] is True
    assert passed["xp_awarded"] == 50


    retake = client.post(
        f"/phases/{first.id}/exam/submit",
        json=_answers(pairs),
        headers=headers,
    ).json()

    assert retake["passed"] is True
    assert retake["xp_awarded"] == 0

    db_session.refresh(user)
    assert user.xp == 50
    assert (
        db_session.query(XpTransaction)
        .filter_by(user_id=user.id, source_type="quiz", source_id=exam.id)
        .count()
        == 1
    )
    assert (
        db_session.query(QuizAttempt)
        .filter_by(user_id=user.id, quiz_id=exam.id)
        .count()
        == 3
    )


def test_attempt_history_returns_feedback(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exam-history@example.com")
    _, first, _, lessons = _two_phase_track(db_session)
    _, pairs = _exam(db_session, first)
    db_session.commit()
    _complete(db_session, user, lessons)

    headers = auth_headers(user)

    attempt = client.post(
        f"/phases/{first.id}/exam/submit",
        json=_answers(pairs, correct=False),
        headers=headers,
    ).json()

    history = client.get(
        f"/phases/{first.id}/exam/attempts", headers=headers
    ).json()
    assert len(history) == 1
    assert history[0]["attempt_id"] == attempt["attempt_id"]
    assert history[0]["passed"] is False

    detail = client.get(
        f"/phases/{first.id}/exam/attempts/{attempt['attempt_id']}",
        headers=headers,
    ).json()

    assert detail["results"][0]["is_correct"] is False
    assert detail["results"][0]["correct_option_ids"]
    assert detail["results"][0]["explanation"]


def test_phase_two_opens_only_after_exam_and_project(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="unlock@example.com")
    track, first, second, lessons = _two_phase_track(db_session)
    _, pairs = _exam(db_session, first)
    project = _project(db_session, track, first)
    db_session.commit()

    _complete(db_session, user, lessons)
    headers = auth_headers(user)

    client.post(
        f"/phases/{first.id}/exam/submit",
        json=_answers(pairs),
        headers=headers,
    )


    still_locked = client.get(
        f"/learning-tracks/{track.id}/phases", headers=headers
    ).json()
    assert still_locked[1]["unlocked"] is False
    assert still_locked[0]["exam_passed"] is True
    assert still_locked[0]["completed"] is False

    client.post(
        f"/projects/{project.id}/submit",
        json={"content": "My phase 1 project"},
        headers=headers,
    )

    unlocked = client.get(
        f"/learning-tracks/{track.id}/phases", headers=headers
    ).json()
    assert unlocked[0]["project_submitted"] is True
    assert unlocked[0]["completed"] is True
    assert unlocked[1]["unlocked"] is True


def test_an_unpublished_exam_is_not_delivered(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exam-hidden@example.com")
    _, first, _, lessons = _two_phase_track(db_session)
    _exam(db_session, first, published=False)
    db_session.commit()
    _complete(db_session, user, lessons)

    headers = auth_headers(user)

    availability = client.get(f"/phases/{first.id}", headers=headers).json()
    assert availability["exam_id"] is None
    assert availability["available"] is False

    assert client.get(f"/phases/{first.id}/exam", headers=headers).status_code == 403





def test_badges_are_awarded_once_and_shown_on_the_profile(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="badge@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, _module(db_session, _track(db_session, realm)), 1)
    db_session.add(AchievementBadge(
        slug="first-lesson",
        name="First Lesson Completed",
        description="Finish your very first lesson.",
        icon="flag",
        category="lesson",
        criteria={"type": "lessons_completed", "count": 1, "track_slug": "frontend"},
    ))
    db_session.commit()

    headers = auth_headers(user)

    assert client.post(
        f"/lessons/{lesson.id}/complete", headers=headers
    ).status_code == 200

    first = client.get("/achievements/me", headers=headers).json()
    second = client.get("/achievements/me", headers=headers).json()

    assert [badge["slug"] for badge in first] == ["first-lesson"]
    assert len(second) == 1
    assert db_session.query(UserBadge).filter_by(user_id=user.id).count() == 1

    profile = client.get("/profile/me", headers=headers).json()
    assert profile["badge_count"] == 1
    assert profile["badges"][0]["slug"] == "first-lesson"


def test_a_badge_is_not_given_before_its_criterion_is_met(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="badge-early@example.com")
    realm = _realm(db_session)
    track = _track(db_session, realm)
    module = _module(db_session, track, 1)
    _lesson(db_session, realm, module, 1)
    db_session.add(AchievementBadge(
        slug="html-explorer",
        name="HTML Explorer",
        description="Complete every HTML lesson.",
        icon="code",
        category="phase",
        criteria={"type": "module_lessons", "module_order": 1, "track_slug": "frontend"},
    ))
    db_session.commit()

    assert client.get("/achievements/me", headers=auth_headers(user)).json() == []





def test_students_cannot_reach_the_admin_api(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="not-admin@example.com")
    db_session.commit()

    for path in ("/admin/tracks", "/admin/badges", "/admin/stats"):
        assert client.get(path, headers=auth_headers(user)).status_code == 403

    assert client.get("/admin/tracks").status_code == 401


def test_an_admin_can_create_content_and_students_cannot_see_drafts(
    client, db_session, make_user, auth_headers
):
    admin = make_user(email="admin@example.com", is_admin=True)
    student = make_user(email="student@example.com")
    realm = _realm(db_session)
    db_session.commit()

    admin_headers = auth_headers(admin)

    track = client.post(
        "/admin/tracks",
        json={
            "name": "Draft Track",
            "slug": "draft-track",
            "description": "draft",
            "order_index": 9,
            "realm_id": realm.id,
        },
        headers=admin_headers,
    )
    assert track.status_code == 201
    track_id = track.json()["id"]

    module = client.post(
        f"/admin/tracks/{track_id}/modules",
        json={"title": "Draft Module", "order_index": 1},
        headers=admin_headers,
    )
    assert module.status_code == 201
    module_id = module.json()["id"]

    lesson = client.post(
        f"/admin/modules/{module_id}/lessons",
        json={
            "title": "Draft Lesson",
            "content": "draft body",
            "order_index": 1,
            "is_published": False,
        },
        headers=admin_headers,
    )
    assert lesson.status_code == 201
    lesson_id = lesson.json()["id"]

    content = client.post(
        f"/admin/lessons/{lesson_id}/contents",
        json={
            "content_type": "text",
            "title": "Intro",
            "order_index": 1,
            "body": "hello",
        },
        headers=admin_headers,
    )
    assert content.status_code == 201


    assert (
        client.get(
            f"/admin/lessons/{lesson_id}", headers=auth_headers(student)
        ).status_code
        == 403
    )
    assert (
        client.get(f"/lessons/{lesson_id}", headers=auth_headers(student)).status_code
        == 404
    )

    published = client.patch(
        f"/admin/lessons/{lesson_id}",
        json={"is_published": True},
        headers=admin_headers,
    )
    assert published.status_code == 200
    assert published.json()["is_published"] is True


def test_an_admin_can_build_an_examination_with_questions(
    client, db_session, make_user, auth_headers
):
    admin = make_user(email="exam-admin@example.com", is_admin=True)
    track, first, _, _ = _two_phase_track(db_session)
    db_session.commit()

    headers = auth_headers(admin)

    exam = client.post(
        f"/admin/modules/{first.id}/exam",
        json={"title": "Phase 1 Examination", "xp_reward": 50},
        headers=headers,
    )
    assert exam.status_code == 201
    exam_id = exam.json()["id"]
    assert exam.json()["passing_score"] == 70
    assert exam.json()["quiz_type"] == "phase_exam"

    question = client.post(
        f"/admin/quizzes/{exam_id}/questions",
        json={
            "prompt": "What is HTML?",
            "order_index": 1,
            "explanation": "A markup language.",
            "options": [
                {"text": "A markup language", "is_correct": True, "order_index": 1},
                {"text": "A database", "is_correct": False, "order_index": 2},
            ],
        },
        headers=headers,
    )
    assert question.status_code == 201
    assert len(question.json()["options"]) == 2


    duplicate = client.post(
        f"/admin/modules/{first.id}/exam",
        json={"title": "Another"},
        headers=headers,
    )
    assert duplicate.status_code == 409

    detail = client.get(f"/admin/quizzes/{exam_id}", headers=headers).json()
    assert detail["question_count"] == 1
    assert detail["questions"][0]["options"][0]["is_correct"] is True


def test_an_admin_can_review_a_project_submission(
    client, db_session, make_user, auth_headers
):
    admin = make_user(email="reviewer@example.com", is_admin=True)
    student = make_user(email="submitter@example.com")
    track, first, _, _ = _two_phase_track(db_session)
    project = _project(db_session, track, first)
    db_session.commit()

    submission = client.post(
        f"/projects/{project.id}/submit",
        json={"content": "work", "repository_url": "https://git.test/x"},
        headers=auth_headers(student),
    ).json()

    reviewed = client.patch(
        f"/admin/project-submissions/{submission['id']}",
        json={"status": "evaluated", "score": 88, "feedback": "Strong work"},
        headers=auth_headers(admin),
    )

    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "evaluated"
    assert reviewed.json()["score"] == 88

    listing = client.get(
        f"/admin/project-submissions?project_id={project.id}",
        headers=auth_headers(admin),
    ).json()
    assert len(listing) == 1
    assert listing[0]["feedback"] == "Strong work"


def test_admin_rejects_an_unknown_review_status(
    client, db_session, make_user, auth_headers
):
    admin = make_user(email="reviewer2@example.com", is_admin=True)
    student = make_user(email="submitter2@example.com")
    track, first, _, _ = _two_phase_track(db_session)
    project = _project(db_session, track, first)
    db_session.commit()

    submission = client.post(
        f"/projects/{project.id}/submit",
        json={"content": "work"},
        headers=auth_headers(student),
    ).json()

    response = client.patch(
        f"/admin/project-submissions/{submission['id']}",
        json={"status": "approved"},
        headers=auth_headers(admin),
    )

    assert response.status_code == 400





def test_generated_diagrams_are_served(client):
    response = client.get("/media/css-box-model.svg")

    assert response.status_code == 200
    assert "image/svg+xml" in response.headers["content-type"]
    assert "box model" in response.text.lower()

    assert client.get("/media/does-not-exist.svg").status_code == 404


def test_first_lesson_badge_awarded_once(client, db_session, make_user, auth_headers):
    db_session.add(AchievementBadge(
        slug="first-lesson",
        name="First Lesson",
        description="Complete a lesson",
        icon="flag",
        category="lesson",
        criteria={"type": "lessons_completed", "count": 1, "track_slug": "frontend"},
        xp_reward=0,
        order_index=1,
        is_active=True,
    ))
    db_session.commit()

    user = make_user(email="badge@example.com")
    track, first, second, lessons = _two_phase_track(db_session)
    headers = auth_headers(user)

    response = client.post(f"/lessons/{lessons[0].id}/complete", headers=headers)
    assert response.status_code == 200

    earned = client.get("/achievements/me", headers=headers).json()
    assert any(badge["slug"] == "first-lesson" for badge in earned)

    # Repeated requests must not duplicate the award.
    client.get("/achievements/me", headers=headers)
    assert (
        db_session.query(UserBadge)
        .filter(UserBadge.user_id == user.id)
        .count()
        == 1
    )
