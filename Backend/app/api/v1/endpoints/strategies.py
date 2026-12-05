from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ok
from app.schemas.strategy import AttackStrategyCreate, AttackStrategyOut, AttackStrategyUpdate
from app.services.strategy_service import StrategyService

router = APIRouter()


@router.post("", response_model=ApiResponse[AttackStrategyOut], status_code=status.HTTP_201_CREATED)
def create_strategy(data: AttackStrategyCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AttackStrategyOut.model_validate(StrategyService(db).create(user, data)))


@router.get("", response_model=ApiResponse[list[AttackStrategyOut]])
def list_strategies(enemy_base_id: int | None = Query(None), p: Pagination = Depends(pagination),
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = StrategyService(db).list(user, p.page, p.page_size, enemy_base_id)
    return ok([AttackStrategyOut.model_validate(s) for s in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/{strategy_id}", response_model=ApiResponse[AttackStrategyOut])
def get_strategy(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AttackStrategyOut.model_validate(StrategyService(db).get(user, strategy_id)))


@router.patch("/{strategy_id}", response_model=ApiResponse[AttackStrategyOut])
def update_strategy(strategy_id: int, data: AttackStrategyUpdate, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return ok(AttackStrategyOut.model_validate(StrategyService(db).update(user, strategy_id, data)))


@router.post("/{strategy_id}/select", response_model=ApiResponse[AttackStrategyOut])
def select_strategy(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AttackStrategyOut.model_validate(StrategyService(db).select(user, strategy_id)))


@router.delete("/{strategy_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_strategy(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    StrategyService(db).delete(user, strategy_id)
