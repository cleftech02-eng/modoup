"""Player rankings.

HP is the primary metric, then level, then XP, then id. The id tie-breaker is
what makes the order total and stable: two players with identical HP, level and
XP always appear in the same relative position, so paging cannot show or skip
someone.
"""

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from model import User

#: Single definition of the ranking order, shared by the page and the rank lookup.
LEADERBOARD_ORDER = (
    User.hp.desc(),
    User.level.desc(),
    User.xp.desc(),
    User.id.asc(),
)


def get_total_players(db: Session) -> int:
    return int(db.query(func.count(User.id)).scalar() or 0)


def get_leaderboard(
    db: Session,
    limit: int = 25,
    offset: int = 0,
) -> list[User]:
    return (
        db.query(User)
        .order_by(*LEADERBOARD_ORDER)
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_player_rank(db: Session, user: User) -> int:
    """One-based rank of ``user`` under :data:`LEADERBOARD_ORDER`.

    Counts the players ordered ahead of this one instead of sorting the whole
    table, so the work stays proportional to the result rather than paging
    through every account in Python.
    """
    ahead = (
        db.query(func.count(User.id))
        .filter(
            or_(
                User.hp > user.hp,
                and_(User.hp == user.hp, User.level > user.level),
                and_(
                    User.hp == user.hp,
                    User.level == user.level,
                    User.xp > user.xp,
                ),
                and_(
                    User.hp == user.hp,
                    User.level == user.level,
                    User.xp == user.xp,
                    User.id < user.id,
                ),
            )
        )
        .scalar()
        or 0
    )

    return int(ahead) + 1
