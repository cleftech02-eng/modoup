"""The flexible lesson engine: activities, quizzes, exercises and projects.

Access rules, XP and completion all go through the structures that already
existed before this feature, so these tests also guard those contracts.
"""

from model import (
    ContentProgress,
    Exercise,
    ExerciseSubmission,
    LearningTrack,
    Lesson,
    LessonContent,
    LessonCompletion,
    Project,
    Quiz,
    QuizAttempt,
    QuizOption,
    QuizQuestion,
    Realm,
    TrackModule,
    XpTransaction,
)


def _realm(db_session, **kwargs):
    realm = Realm(
        name=kwargs.pop("name", "Frontend"),
        slug=kwargs.pop("slug", "frontend"),
        description=kwargs.pop("description", "test realm"),
        order_index=kwargs.pop("order_index", 1),
        **kwargs,
    )
    db_session.add(realm)
    db_session.flush()
    return realm


def _lesson(db_session, realm, order=1, **kwargs):
    lesson = Lesson(
        title=kwargs.pop("title", f"Lesson {order}"),
        description=kwargs.pop("description", f"about {order}"),
        content=kwargs.pop("content", f"body for lesson {order}"),
        order_index=order,
        realm_id=realm.id,
        **kwargs,
    )
    db_session.add(lesson)
    db_session.flush()
    return lesson


def _content(db_session, lesson, content_type, order, **kwargs):
    content = LessonContent(
        lesson_id=lesson.id,
        content_type=content_type,
        order_index=order,
        **kwargs,
    )
    db_session.add(content)
    db_session.flush()
    return content


def _quiz(db_session, lesson, options_mark_correct=True, **kwargs):
    """A two-question quiz. The first option of each question is correct."""
    quiz = Quiz(
        lesson_id=lesson.id,
        title=kwargs.pop("title", "Checkpoint"),
        passing_score=kwargs.pop("passing_score", 70),
        xp_reward=kwargs.pop("xp_reward", 10),
        **kwargs,
    )
    db_session.add(quiz)
    db_session.flush()

    questions = []

    for index in (1, 2):
        question = QuizQuestion(
            quiz_id=quiz.id,
            prompt=f"Question {index}",
            order_index=index,
            points=1,
        )
        db_session.add(question)
        db_session.flush()

        if options_mark_correct:
            correct = QuizOption(
                question_id=question.id,
                text="correct",
                is_correct=True,
                order_index=1,
            )
        else:
            correct = QuizOption(
                question_id=question.id,
                text="correct",
                is_correct=True,
                order_index=2,
            )
        wrong = QuizOption(
            question_id=question.id,
            text="wrong",
            is_correct=False,
            order_index=2 if options_mark_correct else 1,
        )
        db_session.add_all([correct, wrong])
        db_session.flush()
        questions.append((question, correct, wrong))

    return quiz, questions


def _exercise(db_session, lesson, **kwargs):
    exercise = Exercise(
        lesson_id=lesson.id,
        title=kwargs.pop("title", "Practice"),
        instructions=kwargs.pop("instructions", "Do the thing"),
        max_score=100,
        xp_reward=kwargs.pop("xp_reward", 10),
        **kwargs,
    )
    db_session.add(exercise)
    db_session.flush()
    return exercise


def _track(db_session, realm, **kwargs):
    track = LearningTrack(
        name=kwargs.pop("name", "Front-End Development"),
        slug=kwargs.pop("slug", "front-end-development"),
        description=kwargs.pop("description", "track"),
        order_index=kwargs.pop("order_index", 1),
        xp_reward=kwargs.pop("xp_reward", 500),
        realm_id=realm.id,
        **kwargs,
    )
    db_session.add(track)
    db_session.flush()
    return track


def _module(db_session, track, order=1, **kwargs):
    module = TrackModule(
        track_id=track.id,
        title=kwargs.pop("title", f"Module {order}"),
        order_index=order,
        **kwargs,
    )
    db_session.add(module)
    db_session.flush()
    return module


def _answers(questions, correct=True):
    return {
        "answers": [
            {
                "question_id": question.id,
                "option_ids": [good.id if correct else bad.id],
            }
            for question, good, bad in questions
        ]
    }







