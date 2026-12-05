from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.common import ApiResponse, ok
from app.services.memory_service import MemoryCreate, MemoryOut, MemoryService, MemoryUpdate

router = APIRouter()


@router.post("", response_model=ApiResponse[MemoryOut], status_code=status.HTTP_201_CREATED)
def create_memory(body: MemoryCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(MemoryOut.model_validate(MemoryService(db).create(user, body)))


@router.get("", response_model=ApiResponse[list[MemoryOut]])
def list_memories(memory_type: str | None = Query(None), p: Pagination = Depends(pagination),
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = MemoryService(db).list(user, memory_type, p.page, p.page_size)
    return ok([MemoryOut.model_validate(m) for m in items],
              {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/search", response_model=ApiResponse[dict])
def search_memories(q: str = Query(..., min_length=1), memory_type: str | None = Query(None),
                    limit: int = Query(10, ge=1, le=50), user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return ok(MemoryService(db).search(user, q, memory_type, limit))


@router.get("/{memory_id}", response_model=ApiResponse[MemoryOut])
def get_memory(memory_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(MemoryOut.model_validate(MemoryService(db).get(user, memory_id)))


@router.patch("/{memory_id}", response_model=ApiResponse[MemoryOut])
def update_memory(memory_id: int, body: MemoryUpdate, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    return ok(MemoryOut.model_validate(MemoryService(db).update(user, memory_id, body)))


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(memory_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    MemoryService(db).delete(user, memory_id)
