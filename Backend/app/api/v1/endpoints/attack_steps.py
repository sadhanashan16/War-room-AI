from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.battle import BattleEventIn, BattleOut, StepProgressUpdateIn
from app.schemas.common import ApiResponse, ok
from app.schemas.strategy import AttackStepOut
from app.services.battle_service import BattleService
from app.services.strategy_service import StrategyService

router = APIRouter()


@router.get("/strategy/{strategy_id}", response_model=ApiResponse[list[AttackStepOut]])
def steps_for_strategy(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    strat = StrategyService(db).get(user, strategy_id)
    return ok([AttackStepOut.model_validate(s) for s in strat.steps])


@router.get("/battles/{battle_id}/next", response_model=ApiResponse[dict])
def next_action(battle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleService(db).next_action(user, battle_id))


@router.post("/battles/{battle_id}/steps/{step_number}/complete", response_model=ApiResponse[BattleOut])
def complete_step(battle_id: int, step_number: int, body: StepProgressUpdateIn | None = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(
        BattleService(db).update_step(user, battle_id, step_number, body or StepProgressUpdateIn(status="completed"))
    ))


@router.post("/battles/{battle_id}/events", response_model=ApiResponse[BattleOut])
def report_unexpected(battle_id: int, body: BattleEventIn, user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).report_event(user, battle_id, body)))
