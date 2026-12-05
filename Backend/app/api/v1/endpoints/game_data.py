from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.base import GameDataImport
from app.schemas.common import ApiResponse, ok
from app.services.game_data_service import GameDataService

router = APIRouter()


@router.get("/capabilities", response_model=ApiResponse[dict])
def capabilities(_: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """What data sources are available and what the official API does NOT provide."""
    return ok(GameDataService(db).capabilities())


@router.get("/players/{tag}", response_model=ApiResponse[dict])
def lookup_player(tag: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Official API player lookup (requires COC_API_TOKEN). Tag may omit '#'."""
    return ok(GameDataService(db).lookup_player(tag))


@router.get("/clans/{tag}", response_model=ApiResponse[dict])
def lookup_clan(tag: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(GameDataService(db).lookup_clan(tag))


@router.get("/clans/{tag}/current-war", response_model=ApiResponse[dict])
def current_war(tag: str, _: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(GameDataService(db).current_war(tag))


@router.post("/sync/{tag}", response_model=ApiResponse[dict])
def sync_profile(tag: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create/update the player profile from the official API."""
    return ok(GameDataService(db).sync_profile(user, tag))


@router.post("/import", response_model=ApiResponse[dict])
def import_json(body: GameDataImport, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Import a player JSON export (official-API shape or native shape) into profile and village."""
    return ok(GameDataService(db).import_json(user, body.payload, body.apply_to_profile, body.apply_to_village))


@router.post("/screenshots", response_model=ApiResponse[dict], status_code=status.HTTP_201_CREATED)
async def upload_screenshot(
    file: UploadFile = File(...), purpose: str = Form("village"),
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    """Store a village/profile screenshot for later (model-based) extraction."""
    data = await file.read()
    return ok(GameDataService(db).store_screenshot(user, data, file.content_type, purpose))
