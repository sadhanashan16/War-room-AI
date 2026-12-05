"""Agent 5: ADAPTIVE INTELLIGENCE / PERSONALISATION AGENT.

Combines StatisticalEngine (Pandas/NumPy over actual AttackHistory) with a lightweight
contextual LinUCB multi-armed bandit (reward = 0.5*(stars/3) + 0.5*(destruction/100)).
Cold-start (< 3 battles) explicitly falls back to rule-based recommendations.
"""
from __future__ import annotations

import time
from typing import Any

import numpy as np

from app.intelligence.explainability.explainer import make_explanation
from app.intelligence.personalization.engine import generate_personalized_recommendations
from app.intelligence.statistics.engine import MIN_RELIABLE_SAMPLES, StatisticalEngine
from app.schemas.intelligence_engines import AgentEnvelope
from app.utils.game_knowledge import ARCHETYPES

LINUCB_DIM = 6
LINUCB_ALPHA = 0.45


def compute_attack_reward(*, stars: int | None, destruction_percentage: float | None) -> float:
    """Transparent reward: 0.5 * (stars / 3) + 0.5 * (destruction_percentage / 100)."""
    s_norm = (float(stars) / 3.0) if stars is not None else 0.0
    d_norm = (float(destruction_percentage) / 100.0) if destruction_percentage is not None else 0.0
    return round(float(np.clip(0.5 * s_norm + 0.5 * d_norm, 0.0, 1.0)), 4)


def build_player_context_vector(
    *,
    player_th: int,
    enemy_th: int | None,
    avg_destruction: float | None,
    preferred_style_match: float = 0.5,
    troop_coverage: float = 0.5,
) -> list[float]:
    e_th = enemy_th or player_th
    return [
        1.0,
        min(player_th / 17.0, 1.0),
        float(np.clip((player_th - e_th + 3) / 6.0, 0.0, 1.0)),
        float(np.clip((avg_destruction or 50.0) / 100.0, 0.0, 1.0)),
        float(np.clip(preferred_style_match, 0.0, 1.0)),
        float(np.clip(troop_coverage, 0.0, 1.0)),
    ]


