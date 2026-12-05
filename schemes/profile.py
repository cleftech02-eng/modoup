from datetime import date, datetime
from pydantic import BaseModel, Field
from schemes.exam import BadgeSummaryOut
from schemes.realm import RealmOut
from schemes.skill import SkillOut


class ProfileUpdate(BaseModel):
    """Fields a student may change about their own profile."""

    avatar: str | None = Field(default=None, max_length=800_000)


class ProfileOut(BaseModel):
    id: int
    full_name: str
    username: str | None = None
    email: str | None = None
    avatar: str | None = None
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

    # HTML, CSS, JavaScript and Python progress, stored on user_skills.
    skills: list[SkillOut] = Field(default_factory=list)
