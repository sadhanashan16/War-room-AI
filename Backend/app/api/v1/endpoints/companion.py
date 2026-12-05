from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.battle import NotificationCreate, NotificationOut, NotificationUpdate
from app.schemas.common import ApiResponse, ok
from app.services.companion_service import CompanionService

router = APIRouter()


@router.get("/notifications", response_model=ApiResponse[list[NotificationOut]])
def list_notifications(battle_id: int | None = Query(None), unread_only: bool = Query(False),
                       p: Pagination = Depends(pagination), user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    items, total = CompanionService(db).list(user, p.page, p.page_size, battle_id, unread_only)
    return ok([NotificationOut.model_validate(n) for n in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.post("/notifications", response_model=ApiResponse[NotificationOut], status_code=status.HTTP_201_CREATED)
def create_notification(body: NotificationCreate, user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    return ok(NotificationOut.model_validate(CompanionService(db).create(user.id, body)))


@router.patch("/notifications/{notification_id}", response_model=ApiResponse[NotificationOut])
def update_notification(notification_id: int, body: NotificationUpdate, user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    return ok(NotificationOut.model_validate(CompanionService(db).update(user, notification_id, body)))


@router.post("/notifications/read-all", response_model=ApiResponse[dict])
def read_all(battle_id: int | None = Query(None), user: User = Depends(get_current_user),
             db: Session = Depends(get_db)):
    count = CompanionService(db).mark_all_read(user, battle_id)
    return ok({"marked_read": count})


@router.delete("/notifications/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notification(notification_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    CompanionService(db).delete(user, notification_id)
