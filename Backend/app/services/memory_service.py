"""Unified memory service: PostgreSQL primary store + optional ChromaDB semantic search."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.memory.postgres_memory import PostgresMemoryStore
from app.memory.vector_memory import VectorMemoryStore
from app.models import PlayerMemory, User
from app.schemas.common import TimestampedOut


class MemoryCreate(BaseModel):
    memory_type: str = Field(default="note", max_length=30)
    content: str
    tags: list[str] = Field(default_factory=list)
    meta: dict = Field(default_factory=dict)
    battle_id: int | None = None
    strategy_id: int | None = None
    source: str = Field(default="system", max_length=30)
    verified: bool = False
    importance: float = Field(default=0.5, ge=0.0, le=1.0)


class MemoryUpdate(BaseModel):
    content: str | None = None
    tags: list[str] | None = None
    meta: dict | None = None
    verified: bool | None = None
    importance: float | None = Field(default=None, ge=0.0, le=1.0)


class MemoryOut(TimestampedOut):
    memory_type: str
    content: str
    tags: list
    meta: dict
    battle_id: int | None
    strategy_id: int | None
    source: str
    verified: bool
    importance: float
    vector_id: str | None


class MemoryService:
    def __init__(self, db: Session, vector_store: VectorMemoryStore | None = None):
        self.db = db
        self.pg = PostgresMemoryStore(db)
        self.vec = vector_store or VectorMemoryStore()

    def create(self, user: User, data: MemoryCreate) -> PlayerMemory:
        vec_id = f"u{user.id}_{uuid.uuid4().hex}"
        mem = self.pg.create(user.id, vector_id=vec_id, **data.model_dump())
        self.vec.upsert(vec_id, user.id, data.content, {"memory_type": data.memory_type, "memory_id": mem.id})
        return mem

    def get(self, user: User, memory_id: int) -> PlayerMemory:
        return self.pg.get(user.id, memory_id)

    def list(self, user: User, memory_type: str | None = None, page: int = 1, page_size: int = 20):
        return self.pg.list(user.id, memory_type, page, page_size)

    def update(self, user: User, memory_id: int, data: MemoryUpdate) -> PlayerMemory:
        mem = self.pg.update(user.id, memory_id, data.model_dump(exclude_unset=True))
        if mem.vector_id:
            self.vec.upsert(mem.vector_id, user.id, mem.content, {"memory_type": mem.memory_type, "memory_id": mem.id})
        return mem

    def delete(self, user: User, memory_id: int) -> None:
        mem = self.get(user, memory_id)
        if mem.vector_id:
            self.vec.delete(mem.vector_id)
        self.pg.delete(user.id, memory_id)

    def search(self, user: User, query: str, memory_type: str | None = None, limit: int = 10) -> dict:
        pg_hits = self.pg.keyword_search(user.id, query, memory_type, limit)
        vec_hits = self.vec.search(user.id, query, limit, memory_type)
        return {
            "query": query,
            "chroma_enabled": self.vec.available,
            "postgres_matches": [MemoryOut.model_validate(m) for m in pg_hits],
            "semantic_matches": vec_hits,
            "note": "Retrieved memories are historical/contextual; verify source & verified flag before treating as game facts.",
        }
