from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.strategy import (
    BlueprintAnnotationIn,
    BlueprintAnnotationOut,
    BlueprintCreate,
    BlueprintOut,
    BlueprintUpdate,
)
from app.services.blueprint_service import BlueprintService

router = APIRouter()


@router.post("", response_model=ApiResponse[BlueprintOut], status_code=status.HTTP_201_CREATED)
def create_blueprint(body: BlueprintCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BlueprintOut.model_validate(BlueprintService(db).create(user, body)))


@router.get("/strategy/{strategy_id}", response_model=ApiResponse[list[BlueprintOut]])
def by_strategy(strategy_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok([BlueprintOut.model_validate(b) for b in BlueprintService(db).by_strategy(user, strategy_id)])


@router.get("/{blueprint_id}", response_model=ApiResponse[BlueprintOut])
def get_blueprint(blueprint_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BlueprintOut.model_validate(BlueprintService(db).get(user, blueprint_id)))


@router.put("/{blueprint_id}", response_model=ApiResponse[BlueprintOut])
@router.patch("/{blueprint_id}", response_model=ApiResponse[BlueprintOut])
def update_blueprint(blueprint_id: int, body: BlueprintUpdate, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    return ok(BlueprintOut.model_validate(BlueprintService(db).update(user, blueprint_id, body)))


@router.post("/{blueprint_id}/annotations", response_model=ApiResponse[BlueprintAnnotationOut],
             status_code=status.HTTP_201_CREATED)
def add_annotation(blueprint_id: int, body: BlueprintAnnotationIn, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    return ok(BlueprintAnnotationOut.model_validate(BlueprintService(db).add_annotation(user, blueprint_id, body)))


@router.delete("/{blueprint_id}/annotations/{annotation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_annotation(blueprint_id: int, annotation_id: int, user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    BlueprintService(db).delete_annotation(user, blueprint_id, annotation_id)


@router.get("/{blueprint_id}/export", response_model=ApiResponse[dict])
def export_blueprint(blueprint_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(BlueprintService(db).export_json(user, blueprint_id))
