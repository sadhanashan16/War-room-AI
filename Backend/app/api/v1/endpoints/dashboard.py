from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/war-room", response_model=ApiResponse[dict])
def war_room_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Consolidated Live War Room Control Dashboard payload."""
    return ok(DashboardService(db).get_war_room_dashboard(user))
