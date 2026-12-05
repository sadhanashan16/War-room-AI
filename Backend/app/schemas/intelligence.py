from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedOut


class RecommendationRequest(BaseModel):
    enemy_town_hall: int | None = Field(default=None, ge=1, le=17)
    limit: int = Field(default=3, ge=1, le=10)


class RecommendationFeedbackIn(BaseModel):
    accepted: bool
    outcome: Literal["success", "failure"] | None = None
    rating: int | None = Field(default=None, ge=1, le=5)
    comment: str | None = None
    battle_id: int | None = None


class RecommendationOut(TimestampedOut):
    strategy_id: int | None
    battle_id: int | None
    recommendation_type: str
    title: str
    recommendation: dict
    source: str
    reason: str
    player_context: dict
    supporting_history: dict
    expected_benefit: str | None
    risks: list
    confidence: float | None
    confidence_is_estimated: bool
    status: str
    outcome: str | None


class BehaviorProfileOut(TimestampedOut):
    attacks_analyzed: int
    frequent_strategies: list
    preferred_troop_combinations: list
    repeated_mistakes: list
    common_patterns: list
    successful_strategies: list
    weak_areas: list
    behavior_changes: list
    method: str


class RLExperienceOut(TimestampedOut):
    recommendation_id: int | None
    battle_id: int | None
    state: dict
    action: dict
    reward: float
    next_state: dict | None
    reward_breakdown: dict
    policy_name: str
