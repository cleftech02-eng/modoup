from datetime import date, datetime

from pydantic import BaseModel

from schemes.realm import RealmOut


class ProfileOut(BaseModel):
    """Everything the player dashboard needs, in one response.

    The first set of fields is the original payload and must keep working
    unchanged for the frontend; everything after it is additive.
    """

    # Identity
    id: int
    full_name: str
    email: str

    # Progression
    level: int
    xp: int
    xp_for_next_level: int
    hp: int
    max_hp: int

    # Lessons
    completed_lessons: int
    started_lessons: int
    learning_seconds: int

    # Current realm
    realm: RealmOut | None = None
    realm_total_lessons: int
    realm_completed_lessons: int
    realm_progress_percent: int

    # Whole curriculum
    total_lessons: int
    overall_progress_percent: int

    # Engagement (populated once activity days and sessions exist)
    current_streak: int
    longest_streak: int
    total_active_days: int

    # Dates
    created_at: datetime
    last_active_at: datetime | None = None
    last_activity_date: date | None = None
