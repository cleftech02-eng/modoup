from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from database import get_db
from model import User
from schemes.leaderboard import LeaderboardEntry, LeaderboardPage, MyRank
from services.leaderboard import (
    get_leaderboard,
    get_player_rank,
    get_total_players,
)

router = APIRouter(prefix="/leaderboard", tags=["Leaderboard"])


def _entry(user: User, rank: int) -> LeaderboardEntry:
    return LeaderboardEntry(
        rank=rank,
        user_id=user.id,
        full_name=user.full_name,
        level=user.level,
        hp=user.hp,
        max_hp=user.max_hp,
        xp=user.xp,
        avatar=user.avatar,
    )


@router.get("", response_model=LeaderboardPage)
def leaderboard(
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    players = get_leaderboard(db, limit=limit, offset=offset)

    return LeaderboardPage(
        entries=[
            _entry(player, offset + index + 1)
            for index, player in enumerate(players)
        ],
        total_players=get_total_players(db),
        limit=limit,
        offset=offset,
    )


@router.get("/me", response_model=MyRank)
def my_rank(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return MyRank(
        rank=get_player_rank(db, current_user),
        total_players=get_total_players(db),
        user_id=current_user.id,
        full_name=current_user.full_name,
        level=current_user.level,
        hp=current_user.hp,
        max_hp=current_user.max_hp,
        xp=current_user.xp,
    )
