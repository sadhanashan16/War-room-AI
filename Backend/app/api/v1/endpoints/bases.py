from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import Pagination, get_current_user, pagination
from app.database.session import get_db
from app.models import User
from app.repositories import page_meta
from app.schemas.base import EnemyBaseCreate, EnemyBaseOut, EnemyBaseUpdate
from app.schemas.common import ApiResponse, ok
from app.services.base_service import BaseService

router = APIRouter()


def _out(b) -> EnemyBaseOut:
    o = EnemyBaseOut.model_validate(b)
    if b.image_path:
        o.image_url = f"/api/v1/bases/{b.id}/image"
    return o


@router.post("", response_model=ApiResponse[EnemyBaseOut], status_code=status.HTTP_201_CREATED)
def create_base(data: EnemyBaseCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Register an enemy base with TH level and any known defenses (normalized coords optional)."""
    return ok(_out(BaseService(db).create(user, data)))


@router.get("", response_model=ApiResponse[list[EnemyBaseOut]])
def list_bases(town_hall_level: int | None = Query(None), p: Pagination = Depends(pagination),
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = BaseService(db).list(user, p.page, p.page_size, town_hall_level)
    return ok([_out(b) for b in items], {"pagination": page_meta(p.page, p.page_size, total)})


@router.get("/{base_id}", response_model=ApiResponse[EnemyBaseOut])
def get_base(base_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_out(BaseService(db).get(user, base_id)))


@router.patch("/{base_id}", response_model=ApiResponse[EnemyBaseOut])
@router.put("/{base_id}", response_model=ApiResponse[EnemyBaseOut])
def update_base(base_id: int, data: EnemyBaseUpdate, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    return ok(_out(BaseService(db).update(user, base_id, data)))


@router.delete("/{base_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_base(base_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    BaseService(db).delete(user, base_id)


@router.post("/{base_id}/image", response_model=ApiResponse[EnemyBaseOut])
async def upload_image(base_id: int, file: UploadFile = File(...), user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    """Upload enemy base screenshot (PNG/JPEG/WEBP, size-limited, magic-byte validated)."""
    data = await file.read()
    return ok(_out(BaseService(db).attach_image(user, base_id, data, file.content_type)))


@router.get("/{base_id}/image", response_class=FileResponse)
def get_image(base_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return FileResponse(BaseService(db).image_file(user, base_id))
