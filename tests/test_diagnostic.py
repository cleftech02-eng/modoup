"""Diagnostic lesson-skipping endpoint (server-verified)."""

from model import (
    LearningTrack,
    Lesson,
    Quiz,
    QuizOption,
    QuizQuestion,
    Realm,
    TrackModule,
)


def _setup(db_session):
    realm = Realm(name="R", slug="r", description="d", order_index=1)
    db_session.add(realm)
    db_session.flush()
    track = LearningTrack(
        name="T", slug="t", description="d", order_index=1, realm_id=realm.id
    )
    db_session.add(track)
    db_session.flush()
    module = TrackModule(track_id=track.id, title="M", order_index=1)
    db_session.add(module)
    db_session.flush()
    lesson = Lesson(
        title="L1", content="body", order_index=1, realm_id=realm.id,
        module_id=module.id, is_published=True, is_required=True,
    )
    db_session.add(lesson)
    db_session.flush()
    quiz = Quiz(
        module_id=module.id, title="Diag", quiz_type="phase_exam",
        passing_score=70, xp_reward=5, is_published=True,
    )
    db_session.add(quiz)
    db_session.flush()
    q = QuizQuestion(quiz_id=quiz.id, prompt="Q1", order_index=1, points=1)
    db_session.add(q)
    db_session.flush()
    correct = QuizOption(question_id=q.id, text="yes", is_correct=True, order_index=1)
    wrong = QuizOption(question_id=q.id, text="no", is_correct=False, order_index=2)
    db_session.add_all([correct, wrong])
    db_session.flush()
    db_session.commit()
    return realm, module, lesson, quiz, q, correct, wrong


def test_diagnostic_pass_skips_lessons(client, db_session, make_user, auth_headers):
    realm, module, lesson, quiz, q, correct, wrong = _setup(db_session)
    user = make_user(email="diagpass@example.com")
    user.current_realm_id = realm.id
    db_session.commit()
    headers = auth_headers(user)

    resp = client.post(
        f"/phases/{module.id}/diagnostic",
        json={"answers": [{"question_id": q.id, "option_ids": [correct.id]}]},
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["passed"] is True
    assert lesson.id in body["skipped_lesson_ids"]

    # lesson is now completed
    from model import LessonCompletion
    assert db_session.query(LessonCompletion).filter_by(
        user_id=user.id, lesson_id=lesson.id
    ).count() == 1


def test_diagnostic_fail_returns_weak_objectives(client, db_session, make_user, auth_headers):
    realm, module, lesson, quiz, q, correct, wrong = _setup(db_session)
    user = make_user(email="diagfail@example.com")
    user.current_realm_id = realm.id
    db_session.commit()
    headers = auth_headers(user)

    resp = client.post(
        f"/phases/{module.id}/diagnostic",
        json={"answers": [{"question_id": q.id, "option_ids": [wrong.id]}]},
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["passed"] is False
    assert body["weak_objectives"] == ["Q1"]
    assert body["skipped_lesson_ids"] == []