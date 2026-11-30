from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    ForeignKeyConstraint,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from model.user import User
    from model.lesson import Lesson


class Realm(Base):
    __tablename__ = "realms"

    __table_args__ = (
        UniqueConstraint("order_index", name="uq_realms_order_index"),
        ForeignKeyConstraint(
            ["prerequisite_realm_id"],
            ["realms.id"],
            name="fk_realms_prerequisite_realm",
            ondelete="SET NULL",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str] = mapped_column(Text)
    slug: Mapped[str] = mapped_column(String(50), unique=True)


    order_index: Mapped[int] = mapped_column(Integer, nullable=False)


    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)


    is_available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )


    prerequisite_realm_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )


    xp_reward: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )


    users: Mapped[list["User"]] = relationship("User", back_populates="current_realm")
    lessons: Mapped[list["Lesson"]] = relationship("Lesson", back_populates="realm", order_by="Lesson.order_index")
