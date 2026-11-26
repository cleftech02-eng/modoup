"""Concurrent XP awards must every one be counted.

The previous implementation did ``user.xp += amount`` in Python. Two
transactions that had both loaded the user wrote the same value back, so the
ledger gained rows while the running total stayed short, and nothing ever
recomputed it.

These tests force exactly that interleaving - every worker loads the user
before any of them writes - and assert the totals the database ends up with.
"""

import threading

from sqlalchemy.orm import Session

from model import User, XpTransaction
from services.progress_service import award_xp, level_for_xp


def _create_user(engine, email):
    with Session(engine) as session:
        user = User(
            full_name="Race Tester",
            email=email,
            password_hash=None,
            is_verified=True,
            auth_provider="google",
            hp=100,
            level=1,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user.id


def _delete_user(engine, user_id):
    """Remove the user and, by cascade, every ledger row it owns."""
    with Session(engine) as session:
        user = session.get(User, user_id)
        if user is not None:
            session.delete(user)
            session.commit()


def _run_workers(engine, user_id, count, amount, barrier):
    """Run ``count`` award workers that all read the row before writing."""
    failures = []

    def worker(source_id):
        session = Session(engine)
        try:
            # Load the user before the barrier: this is the shared stale read
            # that used to cause the lost update.
            session.get(User, user_id)
            barrier.wait(timeout=20)
            award_xp(session, user_id, amount, "lesson", source_id)
            session.commit()
        except Exception as error:  # noqa: BLE001 - surfaced to the assertion
            session.rollback()
            failures.append(error)
        finally:
            session.close()

    threads = [
        threading.Thread(target=worker, args=(source_id,))
        for source_id in range(count)
    ]

    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    return failures


def _ledger_rows(session, user_id):
    return (
        session.query(XpTransaction).filter_by(user_id=user_id).count()
    )


def test_two_concurrent_awards_both_count(engine):
    user_id = _create_user(engine, "race-two@example.com")
    amount = 60
    barrier = threading.Barrier(2)

    try:
        failures = _run_workers(engine, user_id, 2, amount, barrier)
        assert not failures, failures

        with Session(engine) as session:
            user = session.get(User, user_id)

            assert _ledger_rows(session, user_id) == 2
            assert user.xp == 2 * amount
            # Level comes from the total the database produced, not from a
            # value either transaction read before writing.
            assert user.level == level_for_xp(2 * amount) == 2
    finally:
        _delete_user(engine, user_id)


def test_many_concurrent_awards_are_not_lost(engine):
    user_id = _create_user(engine, "race-many@example.com")
    workers = 8
    amount = 25
    barrier = threading.Barrier(workers)

    try:
        failures = _run_workers(engine, user_id, workers, amount, barrier)
        assert not failures, failures

        with Session(engine) as session:
            user = session.get(User, user_id)

            assert _ledger_rows(session, user_id) == workers
            assert user.xp == workers * amount == 200
            assert user.level == level_for_xp(workers * amount) == 3

            # The running total must always equal the ledger it is derived
            # from; a short total is exactly the overwritten-award bug.
            amounts = session.query(XpTransaction).filter_by(user_id=user_id)
            assert sum(row.amount for row in amounts) == user.xp
    finally:
        _delete_user(engine, user_id)


def test_same_source_awarded_concurrently_is_only_paid_once(engine):
    """Two workers racing on the same lesson: one row, one payment."""
    user_id = _create_user(engine, "race-same-source@example.com")
    barrier = threading.Barrier(2)
    outcomes = []
    lock = threading.Lock()

    def worker():
        session = Session(engine)
        try:
            session.get(User, user_id)
            barrier.wait(timeout=20)
            awarded = award_xp(session, user_id, 50, "lesson", 999)
            session.commit()
            with lock:
                outcomes.append(awarded is not None)
        except Exception as error:  # noqa: BLE001
            session.rollback()
            with lock:
                outcomes.append(error)
        finally:
            session.close()

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    try:
        errors = [o for o in outcomes if isinstance(o, Exception)]
        assert not errors, errors

        with Session(engine) as session:
            user = session.get(User, user_id)

            assert _ledger_rows(session, user_id) == 1
            assert user.xp == 50
            # Exactly one worker paid; the other was told it was already done.
            assert sorted(outcomes) == [False, True]
    finally:
        _delete_user(engine, user_id)
