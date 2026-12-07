from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from database import get_db
from model import (
    Activity,
    Lesson,
    LessonCompletion,
    LessonContent,
    LessonDraft,
    Realm,
    User,
)
from schemes.exercise import ExerciseSubmissionIn, ExerciseSubmissionOut
from schemes.learning import (
    ContentProgressIn,
    ContentProgressOut,
    LessonDetailOut,
    LessonDraftIn,
    LessonDraftOut,
    LessonProgressOut,
)
from schemes.lesson import CompleteOut, LessonOut
from schemes.quiz import QuizOut, QuizResultOut, QuizSubmitIn
from services import (
    badge_service,
    exercise_service,
    learning_service,
    quiz_service,
    skill_service,
)
from services.progress_service import award_xp, get_progress, refresh_player_stats
from services.realm_service import (
    COMPLETED,
    LOCKED,
    completed_lesson_ids,
    compute_node_states,
    ordered_lessons,
    realm_lock_reason,
)

router = APIRouter(prefix="/lessons", tags=["Lessons"])


def _node_states(db: Session, user_id: int, realm: Realm | None):
    """Every lesson in the realm, paired with its backend-decided state."""
    if realm is None:
        return []

    completed_ids = completed_lesson_ids(db, user_id)
    unlocked = realm_lock_reason(db, realm, completed_ids) is None

    return compute_node_states(
        ordered_lessons(db, realm.id),
        completed_ids,
        realm_unlocked=unlocked,
    )


@router.get("", response_model=list[LessonOut])
def list_lessons(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.current_realm_id is None:
        raise HTTPException(status_code=400, detail="Choose a realm first")

    realm = db.get(Realm, current_user.current_realm_id)

    if realm is None:
        raise HTTPException(status_code=404, detail="Realm not found")

    return [
        LessonOut(
            id=lesson.id,
            title=lesson.title,

            content=lesson.content if state != LOCKED else "",
            technology=lesson.technology,
            difficulty=lesson.difficulty,
            order_index=lesson.order_index,
            completed=state == COMPLETED,
            state=state,
            locked=state == LOCKED,
        )
        for lesson, state in _node_states(db, current_user.id, realm)
    ]


@router.post("/{lesson_id}/complete", response_model=CompleteOut)
def complete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    already = (
        db.query(LessonCompletion)
        .filter(
            LessonCompletion.user_id == current_user.id,
            LessonCompletion.lesson_id == lesson_id,
        )
        .first()
    )
    if already:
        raise HTTPException(status_code=400, detail="Lesson already completed")


    state = next(
        (
            node_state
            for node, node_state in _node_states(
                db,
                current_user.id,
                db.get(Realm, lesson.realm_id),
            )
            if node.id == lesson.id
        ),
        LOCKED,
    )
    if state == LOCKED:
        raise HTTPException(status_code=403, detail="Lesson is locked")





    requirements = learning_service.lesson_requirements(
        db, current_user.id, lesson
    )

    if not requirements["can_complete"]:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Lesson requirements not met",
                "missing": requirements["missing"],
            },
        )

    db.add(LessonCompletion(user_id=current_user.id, lesson_id=lesson_id))
    db.add(Activity(
        user_id=current_user.id,
        type="lesson_completed",
        message=f"{current_user.full_name} completed '{lesson.title}'",
    ))

    previous_level = current_user.level

    if lesson.xp_reward > 0:
        award_xp(
            db,
            user_id=current_user.id,
            amount=lesson.xp_reward,
            source_type="lesson",
            source_id=lesson.id,
        )
    refresh_player_stats(db, current_user.id)
    awarded_badges = badge_service.evaluate_and_award(db, current_user)
    # Keep the stored technology skills in step with the lesson just finished.
    skill_service.refresh_skills(db, current_user.id)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Lesson already completed")

    db.refresh(current_user)

    # Optional learning emails must never break lesson completion.
    try:
        from services import communication_service

        if current_user.notify_lesson_completion:
            communication_service.send_lesson_completed_email(
                current_user, lesson.title, lesson.xp_reward or 0
            )
        if awarded_badges:
            communication_service.send_achievement_emails(current_user, awarded_badges)
        if current_user.level and current_user.level > previous_level:
            communication_service.send_milestone_email(current_user, current_user.level)
    except Exception:  # noqa: BLE001
        pass

    progress = get_progress(db, current_user.id)
    return CompleteOut(message="Lesson completed!", **progress)


