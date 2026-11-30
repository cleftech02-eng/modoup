"""Quizzes with server-side scoring.

Correct answers live only on ``QuizOption.is_correct``. Nothing in the
retrieval path serialises that column, so the frontend can never be trusted
with the answer key; submission is graded here.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.lesson import Lesson
    from model.user import User

QUESTION_TYPES = ("single", "multiple")


QUIZ_TYPES = ("lesson", "phase_exam")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Quiz(Base):
    __tablename__ = "quizzes"

    __table_args__ = (
        CheckConstraint(
            "passing_score >= 0 AND passing_score <= 100",
            name="ck_quizzes_passing_score_range",
        ),
        CheckConstraint("xp_reward >= 0", name="ck_quizzes_xp_non_negative"),
        CheckConstraint(
            "quiz_type IN " + str(QUIZ_TYPES), name="ck_quizzes_type"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)


    lesson_id: Mapped[int | None] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), nullable=True, index=True
    )


    module_id: Mapped[int | None] = mapped_column(
        ForeignKey("track_modules.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    quiz_type: Mapped[str] = mapped_column(
        String(20), default="lesson", nullable=False, index=True
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


    passing_score: Mapped[int] = mapped_column(Integer, default=70, nullable=False)


    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    time_limit_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    lesson: Mapped["Lesson | None"] = relationship(
        "Lesson", back_populates="quizzes"
    )
    questions: Mapped[list["QuizQuestion"]] = relationship(
        "QuizQuestion",
        back_populates="quiz",
        cascade="all, delete-orphan",
        order_by="QuizQuestion.order_index",
    )
    attempts: Mapped[list["QuizAttempt"]] = relationship(
        "QuizAttempt",
        back_populates="quiz",
        cascade="all, delete-orphan",
    )


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    __table_args__ = (
        UniqueConstraint(
            "quiz_id", "order_index", name="uq_quiz_question_order"
        ),
        CheckConstraint(
            "question_type IN " + str(QUESTION_TYPES),
            name="ck_quiz_questions_type",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    quiz_id: Mapped[int] = mapped_column(
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(
        String(20), default="single", nullable=False
    )

    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    points: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="questions")
    options: Mapped[list["QuizOption"]] = relationship(
        "QuizOption",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuizOption.order_index",
    )


class QuizOption(Base):
    __tablename__ = "quiz_options"

    __table_args__ = (
        UniqueConstraint(
            "question_id", "order_index", name="uq_quiz_option_order"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("quiz_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)

    is_correct: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    question: Mapped["QuizQuestion"] = relationship(
        "QuizQuestion", back_populates="options"
    )


class QuizAttempt(Base):
    """One graded submission. Attempts are append-only history."""

    __tablename__ = "quiz_attempts"

    __table_args__ = (
        Index("ix_quiz_attempts_user_quiz", "user_id", "quiz_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    quiz_id: Mapped[int] = mapped_column(
        ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )


    score: Mapped[int] = mapped_column(Integer, nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False)


    percentage: Mapped[int] = mapped_column(Integer, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )

    quiz: Mapped["Quiz"] = relationship("Quiz", back_populates="attempts")
    user: Mapped["User"] = relationship("User")
    answers: Mapped[list["QuizAttemptAnswer"]] = relationship(
        "QuizAttemptAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan",
    )


class QuizAttemptAnswer(Base):
    """What the student picked for one question, and how it was graded."""

    __tablename__ = "quiz_attempt_answers"

    __table_args__ = (
        UniqueConstraint(
            "attempt_id", "question_id", name="uq_quiz_attempt_answer"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("quiz_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("quiz_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    selected_option_ids: Mapped[list] = mapped_column(
        JSON, default=list, nullable=False
    )
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    points_awarded: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    attempt: Mapped["QuizAttempt"] = relationship(
        "QuizAttempt", back_populates="answers"
    )
