"""Quiz schemas.

The retrieval schema deliberately has no field for correctness: options carry
only ``id``, ``text`` and their order. Explanations and the answer key only
appear in the submission result.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class QuizOptionOut(BaseModel):
    id: int
    text: str
    order_index: int


class QuizQuestionOut(BaseModel):
    id: int
    prompt: str
    question_type: str
    points: int
    order_index: int
    options: list[QuizOptionOut]


class QuizOut(BaseModel):
    id: int
    lesson_id: int | None = None
    title: str
    description: str | None = None
    passing_score: int
    xp_reward: int
    time_limit_minutes: int | None = None
    question_count: int
    questions: list[QuizQuestionOut]


class QuizAnswerIn(BaseModel):
    question_id: int
    option_ids: list[int] = Field(default_factory=list)


class QuizSubmitIn(BaseModel):
    answers: list[QuizAnswerIn] = Field(default_factory=list)


class QuizQuestionResult(BaseModel):
    question_id: int
    selected_option_ids: list[int]
    correct_option_ids: list[int]
    is_correct: bool
    points_awarded: int
    explanation: str | None = None


class QuizResultOut(BaseModel):
    attempt_id: int
    quiz_id: int
    score: int
    max_score: int
    percentage: int
    passing_score: int
    passed: bool
    xp_awarded: int
    xp_total: int
    submitted_at: datetime
    results: list[QuizQuestionResult]
