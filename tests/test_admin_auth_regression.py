ADMIN_ROUTES = [
    ("GET", "/admin/tracks"),
    ("POST", "/admin/tracks"),
    ("GET", "/admin/tracks/1"),
    ("PATCH", "/admin/tracks/1"),
    ("DELETE", "/admin/tracks/1"),
    ("GET", "/admin/tracks/1/modules"),
    ("POST", "/admin/tracks/1/modules"),
    ("PATCH", "/admin/modules/1"),
    ("DELETE", "/admin/modules/1"),
    ("GET", "/admin/modules/1/lessons"),
    ("POST", "/admin/modules/1/lessons"),
    ("GET", "/admin/lessons/1"),
    ("PATCH", "/admin/lessons/1"),
    ("DELETE", "/admin/lessons/1"),
    ("GET", "/admin/lessons/1/contents"),
    ("POST", "/admin/lessons/1/contents"),
    ("PATCH", "/admin/contents/1"),
    ("DELETE", "/admin/contents/1"),
    ("POST", "/admin/lessons/1/quizzes"),
    ("POST", "/admin/modules/1/exam"),
    ("GET", "/admin/quizzes/1"),
    ("PATCH", "/admin/quizzes/1"),
    ("DELETE", "/admin/quizzes/1"),
    ("POST", "/admin/quizzes/1/questions"),
    ("PATCH", "/admin/questions/1"),
    ("DELETE", "/admin/questions/1"),
    ("POST", "/admin/questions/1/options"),
    ("PATCH", "/admin/options/1"),
    ("DELETE", "/admin/options/1"),
    ("GET", "/admin/exercises"),
    ("POST", "/admin/lessons/1/exercises"),
    ("PATCH", "/admin/exercises/1"),
    ("DELETE", "/admin/exercises/1"),
    ("GET", "/admin/projects"),
    ("POST", "/admin/projects"),
    ("PATCH", "/admin/projects/1"),
    ("DELETE", "/admin/projects/1"),
    ("GET", "/admin/badges"),
    ("POST", "/admin/badges"),
    ("PATCH", "/admin/badges/1"),
    ("DELETE", "/admin/badges/1"),
    ("GET", "/admin/project-submissions"),
    ("PATCH", "/admin/project-submissions/1"),
    ("GET", "/admin/quizzes/1/attempts"),
    ("GET", "/admin/students"),
    ("GET", "/admin/students/1/progress"),
    ("GET", "/admin/stats"),
    ("POST", "/admin/recovery/issue"),
    ("POST", "/admin/announcements"),
]


def test_unauthenticated_gets_401(client):
    for method, path in ADMIN_ROUTES:
        r = client.request(method, path)
        assert r.status_code == 401, (method, path, r.status_code)


def test_nonadmin_gets_403(client, db_session, make_user, auth_headers):
    user = make_user(email="nonadmin-regression@example.com")
    headers = auth_headers(user)
    for method, path in ADMIN_ROUTES:
        r = client.request(method, path, headers=headers)
        assert r.status_code == 403, (method, path, r.status_code)
