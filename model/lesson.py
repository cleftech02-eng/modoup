from typing import TYPE_CHECKING
from sqlalchemy import (
    Boolean,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
if TYPE_CHECKING:
    from model.realm import Realm
    from model.completion import LessonCompletion
    from model.learning import LessonContent, TrackModule
    from model.quiz import Quiz
    from model.exercise import Exercise
class Lesson(Base):
    __tablename__ = "lessons"

    __table_args__ = (
        UniqueConstraint(
            "realm_id",
            "order_index",
            name="uq_lesson_realm_order"
        ),
        ForeignKeyConstraint(
            ["prerequisite_lesson_id"],
            ["lessons.id"],
            name="fk_lessons_prerequisite_lesson",
            ondelete="SET NULL",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(String(150))

    technology: Mapped[str | None] = mapped_column(String(50), nullable=True)
    difficulty: Mapped[str | None] = mapped_column(String(20), nullable=True)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    content: Mapped[str] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer)



    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )


    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )


    prerequisite_lesson_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )


    xp_reward: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )

    realm_id: Mapped[int] = mapped_column(
        ForeignKey("realms.id", ondelete="CASCADE"),
        index=True
    )




    module_id: Mapped[int | None] = mapped_column(
        ForeignKey("track_modules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )


    estimated_minutes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )




    require_quiz_pass: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    require_exercise_submission: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    realm: Mapped["Realm"] = relationship(
        "Realm",
        back_populates="lessons"
    )

    completions: Mapped[list["LessonCompletion"]] = relationship(
        "LessonCompletion",
        back_populates="lesson",
        cascade="all, delete-orphan"
    )

    module: Mapped["TrackModule | None"] = relationship(
        "TrackModule",
        back_populates="lessons"
    )

    contents: Mapped[list["LessonContent"]] = relationship(
        "LessonContent",
        back_populates="lesson",
        cascade="all, delete-orphan",
        order_by="LessonContent.order_index",
    )

    quizzes: Mapped[list["Quiz"]] = relationship(
        "Quiz",
        back_populates="lesson",
        cascade="all, delete-orphan",
        order_by="Quiz.order_index",
    )

    exercises: Mapped[list["Exercise"]] = relationship(
        "Exercise",
        back_populates="lesson",
        cascade="all, delete-orphan",
        order_by="Exercise.order_index",
    )
