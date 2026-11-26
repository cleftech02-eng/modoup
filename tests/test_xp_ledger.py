"""The XP ledger is the only way XP is written, and it pays each source once."""

import pytest
from sqlalchemy.exc import IntegrityError

from model import XpTransaction
from services.progress_service import (
    LESSON_XP_DEFAULT,
    award_xp,
    level_for_xp,
    xp_required_for_next_level,
)


@pytest.mark.parametrize(
    "xp,expected",
    [(0, 1), (1, 1), (99, 1), (100, 2), (199, 2), (200, 3), (1050, 11)],
)
def test_level_for_xp(xp, expected):
    assert level_for_xp(xp) == expected


def test_xp_required_for_next_level():
    assert xp_required_for_next_level(1) == 100
    assert xp_required_for_next_level(3) == 300


def test_award_xp_writes_one_row_and_updates_the_user(db_session, make_user):
    user = make_user(email="xp@example.com")

    transaction = award_xp(db_session, user.id, 10, "lesson", 42)
    db_session.commit()

    assert transaction is not None
    db_session.refresh(user)
    assert user.xp == 10
    assert user.level == 1
    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 1
    )


def test_award_xp_refuses_to_pay_the_same_source_twice(db_session, make_user):
    user = make_user(email="dupe@example.com")

    assert award_xp(db_session, user.id, 10, "lesson", 7) is not None
    db_session.commit()

    assert award_xp(db_session, user.id, 10, "lesson", 7) is None
    db_session.commit()

    db_session.refresh(user)
    assert user.xp == 10
    assert (
        db_session.query(XpTransaction).filter_by(user_id=user.id).count() == 1
    )


def test_the_database_itself_blocks_a_duplicate_source(db_session, make_user):
    """The guard must hold even if the Python lookup is bypassed."""
    user = make_user(email="constraint@example.com")

    db_session.add_all([
        XpTransaction(user_id=user.id, amount=10, source_type="lesson", source_id=5),
        XpTransaction(user_id=user.id, amount=10, source_type="lesson", source_id=5),
    ])

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_level_rises_exactly_on_the_boundary(db_session, make_user):
    user = make_user(email="level@example.com")

    for lesson_id in range(10):
        award_xp(db_session, user.id, LESSON_XP_DEFAULT, "lesson", lesson_id)

    db_session.commit()
    db_session.refresh(user)

    assert user.xp == 100
    assert user.level == 2


def test_award_xp_rejects_a_non_positive_amount(db_session, make_user):
    user = make_user(email="negative@example.com")

    with pytest.raises(ValueError):
        award_xp(db_session, user.id, 0, "lesson", 1)


def test_hp_cannot_exceed_max_hp(db_session, make_user):
    user = make_user(email="hp@example.com")

    user.hp = user.max_hp + 1

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_hp_cannot_go_negative(db_session, make_user):
    user = make_user(email="hp-negative@example.com")

    user.hp = -1

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
