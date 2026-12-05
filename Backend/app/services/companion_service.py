"""Battle Companion Popup notification engine."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Notification, User
from app.repositories import Repository
from app.schemas.battle import NotificationCreate, NotificationUpdate


class CompanionService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = Repository(Notification, db)

    def create(self, user_id: int, data: NotificationCreate, source: str = "rule_based") -> Notification:
        return self.repo.create(user_id=user_id, source=source, **data.model_dump())

    def notify(
        self, user_id: int, *, category: str, title: str, message: str,
        priority: str = "medium", explanation: str | None = None,
        battle_id: int | None = None, strategy_id: int | None = None,
        step_number: int | None = None, source: str = "rule_based",
    ) -> Notification:
        return self.repo.create(
            user_id=user_id, battle_id=battle_id, strategy_id=strategy_id,
            category=category, priority=priority, title=title, message=message,
            explanation=explanation, step_number=step_number, source=source,
        )

    def list(self, user: User, page: int, page_size: int, battle_id: int | None = None, unread_only: bool = False):
        filters = []
        if battle_id is not None:
            filters.append(Notification.battle_id == battle_id)
        if unread_only:
            filters.append(Notification.is_read.is_(False))
        return self.repo.list_owned(user.id, filters=filters, page=page, page_size=page_size)

    def get(self, user: User, notif_id: int) -> Notification:
        return self.repo.get_owned(notif_id, user.id)

    def update(self, user: User, notif_id: int, data: NotificationUpdate) -> Notification:
        n = self.get(user, notif_id)
        return self.repo.update(n, data.model_dump(exclude_unset=True))

    def mark_all_read(self, user: User, battle_id: int | None = None) -> int:
        stmt = select(Notification).where(Notification.user_id == user.id, Notification.is_read.is_(False))
        if battle_id is not None:
            stmt = stmt.where(Notification.battle_id == battle_id)
        items = list(self.db.scalars(stmt).all())
        for n in items:
            n.is_read = True
        self.db.flush()
        return len(items)

    def delete(self, user: User, notif_id: int) -> None:
        self.repo.delete(self.get(user, notif_id))
