from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from database import get_db
from model import (
    Activity,
    Lesson,
    LessonCompletion,
    QuizAttempt,
    QuizAttemptAnswer,
    QuizOption,
    QuizQuestion,
    TrackModule,
    User,
)
from schemes.exam import (
    ExamAnswerResultOut,
    ExamAttemptOut,
    ExamAvailabilityOut,
    ExamResultOut,
    PhaseStatusOut,
)
from schemes.learning import CourseMasteryOut, DiagnosticResultOut
from schemes.quiz import QuizOut, QuizSubmitIn
from services import badge_service, phase_service, quiz_service, track_service

router = APIRouter(prefix="/phases", tags=["Phase Examinations"])
track_router = APIRouter(prefix="/learning-tracks", tags=["Phase Examinations"])


def _module_or_404(db: Session, module_id: int) -> TrackModule:
    module = db.get(TrackModule, module_id)

    if module is None:
        raise HTTPException(status_code=404, detail="Phase not found")

    return module


def _open_exam(db: Session, user: User, module: TrackModule):
    """The exam, only when every gate in front of it is satisfied."""
    availability = phase_service.exam_availability(db, user.id, module)

    if not availability["available"]:
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Examination is not available yet",
                "reasons": availability["reasons"],
                "lessons_remaining": availability["lessons_remaining"],
            },
        )

    exam = phase_service.module_exam(db, module.id)

    if exam is None:
        raise HTTPException(status_code=404, detail="Examination not found")

    return exam


def _result_rows(exam_quiz, answers) -> list[ExamAnswerResultOut]:
    rows = []
    questions = {question.id: question for question in exam_quiz.questions}

    for answer in answers:
        question = questions.get(answer.question_id)
        rows.append(ExamAnswerResultOut(
            question_id=answer.question_id,
            prompt=question.prompt if question else "",
            selected_option_ids=list(answer.selected_option_ids or []),
            correct_option_ids=sorted(
                option.id
                for option in (question.options if question else [])
                if option.is_correct
            ),
            is_correct=answer.is_correct,
            points_awarded=answer.points_awarded,
            explanation=question.explanation if question else None,
        ))

    return rows


