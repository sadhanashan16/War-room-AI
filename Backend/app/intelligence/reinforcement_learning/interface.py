"""Reinforcement Learning integration interface + transparent rule-based fallback.

IMPORTANT: No RL policy is trained in this phase. `RuleBasedFallbackPolicy` uses transparent
rules and learned preference weights; real RL models can plug in via `RLPolicy`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class RLState(BaseModel):
    player_town_hall: int
    enemy_town_hall: int | None = None
    preferred_styles: list[str] = Field(default_factory=list)
    recent_win_rate: float = 0.0
    learned_weights: dict[str, float] = Field(default_factory=dict)


class RLAction(BaseModel):
    strategy_name: str
    attack_style: str
    troop_focus: list[str] = Field(default_factory=list)


def compute_reward(
    *, result: str | None, stars: int | None, destruction_pct: float | None,
    accepted: bool | None, rating: int | None,
) -> tuple[float, dict[str, float]]:
    """Deterministic reward function for logging (state, action, reward) experiences."""
    breakdown: dict[str, float] = {}
    if result == "win":
        breakdown["outcome"] = 1.0
    elif result == "draw":
        breakdown["outcome"] = 0.2
    elif result == "loss":
        breakdown["outcome"] = -0.8
    if stars is not None:
        breakdown["stars"] = round((stars - 1.5) * 0.4, 3)
    if destruction_pct is not None:
        breakdown["destruction"] = round((destruction_pct - 50.0) / 100.0, 3)
    if accepted is not None:
        breakdown["accepted"] = 0.3 if accepted else -0.3
    if rating is not None:
        breakdown["rating"] = round((rating - 3) * 0.15, 3)
    total = round(sum(breakdown.values()), 3)
    return total, breakdown


class RLPolicy(ABC):
    name: str = "abstract_rl_policy"
    is_trained_rl: bool = False

    @abstractmethod
    def select_action(self, state: RLState, candidates: list[RLAction]) -> tuple[RLAction, dict[str, Any]]: ...


class RuleBasedFallbackPolicy(RLPolicy):
    """Transparent rule-based + weight-lookup fallback (NOT a trained RL policy)."""

    name = "rule_based_fallback"
    is_trained_rl = False

    def select_action(self, state: RLState, candidates: list[RLAction]) -> tuple[RLAction, dict[str, Any]]:
        def score(a: RLAction) -> float:
            s = 0.5
            if a.attack_style in state.preferred_styles:
                s += 0.2
            s += max(min(state.learned_weights.get(a.strategy_name, 0.0) * 0.15, 0.3), -0.3)
            return s

        ranked = sorted(candidates, key=score, reverse=True)
        chosen = ranked[0]
        return chosen, {"policy": self.name, "is_trained_rl": False, "score": round(score(chosen), 3)}
