"""Adaptive recommendation engine: updates player preference weights & logs RL experiences."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.agents.adaptive_agent import (
    ContextualLinUCBBandit,
    build_player_context_vector,
    compute_attack_reward,
)
from app.intelligence.reinforcement_learning.interface import RLState, compute_reward
from app.models import (
    Battle,
    PlayerPreference,
    PlayerProfile,
    RecommendationFeedback,
    RecommendationHistory,
    RLExperience,
)


class AdaptationEngine:
    def __init__(self, db: Session):
        self.db = db

    def record_feedback(
        self,
        *,
        user_id: int,
        rec: RecommendationHistory,
        accepted: bool,
        outcome: str | None = None,
        rating: int | None = None,
        comment: str | None = None,
        battle: Battle | None = None,
        player: PlayerProfile | None = None,
    ) -> tuple[RecommendationFeedback, RLExperience]:
        rec.status = "accepted" if accepted else "rejected"
        if outcome:
            rec.outcome = outcome
        fb = RecommendationFeedback(
            user_id=user_id, recommendation_id=rec.id, accepted=accepted,
            outcome=outcome, rating=rating, comment=comment,
            battle_id=battle.id if battle else rec.battle_id,
        )
        self.db.add(fb)

        # Update learned_weights on PlayerPreference
        strategy_name = (rec.recommendation or {}).get("strategy_name") or rec.title
        delta = 0.25 if accepted else -0.2
        if outcome == "success" or (battle and battle.result == "win"):
            delta += 0.35
        elif outcome == "failure" or (battle and battle.result == "loss"):
            delta -= 0.3

        learned = {}
        pref: PlayerPreference | None = player.preferences if player else None
        if pref is not None:
            learned = dict(pref.learned_weights or {})
            learned[strategy_name] = round(max(min(learned.get(strategy_name, 0.0) + delta, 3.0), -3.0), 3)
            # Update contextual LinUCB arm when actual battle outcome (stars/destruction) is available
            if battle and (battle.stars is not None or battle.destruction_percentage is not None):
                linucb_reward = compute_attack_reward(
                    stars=battle.stars, destruction_percentage=battle.destruction_percentage
                )
                ctx = build_player_context_vector(
                    player_th=player.town_hall_level if player else 10,
                    enemy_th=None,
                    avg_destruction=battle.destruction_percentage,
                )
                arms_map = dict(learned.get("_linucb") or {})
                arms_map[strategy_name] = ContextualLinUCBBandit().update_arm(
                    context=ctx, reward=linucb_reward, prev_state=arms_map.get(strategy_name),
                )
                learned["_linucb"] = arms_map
            pref.learned_weights = learned

        reward, breakdown = compute_reward(
            result=battle.result if battle else ("win" if outcome == "success" else "loss" if outcome == "failure" else None),
            stars=battle.stars if battle else None,
            destruction_pct=battle.destruction_percentage if battle else None,
            accepted=accepted,
            rating=rating,
        )
        state = RLState(
            player_town_hall=player.town_hall_level if player else 1,
            preferred_styles=pref.preferred_attack_styles if pref else [],
            learned_weights=learned,
        ).model_dump()
        exp = RLExperience(
            user_id=user_id,
            recommendation_id=rec.id,
            battle_id=battle.id if battle else rec.battle_id,
            state=state,
            action={"strategy_name": strategy_name, "type": rec.recommendation_type},
            reward=reward,
            next_state={"learned_weights": learned},
            reward_breakdown=breakdown,
            policy_name="rule_based_fallback",
        )
        self.db.add(exp)
        self.db.flush()
        return fb, exp
