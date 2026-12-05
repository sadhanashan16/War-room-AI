"""Generic repository with user-scoped access helpers (user-level data isolation)."""
from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.database.session import Base

M = TypeVar("M", bound=Base)


class Repository(Generic[M]):
    def __init__(self, model: type[M], db: Session):
        self.model = model
        self.db = db

    def get(self, id_: int) -> M | None:
        return self.db.get(self.model, id_)

    def get_owned(self, id_: int, user_id: int) -> M:
        """Return the object only if it belongs to user_id; 404 otherwise (no existence leak)."""
        obj = self.db.get(self.model, id_)
        if obj is None or getattr(obj, "user_id", None) != user_id:
            raise NotFoundError(f"{self.model.__name__} {id_} not found")
        return obj

    def list_owned(
        self, user_id: int, *, filters: list | None = None, order_by: Any = None,
        page: int = 1, page_size: int = 20,
    ) -> tuple[list[M], int]:
        stmt = select(self.model).where(self.model.user_id == user_id)  # type: ignore[attr-defined]
        for f in filters or []:
            stmt = stmt.where(f)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        stmt = stmt.order_by(order_by if order_by is not None else self.model.id.desc())  # type: ignore[attr-defined]
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        return list(self.db.scalars(stmt).all()), total

    def add(self, obj: M) -> M:
        self.db.add(obj)
        self.db.flush()
        return obj

    def create(self, **kwargs) -> M:
        return self.add(self.model(**kwargs))

    def update(self, obj: M, data: dict) -> M:
        for k, v in data.items():
            setattr(obj, k, v)
        self.db.flush()
        return obj

    def delete(self, obj: M) -> None:
        self.db.delete(obj)
        self.db.flush()


def page_meta(page: int, page_size: int, total: int) -> dict:
    return {"page": page, "page_size": page_size, "total": total, "pages": (total + page_size - 1) // page_size}
