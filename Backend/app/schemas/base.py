from datetime import datetime

from pydantic import BaseModel, Field

from app.integrations.vision.base import KnownDefense
from app.schemas.common import ORMModel, TimestampedOut


class EnemyBaseCreate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    town_hall_level: int = Field(ge=1, le=17)
    known_defenses: list[KnownDefense] = Field(default_factory=list)
    additional_info: dict = Field(default_factory=dict)
    notes: str | None = None


class EnemyBaseUpdate(BaseModel):
    name: str | None = None
    town_hall_level: int | None = Field(default=None, ge=1, le=17)
    known_defenses: list[KnownDefense] | None = None
    additional_info: dict | None = None
    notes: str | None = None


class EnemyBaseOut(TimestampedOut):
    name: str | None
    town_hall_level: int
    image_path: str | None
    image_width: int | None
    image_height: int | None
    known_defenses: list
    additional_info: dict
    notes: str | None
    data_source: str
    image_url: str | None = None


class AnalysisRequest(BaseModel):
    enemy_base_id: int
    provider: str | None = Field(default=None, description="mock | manual | yolo (falls back to mock)")


class StructureOut(ORMModel):
    id: int
    structure_type: str
    category: str
    level: int | None
    x: float
    y: float
    width: float | None
    height: float | None
    confidence: float | None
    threat_level: str | None
    source: str


class BaseAnalysisOut(TimestampedOut):
    enemy_base_id: int
    status: str
    analyzer: str
    is_mock: bool
    image_metadata: dict
    entry_points: list
    threat_zones: list
    weaknesses: list
    attack_routes: list
    summary: str | None
    overall_confidence: float | None
    error_message: str | None
    structures: list[StructureOut] = []
    provenance_notice: str | None = None


class GameDataImport(BaseModel):
    """Player JSON export / manual payload in official-API-like shape."""

    payload: dict
    apply_to_profile: bool = True
    apply_to_village: bool = True


class GameDataSourceInfo(BaseModel):
    source: str
    reliability: str
    fetched_at: datetime
    notes: list[str] = []
