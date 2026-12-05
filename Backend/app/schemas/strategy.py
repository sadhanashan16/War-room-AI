from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, Point, TimestampedOut


class WarRoomRunIn(BaseModel):
    enemy_base_id: int
    analysis_id: int | None = None
    user_notes: str | None = None
    llm_provider: str | None = None
    max_revisions: int | None = Field(default=None, ge=0, le=5)


class AgentMessageOut(TimestampedOut):
    agent_name: str
    message_type: str
    content: str
    payload: dict
    attempt: int
    duration_ms: float | None


class AgentExecutionOut(TimestampedOut):
    enemy_base_id: int | None
    analysis_id: int | None
    status: str
    current_agent: str | None
    revision_count: int
    llm_provider: str
    agent_statuses: dict
    final_state: dict
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    messages: list[AgentMessageOut] = []


class StrategyAlternativeOut(ORMModel):
    id: int
    name: str
    attack_style: str
    troop_composition: dict
    spells: dict
    rationale: str | None
    score: float | None
    rejected_reason: str | None


class StrategyExplanationOut(TimestampedOut):
    strategy_id: int
    execution_id: int | None
    scope: str
    agent_name: str
    recommended_action: str
    reason: str
    supporting_observations: list
    strategic_objective: str | None
    expected_benefit: str | None
    potential_risks: list
    confidence: float | None
    confidence_is_estimated: bool
    confidence_method: str | None
    related_step_number: int | None
    source: str


class AttackStepOut(TimestampedOut):
    strategy_id: int
    step_number: int
    action: str
    unit_type: str | None
    unit_name: str | None
    quantity: int | None
    deploy_x: float | None
    deploy_y: float | None
    purpose: str | None
    explanation: str | None
    expected_result: str | None
    risk_level: str
    timing_hint: str | None


class AttackStepIn(BaseModel):
    step_number: int = Field(ge=1)
    action: str
    unit_type: Literal["troop", "spell", "hero", "siege"] | None = None
    unit_name: str | None = None
    quantity: int | None = Field(default=None, ge=1)
    deploy_x: float | None = Field(default=None, ge=0.0, le=1.0)
    deploy_y: float | None = Field(default=None, ge=0.0, le=1.0)
    purpose: str | None = None
    explanation: str | None = None
    expected_result: str | None = None
    risk_level: Literal["low", "medium", "high"] = "medium"
    timing_hint: str | None = None


class AttackStrategyCreate(BaseModel):
    enemy_base_id: int | None = None
    name: str = Field(max_length=120)
    attack_style: str = Field(max_length=30)
    troop_composition: dict = Field(default_factory=dict)
    spells: dict = Field(default_factory=dict)
    heroes: list[str] = Field(default_factory=list)
    entry_point: dict = Field(default_factory=dict)
    summary: str | None = None
    steps: list[AttackStepIn] = Field(default_factory=list)


class AttackStrategyUpdate(BaseModel):
    name: str | None = None
    status: Literal["proposed", "selected", "archived"] | None = None
    summary: str | None = None
    troop_composition: dict | None = None
    spells: dict | None = None


class AttackStrategyOut(TimestampedOut):
    enemy_base_id: int | None
    execution_id: int | None
    name: str
    attack_style: str
    troop_composition: dict
    spells: dict
    heroes: list
    entry_point: dict
    summary: str | None
    confidence: float | None
    confidence_is_estimated: bool
    source: str
    status: str
    is_final: bool
    alternatives: list[StrategyAlternativeOut] = []
    explanations: list[StrategyExplanationOut] = []
    steps: list[AttackStepOut] = []


AnnotationType = Literal[
    "entry_point", "attack_direction", "deployment_zone", "threat_zone",
    "important_structure", "troop_marker", "spell_marker", "step_number", "label",
]


class BlueprintAnnotationIn(BaseModel):
    annotation_type: AnnotationType
    label: str | None = Field(default=None, max_length=200)
    explanation: str | None = None
    points: list[Point] = Field(default_factory=list)
    radius: float | None = Field(default=None, ge=0.0, le=1.0)
    step_number: int | None = Field(default=None, ge=1)
    style: dict = Field(default_factory=dict)


class BlueprintAnnotationOut(TimestampedOut):
    blueprint_id: int
    annotation_type: str
    label: str | None
    explanation: str | None
    points: list
    radius: float | None
    step_number: int | None
    style: dict


class BlueprintCreate(BaseModel):
    strategy_id: int
    title: str | None = Field(default=None, max_length=120)
    annotations: list[BlueprintAnnotationIn] | None = None  # None -> auto-generate from strategy + analysis


class BlueprintUpdate(BaseModel):
    title: str | None = None
    annotations: list[BlueprintAnnotationIn] | None = None


class BlueprintOut(TimestampedOut):
    strategy_id: int
    enemy_base_id: int | None
    title: str
    base_image_path: str | None
    version: int
    meta: dict
    annotations: list[BlueprintAnnotationOut] = []
