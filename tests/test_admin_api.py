"""Administrator API: content CRUD, assessment review, students and statistics.

These routes are authoring tools, so the tests exercise the full lifecycle —
create, read, update, delete — and the failure modes that matter: partial
updates, duplicate keys, unknown ids and student access.
"""

from model import (
    AchievementBadge,
    Exercise,
    LearningTrack,
    Lesson,
    LessonCompletion,
    LessonContent,
    Project,
    Quiz,
    QuizAttempt,
    QuizOption,
    QuizQuestion,
    Realm,
    TrackModule,
    UserBadge,
)


def _world(db):
    realm = Realm(
        name="Frontend Development",
        slug="frontend-development",
        description="realm",
        order_index=1,
    )
    db.add(realm)
    db.flush()

    track = LearningTrack(
        name="Frontend Development",
        slug="frontend",
        description="track",
        order_index=1,
        realm_id=realm.id,
    )
    db.add(track)
    db.flush()

    module = TrackModule(track_id=track.id, title="Phase 1", order_index=1)
    db.add(module)
    db.flush()

    lesson = Lesson(
        title="Lesson 1",
        content="body",
        order_index=1,
        realm_id=realm.id,
        module_id=module.id,
    )
    db.add(lesson)
    db.commit()

    return realm, track, module, lesson


def _admin(make_user, auth_headers, email="admin@example.com"):
    user = make_user(email=email, is_admin=True)
    return user, auth_headers(user)