def test_lesson_detail_returns_typed_activities_in_configured_order(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="detail@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)

    _content(db_session, lesson, "code", 3, language="python", code="print(1)")
    _content(db_session, lesson, "text", 1, body="Read this first")
    _content(db_session, lesson, "video", 2, video_url="https://v.test/a.mp4")
    db_session.commit()

    response = client.get(f"/lessons/{lesson.id}", headers=auth_headers(user))

    assert response.status_code == 200
    body = response.json()


    assert [activity["type"] for activity in body["activities"]] == [
        "text",
        "video",
        "code",
    ]
    assert body["activities"][0]["content"] == "Read this first"
    assert body["activities"][1]["video_url"] == "https://v.test/a.mp4"
    assert body["activities"][2]["code"] == "print(1)"
    assert body["state"] == "available"
    assert body["completed"] is False
    assert body["requirements"]["can_complete"] is True


def test_a_lesson_without_blocks_still_shows_its_body(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="detail-legacy@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1, content="old style body")
    db_session.commit()

    body = client.get(
        f"/lessons/{lesson.id}", headers=auth_headers(user)
    ).json()

    assert len(body["activities"]) == 1
    assert body["activities"][0]["type"] == "text"
    assert body["activities"][0]["content"] == "old style body"


def test_locked_and_unpublished_lessons_are_refused(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="detail-locked@example.com")
    realm = _realm(db_session)
    _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    hidden = _lesson(db_session, realm, 3, is_published=False)
    db_session.commit()

    headers = auth_headers(user)

    assert client.get(f"/lessons/{second.id}", headers=headers).status_code == 403
    assert (
        client.get(f"/lessons/{second.id}/quiz", headers=headers).status_code
        == 403
    )
    assert (
        client.get(f"/lessons/{second.id}/progress", headers=headers).status_code
        == 403
    )
    assert client.get(f"/lessons/{hidden.id}", headers=headers).status_code == 404







def test_quiz_retrieval_never_exposes_the_answer_key(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="quiz-key@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    quiz, _ = _quiz(db_session, lesson)
    db_session.commit()

    response = client.get(
        f"/lessons/{lesson.id}/quiz", headers=auth_headers(user)
    )

    assert response.status_code == 200
    body = response.json()

    assert body["id"] == quiz.id
    assert body["question_count"] == 2
    assert "is_correct" not in response.text

    for question in body["questions"]:
        for option in question["options"]:
            assert set(option) == {"id", "text", "order_index"}


def test_quiz_is_graded_on_the_server_and_pays_xp_once(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="quiz-pass@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    quiz, questions = _quiz(db_session, lesson, xp_reward=10)
    db_session.commit()

    headers = auth_headers(user)
    payload = _answers(questions)

    passed = client.post(
        f"/lessons/{lesson.id}/quiz/submit", json=payload, headers=headers
    )

    assert passed.status_code == 200
    body = passed.json()
    assert body["score"] == 2
    assert body["max_score"] == 2
    assert body["percentage"] == 100
    assert body["passed"] is True
    assert body["xp_awarded"] == 10

    db_session.refresh(user)
    assert user.xp == 10
    assert db_session.query(QuizAttempt).filter_by(user_id=user.id).count() == 1


    retake = client.post(
        f"/lessons/{lesson.id}/quiz/submit", json=payload, headers=headers
    ).json()

    assert retake["passed"] is True
    assert retake["xp_awarded"] == 0

    db_session.refresh(user)
    assert user.xp == 10
    assert db_session.query(QuizAttempt).filter_by(user_id=user.id).count() == 2
    assert (
        db_session.query(XpTransaction)
        .filter_by(user_id=user.id, source_type="quiz", source_id=quiz.id)
        .count()
        == 1
    )


def test_a_failing_quiz_attempt_is_recorded_without_xp(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="quiz-fail@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    quiz, questions = _quiz(db_session, lesson)
    db_session.commit()

    response = client.post(
        f"/lessons/{lesson.id}/quiz/submit",
        json=_answers(questions, correct=False),
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    body = response.json()

    assert body["score"] == 0
    assert body["percentage"] == 0
    assert body["passed"] is False
    assert body["xp_awarded"] == 0

    attempt = db_session.query(QuizAttempt).filter_by(user_id=user.id).one()
    assert attempt.passed is False
    assert attempt.score == 0

    db_session.refresh(user)
    assert user.xp == 0


def test_answers_from_another_quiz_are_rejected(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="quiz-foreign@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    _quiz(db_session, first)
    _, other_questions = _quiz(db_session, second)
    db_session.commit()


    other_question = other_questions[0][0]

    response = client.post(
        f"/lessons/{first.id}/quiz/submit",
        json={
            "answers": [
                {"question_id": other_question.id, "option_ids": []},
            ]
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 400
    assert db_session.query(QuizAttempt).count() == 0







def test_exercise_submission_is_stored_and_paid_once(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exercise@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    exercise = _exercise(db_session, lesson, xp_reward=10)
    db_session.commit()

    headers = auth_headers(user)

    first = client.post(
        f"/lessons/{lesson.id}/exercises/{exercise.id}/submit",
        json={"content": "my answer"},
        headers=headers,
    )

    assert first.status_code == 200
    body = first.json()
    assert body["exercise_id"] == exercise.id
    assert body["content"] == "my answer"
    assert body["xp_awarded"] == 10

    second = client.post(
        f"/lessons/{lesson.id}/exercises/{exercise.id}/submit",
        json={"content": "a better answer"},
        headers=headers,
    )

    assert second.status_code == 200
    assert second.json()["xp_awarded"] == 0


    assert (
        db_session.query(ExerciseSubmission)
        .filter_by(user_id=user.id, exercise_id=exercise.id)
        .count()
        == 2
    )
    db_session.refresh(user)
    assert user.xp == 10


def test_an_exercise_from_another_lesson_cannot_be_submitted(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="exercise-foreign@example.com")
    realm = _realm(db_session)
    first = _lesson(db_session, realm, 1)
    second = _lesson(db_session, realm, 2)
    foreign = _exercise(db_session, second)
    db_session.commit()

    response = client.post(
        f"/lessons/{first.id}/exercises/{foreign.id}/submit",
        json={"content": "sneaky"},
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert db_session.query(ExerciseSubmission).count() == 0


def test_project_submission_is_stored_and_paid_once(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="project@example.com")
    realm = _realm(db_session)
    track = _track(db_session, realm)
    project = Project(
        track_id=track.id,
        title="Capstone",
        is_final=True,
        xp_reward=200,
        order_index=1,
    )
    db_session.add(project)
    db_session.commit()

    headers = auth_headers(user)

    first = client.post(
        f"/projects/{project.id}/submit",
        json={"content": "notes", "repository_url": "https://git.test/x"},
        headers=headers,
    )

    assert first.status_code == 200
    assert first.json()["xp_awarded"] == 200

    second = client.post(
        f"/projects/{project.id}/submit",
        json={"content": "notes again"},
        headers=headers,
    )

    assert second.status_code == 200
    assert second.json()["xp_awarded"] == 0

    db_session.refresh(user)
    assert user.xp == 200

    detail = client.get(f"/projects/{project.id}", headers=headers).json()
    assert detail["submitted"] is True
    assert detail["title"] == "Capstone"







def test_content_progress_moves_forward_only(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="progress@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    content = _content(db_session, lesson, "video", 1, video_url="https://v.test/a.mp4")
    db_session.commit()

    headers = auth_headers(user)
    url = f"/lessons/{lesson.id}/activities/{content.id}/progress"

    viewed = client.post(
        url, json={"status": "viewed", "progress_seconds": 30}, headers=headers
    )
    assert viewed.status_code == 200
    assert viewed.json()["status"] == "viewed"

    completed = client.post(
        url, json={"status": "completed", "progress_seconds": 90}, headers=headers
    )
    assert completed.json()["status"] == "completed"
    assert completed.json()["progress_seconds"] == 90


    late = client.post(
        url, json={"status": "viewed", "progress_seconds": 5}, headers=headers
    )
    assert late.json()["status"] == "completed"
    assert late.json()["progress_seconds"] == 90

    assert (
        db_session.query(ContentProgress)
        .filter_by(user_id=user.id, content_id=content.id)
        .count()
        == 1
    )


def test_watching_a_video_never_completes_a_lesson(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="progress-video@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    content = _content(db_session, lesson, "video", 1)
    _quiz(db_session, lesson)
    _exercise(db_session, lesson)
    db_session.commit()

    headers = auth_headers(user)

    client.post(
        f"/lessons/{lesson.id}/activities/{content.id}/progress",
        json={"status": "completed"},
        headers=headers,
    )

    response = client.post(
        f"/lessons/{lesson.id}/complete", headers=headers
    )

    assert response.status_code == 400
    assert db_session.query(LessonCompletion).count() == 0


def test_lesson_completion_needs_the_quiz_and_every_exercise(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="requirements@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1, xp_reward=20)
    _, questions = _quiz(db_session, lesson)
    exercise = _exercise(db_session, lesson, xp_reward=0)
    db_session.commit()

    headers = auth_headers(user)
    complete_url = f"/lessons/{lesson.id}/complete"

    blocked = client.post(complete_url, headers=headers)

    assert blocked.status_code == 400
    missing = blocked.json()["detail"]["missing"]
    assert "quiz" in missing
    assert any(item.startswith("exercise:") for item in missing)


    attempt = client.post(
        f"/lessons/{lesson.id}/quiz/submit",
        json=_answers(questions),
        headers=headers,
    )
    assert attempt.status_code == 200, attempt.text
    assert attempt.json()["xp_awarded"] == 10, attempt.text

    still_blocked = client.post(complete_url, headers=headers)
    assert still_blocked.status_code == 400
    assert "quiz" not in still_blocked.json()["detail"]["missing"]

    submitted = client.post(
        f"/lessons/{lesson.id}/exercises/{exercise.id}/submit",
        json={"content": "done"},
        headers=headers,
    )
    assert submitted.status_code == 200, submitted.text

    allowed = client.post(complete_url, headers=headers)

    assert allowed.status_code == 200
    assert allowed.json()["completed_lessons"] == 1
    assert db_session.query(LessonCompletion).filter_by(user_id=user.id).count() == 1


    db_session.refresh(user)
    assert user.xp == 20 + 10


def test_a_lesson_can_opt_out_of_its_requirements(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="requirements-off@example.com")
    realm = _realm(db_session)
    lesson = _lesson(
        db_session,
        realm,
        1,
        require_quiz_pass=False,
        require_exercise_submission=False,
    )
    _quiz(db_session, lesson)
    _exercise(db_session, lesson)
    db_session.commit()

    response = client.post(
        f"/lessons/{lesson.id}/complete", headers=auth_headers(user)
    )

    assert response.status_code == 200


def test_lesson_progress_reports_content_quizzes_and_exercises(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="lesson-progress@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    content = _content(db_session, lesson, "text", 1, body="read me")
    quiz, questions = _quiz(db_session, lesson)
    exercise = _exercise(db_session, lesson)
    db_session.commit()

    headers = auth_headers(user)

    client.post(
        f"/lessons/{lesson.id}/activities/{content.id}/progress",
        json={"status": "completed"},
        headers=headers,
    )
    client.post(
        f"/lessons/{lesson.id}/quiz/submit",
        json=_answers(questions),
        headers=headers,
    )
    client.post(
        f"/lessons/{lesson.id}/exercises/{exercise.id}/submit",
        json={"content": "submitted"},
        headers=headers,
    )

    body = client.get(
        f"/lessons/{lesson.id}/progress", headers=headers
    ).json()

    assert body["lesson_id"] == lesson.id
    assert body["completed_content_ids"] == [content.id]
    assert body["quizzes"][0]["passed"] is True
    assert body["quizzes"][0]["attempts"] == 1
    assert body["exercises"][0]["submitted"] is True
    assert body["requirements"]["can_complete"] is True







def test_tracks_are_listed_with_progress_and_detail(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="track@example.com")
    realm = _realm(db_session)
    track = _track(db_session, realm)
    first_module = _module(db_session, track, 1, title="HTML")
    second_module = _module(db_session, track, 2, title="CSS")

    html_one = _lesson(db_session, realm, 1, module_id=first_module.id, title="HTML 1")
    _lesson(db_session, realm, 2, module_id=first_module.id, title="HTML 2")
    _lesson(db_session, realm, 3, module_id=second_module.id, title="CSS 1")
    project = Project(
        track_id=track.id,
        module_id=first_module.id,
        title="Profile",
        xp_reward=50,
        order_index=1,
    )
    db_session.add(project)
    db_session.commit()

    headers = auth_headers(user)

    listing = client.get("/learning-tracks", headers=headers)
    assert listing.status_code == 200
    summary = listing.json()[0]
    assert summary["slug"] == "front-end-development"
    assert summary["module_count"] == 2
    assert summary["lesson_count"] == 3
    assert summary["completed_lessons"] == 0

    detail = client.get(f"/learning-tracks/{track.id}", headers=headers)
    assert detail.status_code == 200
    body = detail.json()

    assert [module["title"] for module in body["modules"]] == ["HTML", "CSS"]

    assert body["modules"][0]["lessons"][0]["state"] == "available"
    assert body["modules"][0]["lessons"][1]["locked"] is True
    assert body["modules"][0]["projects"][0]["title"] == "Profile"

    client.post(f"/lessons/{html_one.id}/complete", headers=headers)

    progress = client.get(
        f"/learning-tracks/{track.id}/progress", headers=headers
    ).json()

    assert progress["completed_lessons"] == 1
    assert progress["total_lessons"] == 3
    assert progress["progress_percent"] == 33
    assert progress["modules"][0]["completed_lessons"] == 1
    assert progress["total_projects"] == 1
    assert progress["completed_projects"] == 0


def test_an_unknown_track_is_a_404(client, db_session, make_user, auth_headers):
    user = make_user(email="track-missing@example.com")
    db_session.commit()

    response = client.get("/learning-tracks/999999", headers=auth_headers(user))

    assert response.status_code == 404







def test_the_existing_lesson_list_contract_still_holds(
    client, db_session, make_user, auth_headers
):
    user = make_user(email="contract@example.com")
    realm = _realm(db_session)
    lesson = _lesson(db_session, realm, 1)
    user.current_realm_id = realm.id
    db_session.commit()

    body = client.get("/lessons", headers=auth_headers(user)).json()

    assert len(body) == 1
    assert set(body[0]) == {
        "id",
        "title",
        "content",
        "technology",
        "difficulty",
        "order_index",
        "completed",
        "state",
        "locked",
    }
    assert body[0]["content"] == lesson.content
