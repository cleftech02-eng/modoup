"""Attach the verified YouTube videos to lessons that were seeded earlier.

``utils.seed_frontend`` builds a lesson with its video already in place. This
module is for databases seeded before the videos existed: it inserts the video
block at position 7 (right after the key terminology) and shifts the later
blocks down by one, keeping every lesson in a sensible reading order.

Idempotent and non-destructive:
* a lesson that already has a video block is left alone, so an administrator's
  own video is never overwritten;
* no other content, quiz, exercise or progress row is touched.

Run with ``python -m utils.seed_videos``.
"""

from database import SessionLocal
from model import LearningTrack, LessonContent
from utils.content.videos import VIDEOS

TRACK_SLUG = "frontend"
VIDEO_ORDER = 7


SHIFT = 1000


def renumber_lesson(db, lesson) -> None:
    """Close gaps so a lesson's blocks read 1, 2, 3... with no holes."""
    rows = sorted(lesson.contents, key=lambda row: row.order_index)


    offset = max(row.order_index for row in rows) + SHIFT

    for position, row in enumerate(rows, start=1):
        row.order_index = offset + position

    db.flush()

    for position, row in enumerate(rows, start=1):
        row.order_index = position

    db.flush()


def _video_block(lesson_id: int, spec: dict) -> LessonContent:
    return LessonContent(
        lesson_id=lesson_id,
        content_type="video",
        order_index=VIDEO_ORDER,
        is_published=True,
        title=spec["title"],
        description=spec["note"],
        body=f"{spec['channel']} · published {spec['published']}",
        video_url=spec["embed_url"],
        duration_seconds=spec["duration_seconds"],
        extra_data={
            "watch_url": spec["url"],
            "channel": spec["channel"],
            "published": spec["published"],
        },
    )


def attach_videos(db, verbose: bool = True) -> int:
    """Insert missing video blocks. Returns how many were added."""
    track = (
        db.query(LearningTrack).filter(LearningTrack.slug == TRACK_SLUG).first()
    )

    if track is None:
        if verbose:
            print("No Frontend Development track found; nothing to do.")
        return 0

    added = 0

    for module in sorted(track.modules, key=lambda row: row.order_index):
        lessons = sorted(module.lessons, key=lambda row: row.order_index)

        for index, lesson in enumerate(lessons, start=1):
            spec = VIDEOS.get((module.order_index, index))

            if not spec:
                continue

            contents = list(lesson.contents)
            has_video = any(row.content_type == "video" for row in contents)

            if not has_video:
                for row in contents:
                    if row.order_index >= VIDEO_ORDER:
                        row.order_index += SHIFT

                db.flush()
                lesson.contents.append(_video_block(lesson.id, spec))
                db.flush()
                added += 1

            renumber_lesson(db, lesson)

    db.commit()

    if verbose:
        print(f"Attached {added} verified lesson videos.")

    return added


if __name__ == "__main__":
    session = SessionLocal()
    try:
        attach_videos(session)
    finally:
        session.close()
