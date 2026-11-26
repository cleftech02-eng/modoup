"""get_progress reports persisted health and XP, not a derived guess."""

from services.progress_service import get_progress, refresh_player_stats


def test_progress_reports_health_and_xp_from_the_user_row(db_session, make_user):
    user = make_user(email="progress@example.com")
    user.hp = 40
    db_session.commit()

    progress = get_progress(db_session, user.id)

    assert progress["completed_lessons"] == 0
    assert progress["hp"] == 40
    assert progress["max_hp"] == 100
    assert progress["xp"] == 0
    assert progress["level"] == 1
    assert progress["xp_for_next_level"] == 100


def test_progress_matches_the_ledger_after_an_award(db_session, make_user):
    from services.progress_service import award_xp

    user = make_user(email="progress-xp@example.com")

    award_xp(db_session, user.id, 100, "lesson", 1)
    db_session.commit()

    progress = get_progress(db_session, user.id)

    assert progress["xp"] == 100
    assert progress["level"] == 2
    assert progress["xp_for_next_level"] == 200


def test_refresh_player_stats_is_safe_for_a_new_player(db_session, make_user):
    user = make_user(email="fresh@example.com")

    stats = refresh_player_stats(db_session, user.id)
    db_session.commit()

    assert stats.total_lessons_completed == 0
    assert stats.last_completion_at is None
