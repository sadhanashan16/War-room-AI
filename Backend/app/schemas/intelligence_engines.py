"""Shared Pydantic contracts for the five specialist agents and five intelligence engines."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ConfidenceType = Literal["model_confidence", "rule_based_score", "estimated_confidence", "statistical_confidence"]
RuleCategory = Literal["hard_constraint", "game_constraint", "player_constraint", "soft_preference"]
RuleStatus = Literal["passed", "failed", "warning", "skipped"]
RuleSeverity = Literal["low", "medium", "high", "critical"]


class ExplanationRecord(BaseModel):
    agent_name: str
    decision: str
    recommendation: str
    evidence: list[str] = Field(default_factory=list)
    constraints_checked: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    confidence: float | None = None
    confidence_type: ConfidenceType | str = "estimated_confidence"
    data_sources: list[str] = Field(default_factory=list)
    explanation: str = ""


class RuleEvaluation(BaseModel):
    rule_id: str
    category: RuleCategory
    description: str
    status: RuleStatus
    severity: RuleSeverity
    evidence: list[str] = Field(default_factory=list)
    explanation: str
    suggested_correction: str | None = None


class AgentEnvelope(BaseModel):
    """Standard JSON-serialisable output contract for all five specialist agents."""

    agent_name: str
    status: Literal["completed", "completed_with_warnings", "failed"]
    execution_time_ms: float
    source: str
    is_mock: bool
    input_summary: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    explanation: ExplanationRecord
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
