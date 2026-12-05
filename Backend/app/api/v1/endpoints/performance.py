from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.services.intelligence_service import IntelligenceService

router = APIRouter()


@router.get("/dashboard", response_model=ApiResponse[dict])
def performance_dashboard(save_snapshot: bool = Query(False), user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    """Analytics computed from actual stored attack_history records."""
    return ok(IntelligenceService(db).performance_summary(user, save_snapshot=save_snapshot))
