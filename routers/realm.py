from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from auth.dependencies import get_current_user
from database import get_db
from model import Activity, LearningTrack, Realm, User
from schemes.realm import RealmMapOut, RealmOut, RealmSelect
from schemes.user import UserOut
from services.realm_service import (
    completed_lesson_ids,
    get_realm_map,
    realm_lock_reason,
)

router = APIRouter(prefix="/realms", tags=["Realms"])


@router.get("", response_model=list[RealmOut])
def list_realms(db: Session = Depends(get_db)):
    """The world catalogue, in map order."""
    return db.query(Realm).order_by(Realm.order_index).all()


@router.post("/select", response_model=UserOut)
def select_realm(
    data: RealmSelect,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    realm = db.get(Realm, data.realm_id)

    if realm is None:
        raise HTTPException(status_code=404, detail="Realm not found")


    reason = realm_lock_reason(
        db,
        realm,
        completed_lesson_ids(db, current_user.id),
    )

    if reason is not None:
        raise HTTPException(
            status_code=403,
            detail=f"Realm is locked ({reason})",
        )

    track = (
        db.query(LearningTrack)
        .filter(
            LearningTrack.realm_id == realm.id,
            LearningTrack.is_published.is_(True),
        )
        .order_by(LearningTrack.order_index, LearningTrack.id)
        .first()
    )

    current_user.current_realm_id = realm.id

    # Registering on the realm map is one write: the realm *and* its track are
    # stored together, so the choice can never be half-saved.
    if track is not None:
        current_user.selected_track_id = track.id

    db.add(Activity(
        user_id=current_user.id,
        type="realm_selected",
        message=f"{current_user.full_name} entered the {realm.name} realm!",
    ))
    db.commit()
    db.refresh(current_user)

    return current_user


@router.get("/map", response_model=RealmMapOut)
def current_realm_map(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """The map of the realm the player is currently in."""
    if current_user.current_realm_id is None:
        raise HTTPException(status_code=400, detail="Choose a realm first")

    realm = db.get(Realm, current_user.current_realm_id)

    if realm is None:
        raise HTTPException(status_code=404, detail="Realm not found")

    return get_realm_map(db, current_user.id, realm)


@router.get("/{realm_id}/map", response_model=RealmMapOut)
def realm_map(
    realm_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """The map of any realm, so a closed realm can be shown as closed."""
    realm = db.get(Realm, realm_id)

    if realm is None:
        raise HTTPException(status_code=404, detail="Realm not found")

    return get_realm_map(db, current_user.id, realm)
