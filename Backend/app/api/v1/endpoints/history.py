from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.battle import AttackHistoryOut
from app.schemas.common import ApiResponse, ok
from app.services.battle_service import BattleService

router = APIRouter()


@router.get("", response_model=ApiResponse[list[AttackHistoryOut]])
def list_history(
    result: str | None = Query(None),
    attack_style: str | None = Query(None),
    strategy_name: str | None = Query(None),
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    p: Pagination = Depends(pagination),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = BattleService(db).list_history(
        user, p.page, p.page_size, result=result, attack_style=attack_style,
        strategy_name=strategy_name, date_from=date_from, date_to=date_to,
    )
    return ok([AttackHistoryOut.model_validate(h) for h in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/{history_id}", response_model=ApiResponse[AttackHistoryOut])
def get_history(history_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AttackHistoryOut.model_validate(BattleService(db).get_history(user, history_id)))
