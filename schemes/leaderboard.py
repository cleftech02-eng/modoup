from pydantic import BaseModel
class LeaderboardEntry(BaseModel): 
    rank: int
    user_id: int
    full_name: str
    level: int
    hp: int
    max_hp: int
    xp: int
    avatar: str | None = None
class LeaderboardPage(BaseModel):
    entries: list[LeaderboardEntry]
    total_players: int
    limit: int
    offset: int
class MyRank(BaseModel):
    rank: int
    total_players: int
    user_id: int
    full_name: str
    level: int
    hp: int
    max_hp: int
    xp: int
