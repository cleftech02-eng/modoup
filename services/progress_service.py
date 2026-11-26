"""Single authority for XP, levels, health and player statistics.

Rules:
- XP is written only through :func:`award_xp`, which writes the ledger first.
- Level is always derived from XP by :func:`level_for_xp`; nothing else sets it.
- HP is health. It is never derived from progress and never moves because a
  lesson was completed.
"""

from datetime import datetime, timezone

from sqlalchemy import func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from model import LessonCompletion, PlayerStats, User, XpTransaction

#: XP needed for each level. Level N is reached at ``N * XP_PER_LEVEL`` total XP.
XP_PER_LEVEL = 100

#: Fallback lesson reward until lessons carry their own ``xp_reward``.
LESSON_XP_DEFAULT = 10


def level_for_xp(xp: int) -> int:
    """Level implied by a total XP amount. Level 1 starts at 0 XP."""
    return 1 + max(xp, 0) // XP_PER_LEVEL


def xp_required_for_next_level(level: int) -> int:
    """Total XP needed to reach the level after ``level``."""
    return max(level, 1) * XP_PER_LEVEL


def get_or_create_stats(db: Session, user_id: int) -> PlayerStats:
    stats = db.get(PlayerStats, user_id)

    if stats is None:
        stats = PlayerStats(user_id=user_id)
        db.add(stats)

    return stats


def award_xp(
    db: Session,
    user_id: int,
    amount: int,
    source_type: str,
    source_id: int,
) -> XpTransaction | None:
    """Award XP once for a given source.

    Returns the ledger row, or ``None`` when this source was already paid.

    The running total is incremented by a single UPDATE, so two awards that
    arrive at the same time queue on the row lock instead of overwriting each
    other the way a Python read-modify-write would. The level is then derived
    from the total the database actually produced.
    """
    if amount <= 0:
        raise ValueError("XP awards must be positive")

    user = db.get(User, user_id)

    if user is None:
        raise ValueError("User not found")

    already_paid = (
        db.query(XpTransaction.id)
        .filter(
            XpTransaction.user_id == user_id,
            XpTransaction.source_type == source_type,
            XpTransaction.source_id == source_id,
        )
        .first()
    )

    if already_paid is not None:
        return None

    transaction = XpTransaction(
        user_id=user_id,
        amount=amount,
        source_type=source_type,
        source_id=source_id,
    )

    try:
        # A savepoint keeps a losing race from poisoning the outer transaction.
        with db.begin_nested():
            db.add(transaction)
    except IntegrityError:
        return None

    # Atomic increment: the database evaluates `xp = xp + amount` against the
    # row it holds the lock on, so concurrent awards cannot lose a write, and
    # RETURNING gives the true resulting total.
    new_xp = db.execute(
        update(User)
        .where(User.id == user_id)
        .values(xp=User.xp + amount)
        .returning(User.xp)
        .execution_options(synchronize_session=False)
    ).scalar_one()

    # Level follows that total. The `level < new_level` guard makes the write
    # upward-only, so a slower transaction cannot roll a higher level back to
    # the value it computed from an older, smaller total.
    new_level = level_for_xp(new_xp)
    db.execute(
        update(User)
        .where(User.id == user_id, User.level < new_level)
        .values(level=new_level)
        .execution_options(synchronize_session=False)
    )

    # The instance still holds the values it was loaded with. Expire them so
    # callers read the truth instead of a stale cache, and so nothing flushes
    # the old total back over the new one.
    db.expire(user, ["xp", "level"])

    return transaction


def refresh_player_stats(db: Session, user_id: int) -> PlayerStats:
    """Recompute the cached counters that are derivable from current data."""
    stats = get_or_create_stats(db, user_id)

    completed, last_completion_at = (
        db.query(
            func.count(LessonCompletion.id),
            func.max(LessonCompletion.completed_at),
        )
        .filter(LessonCompletion.user_id == user_id)
        .one()
    )

    stats.total_lessons_completed = int(completed or 0)
    stats.last_completion_at = last_completion_at
    stats.updated_at = datetime.now(timezone.utc)

    return stats


def get_progress(db: Session, user_id: int) -> dict:
    """Progress payload shared by the profile and completion endpoints."""
    user = db.get(User, user_id)

    if user is None:
        raise ValueError("User not found")

    completed = (
        db.query(func.count(LessonCompletion.id))
        .filter(LessonCompletion.user_id == user_id)
        .scalar()
        or 0
    )

    return {
        "completed_lessons": int(completed),
        "hp": user.hp,
        "max_hp": user.max_hp,
        "xp": user.xp,
        "level": user.level,
        "xp_for_next_level": xp_required_for_next_level(user.level),
    }
