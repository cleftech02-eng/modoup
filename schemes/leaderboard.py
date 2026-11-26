from pydantic import BaseModel

class LeaderboardEntry(BaseModel):
    """One row of the ranking."""

    rank: int
    user_id: int
    full_name: str
    level: int
    hp: int
    max_hp: int
    xp: int


class LeaderboardPage(BaseModel):
    entries: list[LeaderboardEntry]
    total_players: int
    limit: int
    offset: int


class MyRank(BaseModel):
    """The current player's position, same ordering as the page."""

    rank: int
    total_players: int
    user_id: int
    full_name: str
    level: int
    hp: int
    max_hp: int
    xp: int
