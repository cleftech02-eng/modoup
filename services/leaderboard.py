from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session
from model import User


LEADERBOARD_ORDER = (
    User.hp.desc(),
    User.level.desc(),
    User.xp.desc(),
    User.id.asc(),
)


def _players(query):
    """Rank only learners: administrator accounts stay off the public board."""
    return query.filter(User.is_admin.is_(False))


def get_total_players(db: Session) -> int:
    return int(
        _players(db.query(func.count(User.id))).scalar() or 0
    )


def get_leaderboard(
    db: Session,
    limit: int = 25,
    offset: int = 0,
) -> list[User]:
    return (
        _players(db.query(User))
        .order_by(*LEADERBOARD_ORDER)
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_player_rank(db: Session, user: User) -> int:
    ahead = (
        _players(db.query(func.count(User.id)))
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
