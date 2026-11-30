"""The verified video catalogue and the script that attaches it to lessons."""

import datetime
import re

from model import LearningTrack, Lesson, LessonContent, Realm, TrackModule
from utils.content import PHASES
from utils.content.videos import VERIFIED_ON, VIDEOS
from utils.seed_videos import VIDEO_ORDER, attach_videos, renumber_lesson

ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def test_every_lesson_has_a_video():
    expected = {
        (phase_index, lesson_index)
        for phase_index, phase in enumerate(PHASES, start=1)
        for lesson_index, _lesson in enumerate(phase["lessons"], start=1)
    }

    assert set(VIDEOS) == expected
    assert len(VIDEOS) == 40


def test_video_metadata_is_real_and_consistent():
    for key, video in VIDEOS.items():
        identifier = video["video_id"]

        assert ID_PATTERN.match(identifier), key
        assert video["title"].strip(), key
        assert video["channel"].strip(), key
        assert video["note"].strip(), key


        for text in (video["title"], video["channel"], video["note"]):
            text.encode("utf-8")

        published = datetime.date.fromisoformat(video["published"])
        assert published >= datetime.date(2014, 1, 1), key
        assert published <= datetime.date.fromisoformat(VERIFIED_ON), key

        assert video["duration_seconds"] >= 60, key
        assert video["duration_seconds"] <= 20 * 60, key

        assert video["url"] == f"https://www.youtube.com/watch?v={identifier}"
        assert video["embed_url"] == f"https://www.youtube.com/embed/{identifier}"


def test_no_duplicate_videos():
    identifiers = [video["video_id"] for video in VIDEOS.values()]

    assert len(identifiers) == len(set(identifiers))


def _seeded_lesson(db):
    realm = Realm(
        name="Video Realm",
        slug="video-realm",
        description="realm",
        order_index=1,
    )
    db.add(realm)
    db.flush()

    track = LearningTrack(
        name="Frontend Development",
        slug="frontend",
        description="track",
        order_index=1,
        realm_id=realm.id,
    )
    db.add(track)
    db.flush()

    module = TrackModule(track_id=track.id, title="Phase 1", order_index=1)
    db.add(module)
    db.flush()

    lesson = Lesson(
        title="Introduction to HTML",
        content="body",
        order_index=1,
        realm_id=realm.id,
        module_id=module.id,
    )
    db.add(lesson)
    db.flush()

    for order in range(1, 14):
        db.add(
            LessonContent(
                lesson_id=lesson.id,
                content_type="text",
                order_index=order,
                title=f"Block {order}",
                body="body",
            )
        )

    db.commit()
    return track, lesson


def test_attach_inserts_the_video_and_shifts_later_blocks(db_session):
    track, lesson = _seeded_lesson(db_session)

    assert attach_videos(db_session, verbose=False) == 1

    rows = (
        db_session.query(LessonContent)
        .filter(LessonContent.lesson_id == lesson.id)
        .order_by(LessonContent.order_index)
        .all()
    )

    assert [row.order_index for row in rows] == list(range(1, 15))

    video = next(row for row in rows if row.content_type == "video")
    spec = VIDEOS[(1, 1)]

    assert video.order_index == VIDEO_ORDER
    assert video.video_url == spec["embed_url"]
    assert video.title == spec["title"]
    assert video.duration_seconds == spec["duration_seconds"]
    assert video.extra_data["watch_url"] == spec["url"]
    assert video.extra_data["channel"] == spec["channel"]


    later = [row for row in rows if row.order_index > VIDEO_ORDER]
    assert [row.title for row in later[:2]] == ["Block 7", "Block 8"]


def test_attach_is_idempotent(db_session):
    track, lesson = _seeded_lesson(db_session)

    assert attach_videos(db_session, verbose=False) == 1
    assert attach_videos(db_session, verbose=False) == 0

    videos = (
        db_session.query(LessonContent)
        .filter(
            LessonContent.lesson_id == lesson.id,
            LessonContent.content_type == "video",
        )
        .all()
    )
    assert len(videos) == 1


def test_attach_leaves_an_existing_video_untouched(db_session):
    track, lesson = _seeded_lesson(db_session)

    db_session.add(
        LessonContent(
            lesson_id=lesson.id,
            content_type="video",
            order_index=20,
            title="Administrator's own pick",
            video_url="https://www.youtube.com/embed/aaaaaaaaaaa",
        )
    )
    db_session.commit()

    assert attach_videos(db_session, verbose=False) == 0

    rows = (
        db_session.query(LessonContent)
        .filter(LessonContent.lesson_id == lesson.id)
        .all()
    )
    assert [row.title for row in rows if row.content_type == "video"] == [
        "Administrator's own pick"
    ]


def test_renumber_closes_gaps_and_keeps_order(db_session):
    realm = Realm(
        name="Gap Realm", slug="gap-realm", description="r", order_index=1
    )
    db_session.add(realm)
    db_session.flush()

    lesson = Lesson(
        title="Gappy", content="body", order_index=1, realm_id=realm.id
    )
    db_session.add(lesson)
    db_session.flush()

    for position, order in enumerate([1, 2, 6, 9], start=1):
        db_session.add(
            LessonContent(
                lesson_id=lesson.id,
                content_type="text",
                order_index=order,
                title=f"Block {position}",
                body="body",
            )
        )

    db_session.commit()
    renumber_lesson(db_session, lesson)

    rows = sorted(lesson.contents, key=lambda row: row.order_index)
    assert [row.order_index for row in rows] == [1, 2, 3, 4]
    assert [row.title for row in rows] == [
        "Block 1",
        "Block 2",
        "Block 3",
        "Block 4",
    ]


def test_attach_does_nothing_without_the_track(db_session):
    assert attach_videos(db_session, verbose=False) == 0


def test_the_video_reaches_the_lesson_api(
    client, db_session, make_user, auth_headers
):
    track, lesson = _seeded_lesson(db_session)
    attach_videos(db_session, verbose=False)

    user = make_user(email="watcher@example.com")
    body = client.get(
        f"/lessons/{lesson.id}", headers=auth_headers(user)
    ).json()

    block = next(
        item for item in body["activities"] if item["type"] == "video"
    )
    spec = VIDEOS[(1, 1)]

    assert block["video_url"] == spec["embed_url"]
    assert block["duration_seconds"] == spec["duration_seconds"]
    assert block["title"] == spec["title"]