@track_router.get("/{track_id}/phases", response_model=list[PhaseStatusOut])
def track_phases(
    track_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ordered phases with unlock, examination and project state."""
    track = track_service.get_track(db, track_id)

    return phase_service.phase_status(db, current_user.id, track)


@router.get("/{module_id}/mastery", response_model=CourseMasteryOut)
def phase_mastery(
    module_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Course (module) proficiency score and level for this student."""
    module = _module_or_404(db, module_id)

    return phase_service.course_mastery(db, current_user.id, module)


@router.post("/{module_id}/diagnostic", response_model=DiagnosticResultOut)
def phase_diagnostic(
    module_id: int,
    data: QuizSubmitIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Server-verified diagnostic attempt.

    Passing skips the module's lessons (marked complete server-side) so a
    student who already knows the material does not repeat it. Failing
    returns the prompts of the missed questions so the client can target
    retry at the specific weak objectives.
    """
    from services.progress_service import award_xp, refresh_player_stats

    module = _module_or_404(db, module_id)
    exam = phase_service.module_exam(db, module.id)

    if exam is None:
        raise HTTPException(status_code=404, detail="Examination not found")

    result = quiz_service.grade_quiz(db, current_user, exam, data.answers)

    skipped: list[int] = []
    weak: list[str] = []

    questions = {q.id: q for q in exam.questions}
    for row in result["results"]:
        if not row["is_correct"]:
            q = questions.get(row["question_id"])
            if q is not None:
                weak.append(q.prompt)

    if result["passed"]:
        from services.realm_service import completed_lesson_ids as _completed
        done = _completed(db, current_user.id)
        for lesson in phase_service.module_lessons(db, module.id):
            if not lesson.is_published:
                continue
            if lesson.id in done:
                continue
            db.add(LessonCompletion(
                user_id=current_user.id, lesson_id=lesson.id
            ))
            if lesson.xp_reward > 0:
                award_xp(
                    db,
                    user_id=current_user.id,
                    amount=lesson.xp_reward,
                    source_type="lesson",
                    source_id=lesson.id,
                )
            skipped.append(lesson.id)
        db.flush()
        refresh_player_stats(db, current_user.id)
        from services import badge_service, skill_service
        badge_service.evaluate_and_award(db, current_user)
        skill_service.refresh_skills(db, current_user.id)

    db.commit()

    return DiagnosticResultOut(
        module_id=module.id,
        passed=result["passed"],
        percentage=result["percentage"],
        passing_score=exam.passing_score,
        skipped_lesson_ids=skipped,
        weak_objectives=weak,
    )

@router.get("/{module_id}", response_model=ExamAvailabilityOut)
def phase_detail(
    module_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    module = _module_or_404(db, module_id)

    return phase_service.exam_availability(db, current_user.id, module)


@router.get("/{module_id}/exam", response_model=QuizOut)
def phase_exam(
    module_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """The 20 examination questions. Answers are never included."""
    module = _module_or_404(db, module_id)
    exam = _open_exam(db, current_user, module)

    return quiz_service.serialize_quiz(exam)


@router.post("/{module_id}/exam/submit", response_model=ExamResultOut)
def submit_exam(
    module_id: int,
    data: QuizSubmitIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Grade an examination on the server and record the attempt."""
    module = _module_or_404(db, module_id)
    exam = _open_exam(db, current_user, module)

    result = quiz_service.grade_quiz(db, current_user, exam, data.answers)
    awarded = badge_service.evaluate_and_award(db, current_user)

    db.commit()

    questions = {question.id: question for question in exam.questions}

    return ExamResultOut(
        **{key: result[key] for key in (
            "attempt_id",
            "quiz_id",
            "score",
            "max_score",
            "percentage",
            "passing_score",
            "passed",
            "xp_awarded",
            "xp_total",
            "submitted_at",
        )},
        results=[
            ExamAnswerResultOut(
                **row,
                prompt=questions[row["question_id"]].prompt
                if row["question_id"] in questions
                else "",
            )
            for row in result["results"]
        ],
        badges_awarded=[award.badge.slug for award in awarded],
    )


@router.get("/{module_id}/exam/attempts", response_model=list[ExamAttemptOut])
def exam_attempts(
    module_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Every attempt by this student, newest first."""
    module = _module_or_404(db, module_id)
    exam = phase_service.module_exam(db, module.id)

    if exam is None:
        raise HTTPException(status_code=404, detail="Examination not found")

    attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.user_id == current_user.id,
            QuizAttempt.quiz_id == exam.id,
        )
        .order_by(QuizAttempt.submitted_at.desc())
        .all()
    )

    return [
        ExamAttemptOut(
            attempt_id=attempt.id,
            quiz_id=attempt.quiz_id,
            score=attempt.score,
            max_score=attempt.max_score,
            percentage=attempt.percentage,
            passing_score=exam.passing_score,
            passed=attempt.passed,
            submitted_at=attempt.submitted_at,
        )
        for attempt in attempts
    ]


@router.get(
    "/{module_id}/exam/attempts/{attempt_id}", response_model=ExamResultOut
)
def exam_attempt_detail(
    module_id: int,
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """One attempt with per-question feedback, for revising a failed exam."""
    module = _module_or_404(db, module_id)
    exam = phase_service.module_exam(db, module.id)

    if exam is None:
        raise HTTPException(status_code=404, detail="Examination not found")

    attempt = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.id == attempt_id,
            QuizAttempt.user_id == current_user.id,
            QuizAttempt.quiz_id == exam.id,
        )
        .first()
    )

    if attempt is None:
        raise HTTPException(status_code=404, detail="Attempt not found")

    answers = (
        db.query(QuizAttemptAnswer)
        .filter(QuizAttemptAnswer.attempt_id == attempt.id)
        .all()
    )



    return ExamResultOut(
        attempt_id=attempt.id,
        quiz_id=attempt.quiz_id,
        score=attempt.score,
        max_score=attempt.max_score,
        percentage=attempt.percentage,
        passing_score=exam.passing_score,
        passed=attempt.passed,
        xp_awarded=0,
        xp_total=current_user.xp,
        submitted_at=attempt.submitted_at,
        results=_result_rows(exam, answers),
    )
