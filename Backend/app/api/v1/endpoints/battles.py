from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.battle import BattleCompleteIn, BattleCreate, BattleOut
from app.schemas.common import ApiResponse, ok
from app.services.battle_service import BattleService

router = APIRouter()


@router.post("", response_model=ApiResponse[BattleOut], status_code=status.HTTP_201_CREATED)
def create_battle(body: BattleCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).create(user, body)))


@router.get("", response_model=ApiResponse[list[BattleOut]])
def list_battles(status_filter: str | None = Query(None, alias="status"), p: Pagination = Depends(pagination),
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = BattleService(db).list(user, p.page, p.page_size, status_filter)
    return ok([BattleOut.model_validate(b) for b in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/{battle_id}", response_model=ApiResponse[BattleOut])
def get_battle(battle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).get(user, battle_id)))


@router.post("/{battle_id}/start", response_model=ApiResponse[BattleOut])
def start_battle(battle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).start(user, battle_id)))


@router.post("/{battle_id}/complete", response_model=ApiResponse[BattleOut])
def complete_battle(battle_id: int, body: BattleCompleteIn, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return ok(BattleOut.model_validate(BattleService(db).complete(user, battle_id, body)))
