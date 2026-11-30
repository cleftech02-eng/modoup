"""Quiz retrieval and grading.

The answer key lives in this module's reach only. Retrieval builds its payload
field by field, so ``is_correct`` cannot leak even if the model grows; scoring
is computed here from the database, never from anything the client sends.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from model import Activity, Quiz, QuizAttempt, QuizAttemptAnswer, User
from services.progress_service import award_xp


def quiz_for_lesson(
    db: Session,
    lesson_id: int,
    quiz_id: int | None = None,
) -> Quiz:
    """The requested published quiz of a lesson, or 404."""
    query = db.query(Quiz).filter(
        Quiz.lesson_id == lesson_id,
        Quiz.is_published.is_(True),
    )

    if quiz_id is not None:
        query = query.filter(Quiz.id == quiz_id)

    quiz = query.order_by(Quiz.order_index, Quiz.id).first()

    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    return quiz


def serialize_quiz(quiz: Quiz) -> dict:
    """Questions and options without any correctness information."""
    questions = sorted(quiz.questions, key=lambda q: (q.order_index, q.id))

    return {
        "id": quiz.id,
        "lesson_id": quiz.lesson_id,
        "title": quiz.title,
        "description": quiz.description,
        "passing_score": quiz.passing_score,
        "xp_reward": quiz.xp_reward,
        "time_limit_minutes": quiz.time_limit_minutes,
        "question_count": len(questions),
        "questions": [
            {
                "id": question.id,
                "prompt": question.prompt,
                "question_type": question.question_type,
                "points": question.points,
                "order_index": question.order_index,
                "options": [
                    {
                        "id": option.id,
                        "text": option.text,
                        "order_index": option.order_index,
                    }
                    for option in sorted(
                        question.options, key=lambda o: (o.order_index, o.id)
                    )
                ],
            }
            for question in questions
        ],
    }


def grade_quiz(
    db: Session,
    user: User,
    quiz: Quiz,
    answers: list,
) -> dict:
    """Validate and score a submission, then record the attempt.

    Raises ``HTTPException`` 400 for answers that reference another quiz, so a
    crafted request cannot harvest an unrelated question's answer key.
    """
    questions = sorted(quiz.questions, key=lambda q: (q.order_index, q.id))

    if not questions:
        raise HTTPException(
            status_code=400, detail="This quiz has no questions yet"
        )

    provided = {}

    for answer in answers:
        provided.setdefault(answer.question_id, set()).update(
            int(option_id) for option_id in answer.option_ids
        )

    known_question_ids = {question.id for question in questions}
    unknown = set(provided) - known_question_ids

    if unknown:
        raise HTTPException(
            status_code=400,
            detail="Quiz submission contains questions from another quiz",
        )

    score = 0
    max_score = 0
    results = []

    for question in questions:
        options = list(question.options)
        valid_ids = {option.id for option in options}
        correct_ids = {option.id for option in options if option.is_correct}

        selected = sorted(provided.get(question.id, set()) & valid_ids)
        is_correct = bool(correct_ids) and set(selected) == correct_ids
        points_awarded = question.points if is_correct else 0

        score += points_awarded
        max_score += question.points

        results.append({
            "question_id": question.id,
            "selected_option_ids": selected,
            "correct_option_ids": sorted(correct_ids),
            "is_correct": is_correct,
            "points_awarded": points_awarded,

            "explanation": question.explanation,
        })

    percentage = round(score / max_score * 100) if max_score else 0
    passed = percentage >= quiz.passing_score

    attempt = QuizAttempt(
        user_id=user.id,
        quiz_id=quiz.id,
        score=score,
        max_score=max_score,
        percentage=percentage,
        passed=passed,
    )
    db.add(attempt)
    db.flush()

    for result in results:
        db.add(QuizAttemptAnswer(
            attempt_id=attempt.id,
            question_id=result["question_id"],
            selected_option_ids=result["selected_option_ids"],
            is_correct=result["is_correct"],
            points_awarded=result["points_awarded"],
        ))



    xp_awarded = 0

    if passed and quiz.xp_reward > 0:
        transaction = award_xp(
            db,
            user_id=user.id,
            amount=quiz.xp_reward,
            source_type="quiz",
            source_id=quiz.id,
        )

        if transaction is not None:
            xp_awarded = quiz.xp_reward

    db.add(Activity(
        user_id=user.id,
        type="quiz_passed" if passed else "quiz_attempted",
        message=(
            f"{user.full_name} scored {percentage}% on "
            f"'{quiz.title}'"
        ),
    ))
    db.flush()

    return {
        "attempt_id": attempt.id,
        "quiz_id": quiz.id,
        "score": score,
        "max_score": max_score,
        "percentage": percentage,
        "passing_score": quiz.passing_score,
        "passed": passed,
        "xp_awarded": xp_awarded,
        "xp_total": user.xp,
        "submitted_at": attempt.submitted_at,
        "results": results,
    }
