from model import User, LearningTrack, Realm, AuditLog


def _admin(make_user, auth_headers, email="adminnew@example.com"):
    user = make_user(email=email, is_admin=True)
    return user, auth_headers(user)


def test_user_search_filter_and_detail(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    student = make_user(email="pupil2@example.com", full_name="Pupil Two", level=2)

    # suspend
    r = client.patch(
        f"/admin/users/{student.id}",
        json={"is_suspended": True, "suspended_reason": "spam"},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["is_suspended"] is True

    # search
    res = client.get("/admin/users?q=pupil2&status=suspended", headers=headers).json()
    assert res["total"] >= 1
    assert any(u["id"] == student.id for u in res["items"])

    # detail
    detail = client.get(f"/admin/users/{student.id}", headers=headers).json()
    assert detail["is_suspended"] is True
    assert detail["admin_role"] == "learner"

    # role promotion
    r2 = client.patch(
        f"/admin/users/{student.id}",
        json={"is_admin": True, "admin_role": "content_admin"},
        headers=headers,
    )
    assert r2.status_code == 200
    assert r2.json()["is_admin"] is True
    assert r2.json()["admin_role"] == "content_admin"


def test_xp_adjust_and_history(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    student = make_user(email="xp@example.com")

    r = client.post(
        f"/admin/users/{student.id}/xp/adjust",
        json={"amount": 50, "reason": "bonus"},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["xp"] == 50

    r2 = client.post(
        f"/admin/users/{student.id}/xp/adjust",
        json={"amount": -20, "reason": "correction"},
        headers=headers,
    )
    assert r2.status_code == 200
    assert r2.json()["xp"] == 30

    hist = client.get(f"/admin/users/{student.id}/xp", headers=headers).json()
    assert len(hist) == 2

    # zero amount rejected
    bad = client.post(
        f"/admin/users/{student.id}/xp/adjust",
        json={"amount": 0, "reason": "x"},
        headers=headers,
    )
    assert bad.status_code == 400


def test_soft_delete_and_last_admin_protection(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    student = make_user(email="del@example.com")

    r = client.delete(f"/admin/users/{student.id}", headers=headers)
    assert r.status_code == 204
    db_session.expire_all()
    refreshed = db_session.get(User, student.id)
    assert refreshed.is_suspended is True

    # last admin protection
    bad = client.patch(
        f"/admin/users/{admin.id}",
        json={"is_admin": False},
        headers=headers,
    )
    assert bad.status_code == 400


def test_realm_crud_and_audit_logs(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)

    created = client.post(
        "/admin/realms",
        json={"name": "Test Realm", "slug": "test-realm", "order_index": 5, "description": "desc"},
        headers=headers,
    )
    assert created.status_code == 201
    rid = created.json()["id"]

    updated = client.patch(
        f"/admin/realms/{rid}", json={"name": "Renamed Realm"}, headers=headers
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Renamed Realm"

    listed = client.get("/admin/realms", headers=headers).json()
    assert any(r["id"] == rid for r in listed)

    logs = client.get("/admin/audit-logs", headers=headers).json()
    assert logs["total"] >= 1

    assert client.delete(f"/admin/realms/{rid}", headers=headers).status_code == 204


def test_stats_include_new_fields(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    stats = client.get("/admin/stats", headers=headers).json()
    for key in (
        "active_learners",
        "inactive_learners",
        "admins",
        "pending_project_reviews",
        "xp_distributed",
        "recent_registrations_7d",
        "unpublished_lessons",
    ):
        assert key in stats


def test_nonadmin_cannot_access_new_routes(client, db_session, make_user, auth_headers):
    student = make_user(email="nonadmin2@example.com")
    headers = auth_headers(student)
    for path in (
        "/admin/users",
        "/admin/audit-logs",
        "/admin/realms",
    ):
        r = client.get(path, headers=headers)
        assert r.status_code == 403, (path, r.status_code)



def test_xp_deduct_clamps_to_zero(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    student = make_user(email="clamp@example.com")
    # give 10 xp
    client.post(
        f"/admin/users/{student.id}/xp/adjust",
        json={"amount": 10, "reason": "seed"},
        headers=headers,
    )
    # deduct more than balance
    r = client.post(
        f"/admin/users/{student.id}/xp/adjust",
        json={"amount": -100, "reason": "over"},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["xp"] == 0
    assert r.json()["amount"] == -10


def test_realm_delete_blocked_when_content_exists(client, db_session, make_user, auth_headers):
    admin, headers = _admin(make_user, auth_headers)
    from model import Realm, LearningTrack

    realm = Realm(name="R2", slug="r2", description="d", order_index=999)
    db_session.add(realm)
    db_session.commit()
    db_session.refresh(realm)

    track = LearningTrack(name="T2", slug="t2", description="d", order_index=1, realm_id=realm.id)
    db_session.add(track)
    db_session.commit()

    r = client.delete(f"/admin/realms/{realm.id}", headers=headers)
    assert r.status_code == 400

