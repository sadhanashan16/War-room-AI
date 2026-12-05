from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.village import ItemKind, ResourcesIn, StartUpgradeIn, VillageIn, VillageItemIn, VillageOut
from app.services.village_service import VillageService

router = APIRouter()


def _out(v) -> VillageOut:
    o = VillageOut.model_validate(v)
    o.active_upgrades = VillageService.active_upgrades(v)
    return o


@router.put("", response_model=ApiResponse[VillageOut])
def upsert_village(body: VillageIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_out(VillageService(db).upsert(user, body)))


@router.get("", response_model=ApiResponse[VillageOut])
def get_village(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_out(VillageService(db).get(user)))


@router.patch("/resources", response_model=ApiResponse[VillageOut])
def update_resources(body: ResourcesIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_out(VillageService(db).update_resources(user, body)))


@router.post("/items/{kind}", response_model=ApiResponse[dict], status_code=status.HTTP_201_CREATED)
def add_item(kind: ItemKind, body: VillageItemIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = VillageService(db).add_item(user, kind, body)
    return ok({"id": obj.id, "kind": kind, "name": obj.name, "level": obj.level})


@router.put("/items/{kind}/{item_id}", response_model=ApiResponse[dict])
def update_item(kind: ItemKind, item_id: int, body: VillageItemIn, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    obj = VillageService(db).update_item(user, kind, item_id, body)
    return ok({"id": obj.id, "kind": kind, "name": obj.name, "level": obj.level})


@router.delete("/items/{kind}/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(kind: ItemKind, item_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    VillageService(db).delete_item(user, kind, item_id)


@router.post("/upgrades/start", response_model=ApiResponse[dict])
def start_upgrade(body: StartUpgradeIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    obj = VillageService(db).start_upgrade(user, body)
    return ok({"id": obj.id, "name": obj.name, "is_upgrading": obj.is_upgrading,
               "upgrade_completes_at": obj.upgrade_completes_at})


@router.get("/history", response_model=ApiResponse[list[dict]])
def village_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(VillageService(db).history(user))
