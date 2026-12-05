from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.intelligence import BehaviorProfileOut
from app.services.intelligence_service import IntelligenceService

router = APIRouter()


@router.post("/analyze", response_model=ApiResponse[BehaviorProfileOut], status_code=status.HTTP_201_CREATED)
def analyze_behavior(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BehaviorProfileOut.model_validate(IntelligenceService(db).analyze_behavior(user)))


@router.get("/profile", response_model=ApiResponse[BehaviorProfileOut | None])
def latest_behavior(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = IntelligenceService(db).latest_behavior(user)
    return ok(BehaviorProfileOut.model_validate(prof) if prof else None)


@router.get("/history", response_model=ApiResponse[list[BehaviorProfileOut]])
def behavior_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok([BehaviorProfileOut.model_validate(p) for p in IntelligenceService(db).behavior_history(user)])
