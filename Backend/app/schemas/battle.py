from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, TimestampedOut


class NotificationCreate(BaseModel):
    battle_id: int | None = None
    strategy_id: int | None = None
    category: Literal[
        "recommended_action", "next_step", "warning", "reminder",
        "recommendation_change", "explanation", "system",
    ] = "recommended_action"
    priority: Literal["low", "medium", "high", "critical"] = "medium"
    title: str = Field(max_length=200)
    message: str
    explanation: str | None = None
    step_number: int | None = Field(default=None, ge=1)
    annotation_ids: list[int] = Field(default_factory=list)


class NotificationUpdate(BaseModel):
    is_read: bool | None = None
    priority: Literal["low", "medium", "high", "critical"] | None = None


class NotificationOut(TimestampedOut):
    battle_id: int | None
    strategy_id: int | None
    category: str
    priority: str
    title: str
    message: str
    explanation: str | None
    step_number: int | None
    annotation_ids: list
    is_read: bool
    source: str


class BattleCreate(BaseModel):
    strategy_id: int | None = None
    enemy_base_id: int | None = None
    battle_type: Literal["war", "multiplayer", "friendly", "cwl", "legend"] = "war"
    start_immediately: bool = False


class BattleCompleteIn(BaseModel):
    result: Literal["win", "loss", "draw"]
    stars: int = Field(ge=0, le=3)
    destruction_percentage: float | None = Field(default=None, ge=0.0, le=100.0)
    player_feedback: str | None = None
    feedback_rating: int | None = Field(default=None, ge=1, le=5)
    mistakes: list[str] = Field(default_factory=list)


class BattleProgressOut(ORMModel):
    id: int
    battle_id: int
    attack_step_id: int | None
    step_number: int
    status: str
    completed_at: datetime | None
    note: str | None


class BattleEventIn(BaseModel):
    event_type: str = Field(default="unexpected_event", max_length=40)
    description: str
    step_number: int | None = Field(default=None, ge=1)
    payload: dict = Field(default_factory=dict)


class BattleEventOut(TimestampedOut):
    battle_id: int
    event_type: str
    description: str | None
    step_number: int | None
    payload: dict
    reported_by: str


class StepProgressUpdateIn(BaseModel):
    status: Literal["pending", "in_progress", "completed", "skipped"] = "completed"
    note: str | None = None


class BattleOut(TimestampedOut):
    player_id: int | None
    strategy_id: int | None
    enemy_base_id: int | None
    battle_type: str
    status: str
    current_step: int
    progress_percentage: float
    started_at: datetime | None
    completed_at: datetime | None
    result: str | None
    stars: int | None
    destruction_percentage: float | None
    player_feedback: str | None
    feedback_rating: int | None
    mistakes: list
    outcome_source: str
    progress: list[BattleProgressOut] = []
    events: list[BattleEventOut] = []


class AttackHistoryOut(TimestampedOut):
    battle_id: int
    strategy_id: int | None
    enemy_base_id: int | None
    strategy_name: str | None
    attack_style: str | None
    enemy_town_hall: int | None
    player_town_hall: int | None
    troop_composition: dict
    result: str | None
    stars: int | None
    destruction_percentage: float | None
    agent_summary: dict
    explanation_summary: str | None
    player_feedback: str | None
    steps_completed: int
    steps_total: int
    mistakes: list
    metrics: dict
    battle_date: datetime | None
