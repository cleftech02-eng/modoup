from datetime import date, datetime

from pydantic import BaseModel, Field

from schemes.exam import BadgeSummaryOut
from schemes.realm import RealmOut


class ProfileOut(BaseModel):
    """Everything the player dashboard needs, in one response.

    The first set of fields is the original payload and must keep working
    unchanged for the frontend; everything after it is additive.
    """


    id: int
    full_name: str
    email: str


    level: int
    xp: int
    xp_for_next_level: int
    hp: int
    max_hp: int


    completed_lessons: int
    started_lessons: int
    learning_seconds: int


    realm: RealmOut | None = None
    realm_total_lessons: int
    realm_completed_lessons: int
    realm_progress_percent: int


    total_lessons: int
    overall_progress_percent: int


    current_streak: int
    longest_streak: int
    total_active_days: int


    created_at: datetime
    last_active_at: datetime | None = None
    last_activity_date: date | None = None


    badges: list[BadgeSummaryOut] = Field(default_factory=list)
    badge_count: int = 0
