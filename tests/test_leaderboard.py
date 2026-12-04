"""Ranking is HP, then level, then XP, then id - decided by the backend."""

import pytest


@pytest.fixture
def ranked_players(db_session, make_user):
    """Five players whose ordering exercises every tie-break rule."""
    alpha = make_user(
        email="alpha@example.com", full_name="Alpha", hp=100, level=1, xp=0
    )

    bravo = make_user(
        email="bravo@example.com", full_name="Bravo", hp=100, level=2, xp=100
    )
    charlie = make_user(
        email="charlie@example.com", full_name="Charlie", hp=80, level=5, xp=500
    )
    delta = make_user(
        email="delta@example.com", full_name="Delta", hp=100, level=2, xp=250
    )
    echo = make_user(
        email="echo@example.com", full_name="Echo", hp=100, level=2, xp=100
    )
    return {
        "alpha": alpha,
        "bravo": bravo,
        "charlie": charlie,
        "delta": delta,
        "echo": echo,
    }


def test_ordering_is_hp_then_level_then_xp_then_id(
    client, ranked_players, auth_headers
):
    response = client.get(
        "/leaderboard",
        headers=auth_headers(ranked_players["alpha"]),
    )

    assert response.status_code == 200
    body = response.json()



    assert [row["full_name"] for row in body["entries"]] == [
        "Delta",
        "Bravo",
        "Echo",
        "Alpha",
        "Charlie",
    ]
    assert [row["rank"] for row in body["entries"]] == [1, 2, 3, 4, 5]


def test_tied_players_are_stable_across_requests(
    client, ranked_players, auth_headers
):
    headers = auth_headers(ranked_players["alpha"])

    first = client.get("/leaderboard", headers=headers).json()
    second = client.get("/leaderboard", headers=headers).json()

    assert first["entries"] == second["entries"]


def test_entry_carries_the_summary_fields(
    client, ranked_players, auth_headers
):
    body = client.get(
        "/leaderboard",
        headers=auth_headers(ranked_players["alpha"]),
    ).json()

    top = body["entries"][0]

    assert top["user_id"] == ranked_players["delta"].id
    assert top["level"] == 2
    assert top["hp"] == 100
    assert top["max_hp"] == 100
    assert top["xp"] == 250


def test_pagination_slices_without_reordering(
    client, ranked_players, auth_headers
):
    headers = auth_headers(ranked_players["alpha"])

    page = client.get("/leaderboard?limit=2", headers=headers).json()
    assert [row["full_name"] for row in page["entries"]] == ["Delta", "Bravo"]
    assert [row["rank"] for row in page["entries"]] == [1, 2]
    assert page["total_players"] == 5

    rest = client.get("/leaderboard?limit=2&offset=2", headers=headers).json()
    assert [row["full_name"] for row in rest["entries"]] == ["Echo", "Alpha"]

    assert [row["rank"] for row in rest["entries"]] == [3, 4]


def test_my_rank_matches_the_page(client, ranked_players, auth_headers):
    headers = auth_headers(ranked_players["echo"])

    page = client.get("/leaderboard", headers=headers).json()
    mine = client.get("/leaderboard/me", headers=headers).json()

    position = next(
        row["rank"]
        for row in page["entries"]
        if row["user_id"] == ranked_players["echo"].id
    )

    assert mine["rank"] == position == 3
    assert mine["total_players"] == 5
    assert mine["user_id"] == ranked_players["echo"].id


def test_lowest_hp_player_ranks_last(
    client, ranked_players, auth_headers
):
    headers = auth_headers(ranked_players["charlie"])

    mine = client.get("/leaderboard/me", headers=headers).json()

    assert mine["rank"] == 5


def test_administrator_accounts_stay_off_the_public_board(
    client, make_user, auth_headers
):
    learner = make_user(email="learner@example.com", full_name="Learner")
    make_user(
        email="clef@example.com",
        full_name="Clef Administrator",
        is_admin=True,
        xp=9999,
        level=9,
    )

    body = client.get("/leaderboard", headers=auth_headers(learner)).json()

    assert [row["full_name"] for row in body["entries"]] == ["Learner"]
    assert body["total_players"] == 1


def test_administrator_endpoints_reject_an_ordinary_account(
    client, make_user, auth_headers
):
    learner = make_user(email="no-admin@example.com")
    make_user(email="clef-admin@example.com", is_admin=True)

    response = client.get("/admin/stats", headers=auth_headers(learner))

    assert response.status_code == 403


def test_leaderboard_requires_authentication(client):
    assert client.get("/leaderboard").status_code == 401
    assert client.get("/leaderboard/me").status_code == 401


def test_limit_is_bounded(client, ranked_players, auth_headers):
    headers = auth_headers(ranked_players["alpha"])

    assert client.get("/leaderboard?limit=0", headers=headers).status_code == 422
    assert client.get("/leaderboard?limit=101", headers=headers).status_code == 422
    assert client.get("/leaderboard?offset=-1", headers=headers).status_code == 422
