from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ok
from app.schemas.upgrade import ScheduleItemIn, SchedulePlanIn, UpgradeRecommendationOut, UpgradeScheduleOut
from app.services.upgrade_service import UpgradeService

router = APIRouter()


@router.post("/priorities/generate", response_model=ApiResponse[list[UpgradeRecommendationOut]],
             status_code=status.HTTP_201_CREATED)
def generate_priorities(limit: int = Query(10, ge=1, le=30), user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    return ok([UpgradeRecommendationOut.model_validate(r) for r in UpgradeService(db).generate_priorities(user, limit)])


@router.get("/priorities", response_model=ApiResponse[list[UpgradeRecommendationOut]])
def list_priorities(p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    items, total = UpgradeService(db).list_recommendations(user, p.page, p.page_size)
    return ok([UpgradeRecommendationOut.model_validate(r) for r in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.post("/schedule/plan", response_model=ApiResponse[list[UpgradeScheduleOut]],
             status_code=status.HTTP_201_CREATED)
def plan_schedule(body: SchedulePlanIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok([UpgradeScheduleOut.model_validate(s) for s in UpgradeService(db).generate_schedule(user, body)])


@router.post("/schedule", response_model=ApiResponse[UpgradeScheduleOut], status_code=status.HTTP_201_CREATED)
def add_schedule_item(body: ScheduleItemIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(UpgradeScheduleOut.model_validate(UpgradeService(db).add_schedule_item(user, body)))


@router.get("/schedule", response_model=ApiResponse[list[UpgradeScheduleOut]])
def list_schedule(p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    items, total = UpgradeService(db).list_schedule(user, p.page, p.page_size)
    return ok([UpgradeScheduleOut.model_validate(s) for s in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.delete("/schedule/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(schedule_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    UpgradeService(db).delete_schedule(user, schedule_id)