class ContextualLinUCBBandit:
    """Lightweight contextual bandit over attack archetypes / styles (NOT deep RL)."""

    def __init__(self, alpha: float = LINUCB_ALPHA, dim: int = LINUCB_DIM):
        self.alpha = alpha
        self.dim = dim

    def score_arms(
        self,
        *,
        arms: list[str],
        context: list[float],
        arm_states: dict[str, dict[str, Any]] | None = None,
    ) -> dict[str, float]:
        x = np.array(context[:self.dim], dtype=np.float64)
        arm_states = arm_states or {}
        scores: dict[str, float] = {}
        for arm in arms:
            st = arm_states.get(arm)
            if st and "A" in st and "b" in st:
                A = np.array(st["A"], dtype=np.float64)
                b = np.array(st["b"], dtype=np.float64)
            else:
                A = np.eye(self.dim, dtype=np.float64)
                b = np.zeros(self.dim, dtype=np.float64)
            A_inv = np.linalg.inv(A)
            theta = A_inv @ b
            ucb = float(theta @ x + self.alpha * np.sqrt(x @ A_inv @ x))
            scores[arm] = round(ucb, 4)
        return scores

    def update_arm(
        self,
        *,
        context: list[float],
        reward: float,
        prev_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        x = np.array(context[:self.dim], dtype=np.float64)
        if prev_state and "A" in prev_state and "b" in prev_state:
            A = np.array(prev_state["A"], dtype=np.float64)
            b = np.array(prev_state["b"], dtype=np.float64)
        else:
            A = np.eye(self.dim, dtype=np.float64)
            b = np.zeros(self.dim, dtype=np.float64)
        A_new = A + np.outer(x, x)
        b_new = b + float(reward) * x
        return {"A": A_new.tolist(), "b": b_new.tolist()}


class AdaptiveIntelligenceAgent:
    agent_name = "adaptive_intelligence_agent"

    def __init__(self, stats_engine: StatisticalEngine | None = None):
        self.stats = stats_engine or StatisticalEngine()
        self.bandit = ContextualLinUCBBandit()

    def analyze_and_recommend(
        self,
        *,
        player_th: int,
        army_levels: dict[str, Any],
        preferred_styles: list[str],
        preferred_troops: list[str],
        learned_weights: dict[str, float],
        history_rows: list[dict[str, Any]],
        enemy_th: int | None = None,
        arm_states: dict[str, dict[str, Any]] | None = None,
        limit: int = 3,
    ) -> AgentEnvelope:
        t0 = time.perf_counter()
        summary = self.stats.summarize_history(history_rows)
        n = summary["total_attacks"]
        cold_start = n < MIN_RELIABLE_SAMPLES

        rule_recs = generate_personalized_recommendations(
            player_th=player_th,
            army_levels=army_levels,
            preferred_styles=preferred_styles,
            preferred_troops=preferred_troops,
            learned_weights=learned_weights,
            history_rows=history_rows,
            enemy_th=enemy_th,
        )

        if not cold_start and rule_recs:
            arms = [r["recommendation"]["strategy_name"] for r in rule_recs]
            ctx = build_player_context_vector(
                player_th=player_th,
                enemy_th=enemy_th,
                avg_destruction=summary["mean_destruction"],
                preferred_style_match=1.0 if preferred_styles else 0.5,
            )
            ucb_scores = self.bandit.score_arms(arms=arms, context=ctx, arm_states=arm_states)
            for r in rule_recs:
                sname = r["recommendation"]["strategy_name"]
                r["linucb_score"] = ucb_scores.get(sname)
                r["source"] = "linucb_hybrid"
            rule_recs.sort(key=lambda r: -(r.get("linucb_score") or r["confidence"]))
            adaptation_status = f"contextual_linucb_active ({n} battles)"
        else:
            adaptation_status = f"cold_start_rule_based ({n}/{MIN_RELIABLE_SAMPLES} battles)"

        recs = rule_recs[:limit]
        conf = summary["statistical_confidence"]
        elapsed = round((time.perf_counter() - t0) * 1000, 2)

        warnings = []
        if cold_start:
            warnings.append(
                f"Cold-start ({n} battles): recommendations use rule-based fallback; "
                "system has NOT learned player behaviour yet."
            )

        output = {
            "behaviour_summary": summary,
            "preferred_attack_styles": preferred_styles,
            "successful_strategies": [s for s in summary["strategy_comparison"] if (s.get("win_rate") or 0) >= 50.0],
            "repeated_mistakes": summary["mistake_frequencies"],
            "performance_trends": summary["trends"],
            "personalised_recommendations": recs,
            "adaptation_status": adaptation_status,
            "sample_size": n,
            "confidence": conf,
            "explanation": summary["data_notice"],
        }

        explanation = make_explanation(
            agent_name=self.agent_name,
            decision=f"Generated {len(recs)} recommendation(s) under {adaptation_status}.",
            recommendation=recs[0]["title"] if recs else "No eligible archetypes for current TH.",
            evidence=[summary["data_notice"]] + ([f"EMA destruction={summary['ema_destruction']}%"] if summary["ema_destruction"] is not None else []),
            risks=warnings,
            assumptions=["Lightweight contextual LinUCB bandit (not deep reinforcement learning)."],
            confidence=conf,
            confidence_type="statistical_confidence",
            data_sources=["attack_history", "player_preferences"],
            explanation=summary["data_notice"],
        )

        return AgentEnvelope(
            agent_name=self.agent_name,
            status="completed_with_warnings" if warnings else "completed",
            execution_time_ms=elapsed,
            source="statistical_linucb" if not cold_start else "rule_based_cold_start",
            is_mock=False,
            input_summary={"player_th": player_th, "history_samples": n, "arms_considered": len(ARCHETYPES)},
            output=output,
            explanation=explanation,
            warnings=warnings,
            errors=[],
        )
