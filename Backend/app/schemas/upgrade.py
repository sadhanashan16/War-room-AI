from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedOut


class UpgradeRecommendationOut(TimestampedOut):
    target_type: str
    target_name: str
    current_level: int
    target_level: int
    priority: int
    priority_score: float
    reason: str
    resource_type: str
    resource_cost: int
    duration_hours: float
    estimate_note: str | None
    expected_benefit: str
    dependencies: list
    data_source: str
    status: str


class SchedulePlanIn(BaseModel):
    start_at: datetime | None = None
    max_items: int = Field(default=6, ge=1, le=20)
    include_only_affordable: bool = False


class ScheduleItemIn(BaseModel):
    recommendation_id: int | None = None
    target_type: Literal["building", "troop", "hero", "spell"]
    target_name: str = Field(max_length=60)
    builder_slot: int = Field(default=1, ge=1, le=7)
    start_at: datetime
    duration_hours: float = Field(gt=0, le=24 * 30)
    resource_type: Literal["gold", "elixir", "dark_elixir"] = "gold"
    resource_cost: int = Field(default=0, ge=0)
    notes: str | None = None


class UpgradeScheduleOut(TimestampedOut):
    recommendation_id: int | None
    target_type: str
    target_name: str
    builder_slot: int
    start_at: datetime
    end_at: datetime
    resource_type: str
    resource_cost: int
    resources_sufficient: bool
    status: str
    conflicts: list
    notes: str | None