def _quiz(client, headers, lesson_id):
    response = client.post(
        f"/admin/lessons/{lesson_id}/quizzes",
        json={"title": "Lesson quiz"},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def _question(client, headers, quiz_id, order=1, options=2):
    payload = {
        "prompt": f"Question {order}",
        "order_index": order,
        "explanation": "because",
        "options": [
            {
                "text": f"Option {index}",
                "is_correct": index == 1,
                "order_index": index,
            }
            for index in range(1, options + 1)
        ],
    }
    response = client.post(
        f"/admin/quizzes/{quiz_id}/questions", json=payload, headers=headers
    )
    assert response.status_code == 201, response.text
    return response.json()





def test_quiz_read_update_and_delete(
    client, db_session, make_user, auth_headers
):
    _, _, module, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    quiz = _quiz(client, headers, lesson.id)

    detail = client.get(f"/admin/quizzes/{quiz['id']}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["question_count"] == 0

    updated = client.patch(
        f"/admin/quizzes/{quiz['id']}",
        json={"title": "Renamed quiz", "passing_score": 80, "xp_reward": 15},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Renamed quiz"
    assert updated.json()["passing_score"] == 80

    exam = client.post(
        f"/admin/modules/{module.id}/exam",
        json={"title": "Phase exam", "xp_reward": 50},
        headers=headers,
    ).json()


    weakened = client.patch(
        f"/admin/quizzes/{exam['id']}",
        json={"passing_score": 50},
        headers=headers,
    )
    assert weakened.status_code == 400

    strengthened = client.patch(
        f"/admin/quizzes/{exam['id']}",
        json={"passing_score": 80},
        headers=headers,
    )
    assert strengthened.status_code == 200
    assert strengthened.json()["passing_score"] == 80

    assert client.delete(
        f"/admin/quizzes/{quiz['id']}", headers=headers
    ).status_code == 204
    assert client.get(
        f"/admin/quizzes/{quiz['id']}", headers=headers
    ).status_code == 404


def test_question_and_option_lifecycle(
    client, db_session, make_user, auth_headers
):
    _, _, _, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)
    quiz = _quiz(client, headers, lesson.id)

    question = _question(client, headers, quiz["id"])
    assert len(question["options"]) == 2


    renamed = client.patch(
        f"/admin/questions/{question['id']}",
        json={"prompt": "What is HTML?"},
        headers=headers,
    )
    assert renamed.status_code == 200
    assert renamed.json()["prompt"] == "What is HTML?"
    assert len(renamed.json()["options"]) == 2


    replaced = client.patch(
        f"/admin/questions/{question['id']}",
        json={
            "options": [
                {"text": "A markup language", "is_correct": True, "order_index": 1},
                {"text": "A database", "is_correct": False, "order_index": 2},
                {"text": "A browser", "is_correct": False, "order_index": 3},
            ]
        },
        headers=headers,
    )
    assert replaced.status_code == 200
    assert [option["text"] for option in replaced.json()["options"]] == [
        "A markup language",
        "A database",
        "A browser",
    ]

    added = client.post(
        f"/admin/questions/{question['id']}/options",
        json={"text": "A stylesheet", "is_correct": False, "order_index": 4},
        headers=headers,
    )
    assert added.status_code == 201
    option_id = added.json()["id"]


    text_only = client.patch(
        f"/admin/options/{option_id}",
        json={"text": "A CSS file"},
        headers=headers,
    )
    assert text_only.status_code == 200
    assert text_only.json()["text"] == "A CSS file"
    assert text_only.json()["is_correct"] is False

    flipped = client.patch(
        f"/admin/options/{option_id}",
        json={"is_correct": True},
        headers=headers,
    )
    assert flipped.json()["is_correct"] is True
    assert flipped.json()["text"] == "A CSS file"

    assert client.delete(
        f"/admin/options/{option_id}", headers=headers
    ).status_code == 204
    assert client.delete(
        f"/admin/questions/{question['id']}", headers=headers
    ).status_code == 204

    assert client.get(
        f"/admin/quizzes/{quiz['id']}", headers=headers
    ).json()["question_count"] == 0


def test_duplicate_orders_and_slugs_are_conflicts_not_crashes(
    client, db_session, make_user, auth_headers
):
    realm, track, module, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)
    quiz = _quiz(client, headers, lesson.id)

    _question(client, headers, quiz["id"], order=1)

    duplicate_question = client.post(
        f"/admin/quizzes/{quiz['id']}/questions",
        json={"prompt": "Same order", "order_index": 1},
        headers=headers,
    )
    assert duplicate_question.status_code == 409

    duplicate_module = client.post(
        f"/admin/tracks/{track.id}/modules",
        json={"title": "Another phase", "order_index": 1},
        headers=headers,
    )
    assert duplicate_module.status_code == 409

    duplicate_lesson = client.post(
        f"/admin/modules/{module.id}/lessons",
        json={"title": "Clash", "content": "body", "order_index": 1},
        headers=headers,
    )
    assert duplicate_lesson.status_code == 409

    client.post(
        f"/admin/lessons/{lesson.id}/contents",
        json={"content_type": "text", "order_index": 1, "body": "one"},
        headers=headers,
    )
    duplicate_content = client.post(
        f"/admin/lessons/{lesson.id}/contents",
        json={"content_type": "text", "order_index": 1, "body": "two"},
        headers=headers,
    )
    assert duplicate_content.status_code == 409

    duplicate_track = client.post(
        "/admin/tracks",
        json={"name": "Copy", "slug": "frontend", "order_index": 5},
        headers=headers,
    )
    assert duplicate_track.status_code == 409

    duplicate_badge = client.post(
        "/admin/badges",
        json={
            "slug": "first-lesson",
            "name": "First",
            "description": "first",
            "criteria": {"type": "lessons_completed", "count": 1},
        },
        headers=headers,
    )
    assert duplicate_badge.status_code == 201

    again = client.post(
        "/admin/badges",
        json={
            "slug": "first-lesson",
            "name": "First again",
            "description": "first",
            "criteria": {"type": "lessons_completed", "count": 1},
        },
        headers=headers,
    )
    assert again.status_code == 409





def test_exercise_crud(client, db_session, make_user, auth_headers):
    _, _, _, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    created = client.post(
        f"/admin/lessons/{lesson.id}/exercises",
        json={
            "title": "Practice",
            "instructions": "Do the thing",
            "language": "html",
            "expected_output": "A page",
            "evaluation_criteria": ["Valid markup"],
            "order_index": 1,
        },
        headers=headers,
    )
    assert created.status_code == 201, created.text
    exercise_id = created.json()["id"]

    listed = client.get(
        f"/admin/exercises?lesson_id={lesson.id}", headers=headers
    ).json()
    assert [item["id"] for item in listed] == [exercise_id]

    updated = client.patch(
        f"/admin/exercises/{exercise_id}",
        json={"title": "Practice refined", "xp_reward": 25},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Practice refined"
    assert updated.json()["xp_reward"] == 25
    assert updated.json()["instructions"] == "Do the thing"

    assert client.delete(
        f"/admin/exercises/{exercise_id}", headers=headers
    ).status_code == 204
    assert client.get("/admin/exercises", headers=headers).json() == []





def test_project_crud(client, db_session, make_user, auth_headers):
    _, track, module, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    created = client.post(
        "/admin/projects",
        json={
            "title": "Phase project",
            "description": "build it",
            "track_id": track.id,
            "module_id": module.id,
            "lesson_id": lesson.id,
            "requirements": ["Semantic HTML"],
            "xp_reward": 100,
        },
        headers=headers,
    )
    assert created.status_code == 201, created.text
    project_id = created.json()["id"]

    listed = client.get(
        f"/admin/projects?track_id={track.id}", headers=headers
    ).json()
    assert [item["title"] for item in listed] == ["Phase project"]

    updated = client.patch(
        f"/admin/projects/{project_id}",
        json={"title": "Phase project v2", "is_final": True},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Phase project v2"
    assert updated.json()["is_final"] is True
    assert updated.json()["requirements"] == ["Semantic HTML"]

    assert client.delete(
        f"/admin/projects/{project_id}", headers=headers
    ).status_code == 204
    assert client.get(
        f"/admin/projects?track_id={track.id}", headers=headers
    ).json() == []





def test_badge_crud_and_validation(client, db_session, make_user, auth_headers):
    _, _, _, _ = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    created = client.post(
        "/admin/badges",
        json={
            "slug": "css-starter",
            "name": "CSS Starter",
            "description": "Finish your first CSS lesson.",
            "icon": "palette",
            "category": "phase",
            "criteria": {"type": "module_lessons", "module_order": 2},
            "order_index": 1,
        },
        headers=headers,
    )
    assert created.status_code == 201, created.text

    listed = client.get("/admin/badges", headers=headers).json()
    assert "css-starter" in [badge["slug"] for badge in listed]

    updated = client.patch(
        f"/admin/badges/{created.json()['id']}",
        json={
            "name": "CSS Starter Plus",
            "criteria": {"type": "module_exam", "module_order": 2},
        },
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "CSS Starter Plus"
    assert updated.json()["criteria"] == {"type": "module_exam", "module_order": 2}

    invalid_category = client.post(
        "/admin/badges",
        json={
            "slug": "bad-category",
            "name": "Nope",
            "description": "nope",
            "category": "certificate",
            "criteria": {"type": "lessons_completed", "count": 1},
        },
        headers=headers,
    )
    assert invalid_category.status_code == 422

    assert client.delete(
        f"/admin/badges/{created.json()['id']}", headers=headers
    ).status_code == 204
    assert "css-starter" not in [
        badge["slug"] for badge in client.get("/admin/badges", headers=headers).json()
    ]





def _minimal_exam(client, headers, module_id):
    exam = client.post(
        f"/admin/modules/{module_id}/exam",
        json={"title": "Phase 1 Examination", "xp_reward": 50},
        headers=headers,
    )
    assert exam.status_code == 201, exam.text
    exam_id = exam.json()["id"]

    question = client.post(
        f"/admin/quizzes/{exam_id}/questions",
        json={
            "prompt": "Is HTML a markup language?",
            "order_index": 1,
            "options": [
                {"text": "Yes", "is_correct": True, "order_index": 1},
                {"text": "No", "is_correct": False, "order_index": 2},
            ],
        },
        headers=headers,
    ).json()

    return exam_id, question


def test_admin_students_progress_and_stats(
    client, db_session, make_user, auth_headers
):
    _, track, module, lesson = _world(db_session)
    admin, admin_headers = _admin(make_user, auth_headers)
    student = make_user(email="pupil@example.com")

    client.post(
        "/admin/badges",
        json={
            "slug": "first-lesson",
            "name": "First Lesson Completed",
            "description": "Finish your first lesson.",
            "category": "lesson",
            "criteria": {
                "type": "lessons_completed",
                "count": 1,
                "track_slug": "frontend",
            },
        },
        headers=admin_headers,
    )

    exam_id, question = _minimal_exam(client, admin_headers, module.id)


    assert client.post(
        f"/lessons/{lesson.id}/complete", headers=auth_headers(student)
    ).status_code == 200
    client.post(
        f"/phases/{module.id}/exam/submit",
        json={"answers": [{"question_id": question["id"], "option_ids": []}]},
        headers=auth_headers(student),
    )

    students = client.get("/admin/students", headers=admin_headers).json()
    row = next(item for item in students if item["id"] == student.id)

    assert row["completed_lessons"] == 1
    assert row["badges"] == 1
    assert row["xp_events"] == 1

    progress = client.get(
        f"/admin/students/{student.id}/progress", headers=admin_headers
    ).json()

    assert progress["user_id"] == student.id
    assert [item["lesson_id"] for item in progress["completed_lessons"]] == [lesson.id]
    assert progress["badges"][0]["slug"] == "first-lesson"
    assert progress["quiz_attempts"][0]["quiz_id"] == exam_id
    assert progress["quiz_attempts"][0]["passed"] is False
    assert progress["project_submissions"] == []

    stats = client.get("/admin/stats", headers=admin_headers).json()
    assert stats["tracks"] >= 1
    assert stats["modules"] >= 1
    assert stats["lessons"] >= 1
    assert stats["published_lessons"] >= 1
    assert stats["students"] >= 2
    assert stats["lesson_completions"] >= 1
    assert stats["quiz_attempts"] >= 1
    assert stats["badges_awarded"] >= 1


def test_admin_can_review_exam_attempts(
    client, db_session, make_user, auth_headers
):
    _, _, module, lesson = _world(db_session)
    admin, admin_headers = _admin(make_user, auth_headers)
    student = make_user(email="sitter@example.com")

    exam_id, question = _minimal_exam(client, admin_headers, module.id)
    db_session.add(LessonCompletion(user_id=student.id, lesson_id=lesson.id))
    db_session.commit()

    client.post(
        f"/phases/{module.id}/exam/submit",
        json={
            "answers": [
                {"question_id": question["id"], "option_ids": [question["options"][0]["id"]]}
            ]
        },
        headers=auth_headers(student),
    )

    attempts = client.get(
        f"/admin/quizzes/{exam_id}/attempts", headers=admin_headers
    ).json()

    assert len(attempts) == 1
    assert attempts[0]["user_id"] == student.id
    assert attempts[0]["passed"] is True
    assert attempts[0]["percentage"] == 100





def test_deleting_a_lesson_removes_its_content(
    client, db_session, make_user, auth_headers
):
    _, _, _, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    content = client.post(
        f"/admin/lessons/{lesson.id}/contents",
        json={"content_type": "text", "order_index": 1, "body": "hello"},
        headers=headers,
    ).json()

    assert client.delete(
        f"/admin/lessons/{lesson.id}", headers=headers
    ).status_code == 204
    assert db_session.get(LessonContent, content["id"]) is None


def test_deleting_a_module_detaches_its_lessons(
    client, db_session, make_user, auth_headers
):
    _, _, module, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    assert client.delete(
        f"/admin/modules/{module.id}", headers=headers
    ).status_code == 204

    db_session.expire_all()
    surviving = db_session.get(Lesson, lesson.id)
    assert surviving is not None
    assert surviving.module_id is None


def test_deleting_a_track_removes_modules_and_projects(
    client, db_session, make_user, auth_headers
):
    _, track, module, lesson = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    project = client.post(
        "/admin/projects",
        json={"title": "Capstone", "track_id": track.id, "module_id": module.id},
        headers=headers,
    ).json()

    assert client.delete(
        f"/admin/tracks/{track.id}", headers=headers
    ).status_code == 204

    db_session.expire_all()
    assert db_session.get(TrackModule, module.id) is None
    assert db_session.get(Project, project["id"]) is None
    assert db_session.get(LearningTrack, track.id) is None





def test_students_cannot_use_authoring_routes(
    client, db_session, make_user, auth_headers
):
    _, _, _, lesson = _world(db_session)
    admin, admin_headers = _admin(make_user, auth_headers)
    student = make_user(email="learner@example.com")

    exercise = client.post(
        f"/admin/lessons/{lesson.id}/exercises",
        json={"title": "Practice", "instructions": "Do it"},
        headers=admin_headers,
    ).json()

    forbidden = client.patch(
        f"/admin/exercises/{exercise['id']}",
        json={"title": "Hijacked"},
        headers=auth_headers(student),
    )
    assert forbidden.status_code == 403

    assert client.patch(
        f"/admin/exercises/{exercise['id']}",
        json={"title": "Hijacked"},
    ).status_code == 401


def test_unknown_ids_are_not_found(client, db_session, make_user, auth_headers):
    _, _, _, _ = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    checks = [
        client.patch("/admin/exercises/999999", json={"title": "x"}, headers=headers),
        client.patch("/admin/projects/999999", json={"title": "x"}, headers=headers),
        client.patch("/admin/badges/999999", json={"name": "x"}, headers=headers),
        client.patch("/admin/questions/999999", json={"prompt": "x"}, headers=headers),
        client.patch("/admin/options/999999", json={"text": "x"}, headers=headers),
        client.patch("/admin/quizzes/999999", json={"title": "x"}, headers=headers),
        client.get("/admin/students/999999/progress", headers=headers),
        client.delete("/admin/contents/999999", headers=headers),
    ]

    assert [response.status_code for response in checks] == [404] * len(checks)


def test_a_track_without_a_realm_cannot_receive_lessons(
    client, db_session, make_user, auth_headers
):
    _, _, _, _ = _world(db_session)
    admin, headers = _admin(make_user, auth_headers)

    track = client.post(
        "/admin/tracks",
        json={"name": "Realmless", "slug": "realmless", "order_index": 7},
        headers=headers,
    ).json()

    module = client.post(
        f"/admin/tracks/{track['id']}/modules",
        json={"title": "Module", "order_index": 1},
        headers=headers,
    ).json()

    response = client.post(
        f"/admin/modules/{module['id']}/lessons",
        json={"title": "Lesson", "content": "body", "order_index": 1},
        headers=headers,
    )

    assert response.status_code == 400