@router.get("/{lesson_id}", response_model=LessonDetailOut)
def lesson_detail(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    
    lesson, state = learning_service.lesson_access(db, current_user, lesson_id)
    requirements = learning_service.lesson_requirements(
        db, current_user.id, lesson
    )

    module = lesson.module

    return LessonDetailOut(
        id=lesson.id,
        title=lesson.title,
        description=lesson.description,
        content=lesson.content,
        order_index=lesson.order_index,
        xp_reward=lesson.xp_reward,
        estimated_minutes=lesson.estimated_minutes,
        state=state,
        locked=False,
        completed=state == COMPLETED,
        is_required=lesson.is_required,
        module=(
            {
                "id": module.id,
                "title": module.title,
                "order_index": module.order_index,
            }
            if module is not None
            else None
        ),
        activities=learning_service.serialize_activities(db, lesson),
        requirements=requirements,
    )


@router.get("/{lesson_id}/quiz", response_model=QuizOut)
def lesson_quiz(
    lesson_id: int,
    quiz_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Quiz questions and options. Correct answers are never included."""
    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)
    quiz = quiz_service.quiz_for_lesson(db, lesson.id, quiz_id)

    return quiz_service.serialize_quiz(quiz)


@router.post("/{lesson_id}/quiz/submit", response_model=QuizResultOut)
def submit_quiz(
    lesson_id: int,
    data: QuizSubmitIn,
    quiz_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Grade a quiz attempt on the server and record it for this student."""
    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)
    quiz = quiz_service.quiz_for_lesson(db, lesson.id, quiz_id)
    result = quiz_service.grade_quiz(db, current_user, quiz, data.answers)

    db.commit()

    return result


@router.get("/{lesson_id}/progress", response_model=LessonProgressOut)
def lesson_progress(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    lesson, state = learning_service.lesson_access(db, current_user, lesson_id)

    return learning_service.lesson_progress(db, current_user, lesson, state)


@router.post(
    "/{lesson_id}/activities/{content_id}/progress",
    response_model=ContentProgressOut,
)
def record_activity_progress(
    lesson_id: int,
    content_id: int,
    data: ContentProgressIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark one activity watched/read/completed and store watch progress."""
    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)

    content = (
        db.query(LessonContent)
        .filter(
            LessonContent.id == content_id,
            LessonContent.lesson_id == lesson.id,
            LessonContent.is_published.is_(True),
        )
        .first()
    )

    if content is None:
        raise HTTPException(status_code=404, detail="Activity not found")

    row = learning_service.record_content_progress(
        db,
        current_user,
        content,
        status=data.status,
        progress_seconds=data.progress_seconds,
    )

    db.commit()
    db.refresh(row)

    return row


@router.post(
    "/{lesson_id}/exercises/{exercise_id}/submit",
    response_model=ExerciseSubmissionOut,
)
def submit_exercise(
    lesson_id: int,
    exercise_id: int,
    data: ExerciseSubmissionIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    
    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)
    exercise = exercise_service.exercise_for_lesson(
        db, lesson.id, exercise_id
    )

    submission, xp_awarded = exercise_service.submit_exercise(
        db,
        current_user,
        exercise,
        content=data.content,
        repository_url=data.repository_url,
        language=data.language,
    )

    db.commit()
    db.refresh(submission)

    out = ExerciseSubmissionOut.model_validate(submission)
    out.xp_awarded = xp_awarded

    return out


@router.get("/{lesson_id}/draft", response_model=LessonDraftOut)
def get_lesson_draft(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    

    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)

    draft = (
        db.query(LessonDraft)
        .filter(
            LessonDraft.user_id == current_user.id,
            LessonDraft.lesson_id == lesson.id,
        )
        .first()
    )

    if draft is None:
        raise HTTPException(status_code=404, detail="No saved draft")

    return draft


@router.put("/{lesson_id}/draft", response_model=LessonDraftOut)
def save_lesson_draft(
    lesson_id: int,
    data: LessonDraftIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    
    lesson, _ = learning_service.lesson_access(db, current_user, lesson_id)

    draft = (
        db.query(LessonDraft)
        .filter(
            LessonDraft.user_id == current_user.id,
            LessonDraft.lesson_id == lesson.id,
        )
        .first()
    )

    if draft is not None and data.base_version is not None:
        if data.base_version < draft.version:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Draft conflict: server has a newer version",
                    "server_draft": LessonDraftOut.model_validate(draft).model_dump(
                        mode="json"
                    ),
                },
            )

    if draft is None:
        draft = LessonDraft(
            user_id=current_user.id,
            lesson_id=lesson.id,
            files=data.files,
            selected_tab=data.selected_tab,
            hints_used=data.hints_used,
        )
        db.add(draft)
    else:
        draft.files = data.files
        draft.selected_tab = data.selected_tab
        draft.hints_used = data.hints_used
        draft.version += 1

    db.commit()
    db.refresh(draft)

    return draft
