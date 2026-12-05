from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.user import (
    ArmyLevels,
    PlayerPreferenceIn,
    PlayerPreferenceOut,
    PlayerProfileCreate,
    PlayerProfileOut,
    PlayerProfileUpdate,
)
from app.services.user_service import PlayerService

router = APIRouter()


@router.post("/me", response_model=ApiResponse[PlayerProfileOut], status_code=status.HTTP_201_CREATED)
def create_profile(data: PlayerProfileCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(PlayerProfileOut.model_validate(PlayerService(db).create(user, data)))


@router.get("/me", response_model=ApiResponse[PlayerProfileOut])
def get_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(PlayerProfileOut.model_validate(PlayerService(db).get(user)))


@router.put("/me", response_model=ApiResponse[PlayerProfileOut])
@router.patch("/me", response_model=ApiResponse[PlayerProfileOut])
def update_profile(data: PlayerProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(PlayerProfileOut.model_validate(PlayerService(db).update(user, data)))


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    PlayerService(db).delete(user)


@router.get("/me/preferences", response_model=ApiResponse[PlayerPreferenceOut])
def get_preferences(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(PlayerPreferenceOut.model_validate(PlayerService(db).get(user).preferences))


@router.put("/me/preferences", response_model=ApiResponse[PlayerPreferenceOut])
def set_preferences(data: PlayerPreferenceIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(PlayerPreferenceOut.model_validate(PlayerService(db).set_preferences(user, data)))


@router.put("/me/army", response_model=ApiResponse[PlayerProfileOut])
def set_army(data: ArmyLevels, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Replace troop / spell / hero / siege levels."""
    return ok(PlayerProfileOut.model_validate(
        PlayerService(db).update(user, PlayerProfileUpdate(army_levels=data))
    ))
