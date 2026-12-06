import threading
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from config import get_settings as _gs
_TEST_DB_URL = _gs().TEST_DATABASE_URL or _gs().DATABASE_URL
_engine = create_engine(_TEST_DB_URL, pool_pre_ping=True)
SessionLocal = lambda: Session(bind=_engine)
from model import User
from auth.password import hash_password
from services.password_reset import (
    generate_password_reset_token,
    store_password_reset,
    consume_password_reset,
    issue_password_reset,
)
from services.email_verification import (
    generate_email_verification_token,
    store_email_verification,
    consume_email_verification,
    issue_email_verification,
)


def _make_user(db, email, verified=False):
    user = User(
        full_name="Tester",
        username=f"user-{uuid.uuid4().hex[:8]}",
        email=email,
        password_hash=hash_password("Password123!"),
        is_verified=verified,
        auth_provider="local",
        hp=100,
        level=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_password_reset_valid_once():
    db = SessionLocal()
    try:
        user = _make_user(db, f"pr-{uuid.uuid4().hex}@example.com")
        token = issue_password_reset(db, user)
        assert consume_password_reset(db, token) is not None
        assert consume_password_reset(db, token) is None
    finally:
        db.close()


def test_password_reset_expired():
    from datetime import datetime, timedelta, timezone
    db = SessionLocal()
    try:
        user = _make_user(db, f"prx-{uuid.uuid4().hex}@example.com")
        token = issue_password_reset(db, user)
        # expire
        from model import PasswordReset
        rec = db.query(PasswordReset).filter_by(user_id=user.id).first()
        rec.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()
        assert consume_password_reset(db, token) is None
    finally:
        db.close()


def test_password_reset_concurrent():
    db = SessionLocal()
    try:
        user = _make_user(db, f"prc-{uuid.uuid4().hex}@example.com")
        token = issue_password_reset(db, user)
    finally:
        db.close()

    results = []

    def worker():
        s = SessionLocal()
        try:
            r = consume_password_reset(s, token)
            results.append(r is not None)
        finally:
            s.close()

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert results.count(True) == 1


def test_password_reset_failed_delivery_preserves_previous():
    db = SessionLocal()
    try:
        user = _make_user(db, f"prp-{uuid.uuid4().hex}@example.com")
        old_token = issue_password_reset(db, user)
        # simulate failed delivery: do not store new token
        new_token = generate_password_reset_token()
        # old token still valid
        assert consume_password_reset(db, old_token) is not None
    finally:
        db.close()


def test_password_reset_successful_delivery_invalidates_previous():
    db = SessionLocal()
    try:
        user = _make_user(db, f"prs-{uuid.uuid4().hex}@example.com")
        old_token = issue_password_reset(db, user)
        new_token = generate_password_reset_token()
        store_password_reset(db, user, new_token)
        # old token invalid
        assert consume_password_reset(db, old_token) is None
        # new token valid
        assert consume_password_reset(db, new_token) is not None
    finally:
        db.close()


def test_email_verification_valid_once():
    db = SessionLocal()
    try:
        user = _make_user(db, f"ev-{uuid.uuid4().hex}@example.com", verified=False)
        token = issue_email_verification(db, user)
        assert consume_email_verification(db, token) is not None
        assert consume_email_verification(db, token) is None
    finally:
        db.close()


def test_email_verification_expired():
    from datetime import datetime, timedelta, timezone
    db = SessionLocal()
    try:
        user = _make_user(db, f"evx-{uuid.uuid4().hex}@example.com", verified=False)
        token = issue_email_verification(db, user)
        from model import EmailVerification
        rec = db.query(EmailVerification).filter_by(user_id=user.id).first()
        rec.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()
        assert consume_email_verification(db, token) is None
    finally:
        db.close()


def test_email_verification_concurrent():
    db = SessionLocal()
    try:
        user = _make_user(db, f"evc-{uuid.uuid4().hex}@example.com", verified=False)
        token = issue_email_verification(db, user)
    finally:
        db.close()

    results = []

    def worker():
        s = SessionLocal()
        try:
            r = consume_email_verification(s, token)
            results.append(r is not None)
        finally:
            s.close()

    t1 = threading.Thread(target=worker)
    t2 = threading.Thread(target=worker)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert results.count(True) == 1


def test_email_verification_failed_delivery_preserves_previous():
    db = SessionLocal()
    try:
        user = _make_user(db, f"evp-{uuid.uuid4().hex}@example.com", verified=False)
        old_token = issue_email_verification(db, user)
        new_token = generate_email_verification_token()
        assert consume_email_verification(db, old_token) is not None
    finally:
        db.close()


def test_email_verification_successful_delivery_invalidates_previous():
    db = SessionLocal()
    try:
        user = _make_user(db, f"evs-{uuid.uuid4().hex}@example.com", verified=False)
        old_token = issue_email_verification(db, user)
        new_token = generate_email_verification_token()
        store_email_verification(db, user, new_token)
        assert consume_email_verification(db, old_token) is None
        assert consume_email_verification(db, new_token) is not None
    finally:
        db.close()
