from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, TimestampedOut

ItemKind = Literal["building", "troop", "hero", "spell"]


class VillageItemIn(BaseModel):
    name: str = Field(max_length=60)
    level: int = Field(ge=0)
    max_level: int | None = Field(default=None, ge=1)
    category: str | None = None  # buildings only
    count: int | None = Field(default=None, ge=1)
    is_upgrading: bool = False
    upgrade_started_at: datetime | None = None
    upgrade_completes_at: datetime | None = None


class VillageItemOut(ORMModel):
    id: int
    name: str
    level: int
    max_level: int | None
    is_upgrading: bool
    upgrade_started_at: datetime | None
    upgrade_completes_at: datetime | None
    data_source: str


class BuildingOut(VillageItemOut):
    category: str
    count: int


class VillageIn(BaseModel):
    town_hall_level: int = Field(ge=1, le=17)
    builders_total: int = Field(default=5, ge=1, le=7)
    builders_available: int | None = Field(default=None, ge=0, le=7)
    gold: int = Field(default=0, ge=0)
    elixir: int = Field(default=0, ge=0)
    dark_elixir: int = Field(default=0, ge=0)
    gems: int = Field(default=0, ge=0)
    goals: list[str] = Field(default_factory=list)
    buildings: list[VillageItemIn] = Field(default_factory=list)
    troops: list[VillageItemIn] = Field(default_factory=list)
    heroes: list[VillageItemIn] = Field(default_factory=list)
    spells: list[VillageItemIn] = Field(default_factory=list)


class ResourcesIn(BaseModel):
    gold: int | None = Field(default=None, ge=0)
    elixir: int | None = Field(default=None, ge=0)
    dark_elixir: int | None = Field(default=None, ge=0)
    gems: int | None = Field(default=None, ge=0)
    builders_total: int | None = Field(default=None, ge=1, le=7)
    builders_available: int | None = Field(default=None, ge=0, le=7)
    goals: list[str] | None = None
    town_hall_level: int | None = Field(default=None, ge=1, le=17)


class StartUpgradeIn(BaseModel):
    kind: ItemKind
    item_id: int
    duration_hours: float = Field(gt=0, le=24 * 30)
    started_at: datetime | None = None


class VillageOut(TimestampedOut):
    town_hall_level: int
    builders_total: int
    builders_available: int
    gold: int
    elixir: int
    dark_elixir: int
    gems: int
    goals: list
    data_source: str
    buildings: list[BuildingOut]
    troops: list[VillageItemOut]
    heroes: list[VillageItemOut]
    spells: list[VillageItemOut]
    active_upgrades: list[dict] = []
