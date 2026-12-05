"""PostgreSQL primary memory store (source of truth for player memories)."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PlayerMemory
from app.repositories import Repository


class PostgresMemoryStore:
    def __init__(self, db: Session):
        self.db = db
        self.repo = Repository(PlayerMemory, db)

    def create(self, user_id: int, **kwargs) -> PlayerMemory:
        return self.repo.create(user_id=user_id, **kwargs)

    def get(self, user_id: int, memory_id: int) -> PlayerMemory:
        return self.repo.get_owned(memory_id, user_id)

    def update(self, user_id: int, memory_id: int, data: dict) -> PlayerMemory:
        mem = self.get(user_id, memory_id)
        return self.repo.update(mem, data)

    def delete(self, user_id: int, memory_id: int) -> None:
        self.repo.delete(self.get(user_id, memory_id))

    def list(self, user_id: int, memory_type: str | None = None, page: int = 1, page_size: int = 20):
        filters = [PlayerMemory.memory_type == memory_type] if memory_type else []
        return self.repo.list_owned(user_id, filters=filters, page=page, page_size=page_size)

    def keyword_search(self, user_id: int, query: str, memory_type: str | None = None, limit: int = 10) -> list[PlayerMemory]:
        stmt = select(PlayerMemory).where(
            PlayerMemory.user_id == user_id,
            PlayerMemory.content.ilike(f"%{query}%"),
        )
        if memory_type:
            stmt = stmt.where(PlayerMemory.memory_type == memory_type)
        return list(self.db.scalars(stmt.order_by(PlayerMemory.importance.desc(), PlayerMemory.id.desc()).limit(limit)).all())
