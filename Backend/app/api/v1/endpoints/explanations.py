from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.strategy import StrategyExplanationOut
from app.services.strategy_service import StrategyService

router = APIRouter()


@router.get("", response_model=ApiResponse[list[StrategyExplanationOut]])
def list_explanations(strategy_id: int | None = Query(None), user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    items = StrategyService(db).list_explanations(user, strategy_id)
    return ok([StrategyExplanationOut.model_validate(e) for e in items])


@router.get("/strategy/{strategy_id}", response_model=ApiResponse[list[StrategyExplanationOut]])
def strategy_explanations(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = StrategyService(db).explanations_for_strategy(user, strategy_id)
    return ok([StrategyExplanationOut.model_validate(e) for e in items])


@router.get("/{explanation_id}", response_model=ApiResponse[StrategyExplanationOut])
def get_explanation(explanation_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(StrategyExplanationOut.model_validate(StrategyService(db).get_explanation(user, explanation_id)))
