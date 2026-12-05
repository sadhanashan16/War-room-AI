from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ok
from app.schemas.strategy import AgentExecutionOut, AttackStrategyOut, WarRoomRunIn
from app.services.war_room_service import WarRoomService

router = APIRouter()


@router.post("/war-room/run", response_model=ApiResponse[dict], status_code=status.HTTP_201_CREATED)
def run_war_room(body: WarRoomRunIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Execute the LangGraph multi-agent workflow (Scout -> Strategist -> Critic -> Chief Reviewer)."""
    execution, strategy = WarRoomService(db).run(user, body)
    return ok({
        "execution": AgentExecutionOut.model_validate(execution),
        "strategy": AttackStrategyOut.model_validate(strategy),
    })


@router.get("/executions", response_model=ApiResponse[list[AgentExecutionOut]])
def list_executions(p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    items, total = WarRoomService(db).list_executions(user, p.page, p.page_size)
    return ok([AgentExecutionOut.model_validate(e) for e in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/executions/{execution_id}", response_model=ApiResponse[AgentExecutionOut])
def get_execution(execution_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(AgentExecutionOut.model_validate(WarRoomService(db).get_execution(user, execution_id)))
