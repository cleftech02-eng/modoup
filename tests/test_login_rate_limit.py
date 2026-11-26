"""Login must be protected by the lockout implemented in security_service."""

from services.security_service import MAX_ATTEMPTS

PASSWORD = "Password123!"


def _login(client, email, password):
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )


def test_successful_login_returns_a_token(client, make_user):
    make_user(email="login@example.com", password=PASSWORD)

    response = _login(client, "login@example.com", PASSWORD)

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_wrong_password_is_rejected(client, make_user):
    make_user(email="wrong@example.com", password=PASSWORD)

    assert _login(client, "wrong@example.com", "not-the-password").status_code == 401


def test_unknown_email_is_rejected(client):
    assert _login(client, "nobody@example.com", PASSWORD).status_code == 401


def test_repeated_failures_trigger_a_lockout(client, make_user):
    make_user(email="brute@example.com", password=PASSWORD)

    for _ in range(MAX_ATTEMPTS - 1):
        assert _login(client, "brute@example.com", "wrong").status_code == 401

    # The attempt that reaches MAX_ATTEMPTS locks the identifier out.
    assert _login(client, "brute@example.com", "wrong").status_code == 429

    # The lockout holds even when the correct password is supplied.
    assert _login(client, "brute@example.com", PASSWORD).status_code == 429


def test_successful_login_resets_the_failure_counter(client, make_user):
    make_user(email="reset@example.com", password=PASSWORD)

    for _ in range(MAX_ATTEMPTS - 1):
        assert _login(client, "reset@example.com", "wrong").status_code == 401

    assert _login(client, "reset@example.com", PASSWORD).status_code == 200

    # The counter was cleared, so a fresh run of failures is 401 again.
    for _ in range(MAX_ATTEMPTS - 1):
        assert _login(client, "reset@example.com", "wrong").status_code == 401
