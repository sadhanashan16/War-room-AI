from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.battle import BattleEventIn, BattleOut, StepProgressUpdateIn
from app.schemas.common import ApiResponse, ok
from app.services.battle_service import BattleService

router = APIRouter()


@router.get("/{battle_id}", response_model=ApiResponse[BattleOut])
def get_progress(battle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).get(user, battle_id)))


@router.patch("/{battle_id}/steps/{step_number}", response_model=ApiResponse[BattleOut])
def update_step_progress(battle_id: int, step_number: int, body: StepProgressUpdateIn,
                         user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).update_step(user, battle_id, step_number, body)))


@router.post("/{battle_id}/events", response_model=ApiResponse[BattleOut])
def log_event(battle_id: int, body: BattleEventIn, user: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).report_event(user, battle_id, body)))
