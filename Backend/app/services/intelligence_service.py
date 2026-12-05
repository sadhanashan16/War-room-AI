"""Performance analytics, behaviour analysis, personalization, and adaptive recommendations."""
from __future__ import annotations

from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.adaptive_agent import AdaptiveIntelligenceAgent
from app.intelligence.adaptation.engine import AdaptationEngine
from app.intelligence.personalization.engine import generate_personalized_recommendations
from app.models import (
    AttackHistory,
    Battle,
    PlayerBehaviorProfile,
    PlayerPerformance,
    RecommendationHistory,
    RLExperience,
    User,
)
from app.repositories import Repository
from app.schemas.intelligence import RecommendationFeedbackIn
from app.services.user_service import PlayerService


class IntelligenceService:
    def __init__(self, db: Session):
        self.db = db
        self.rec_repo = Repository(RecommendationHistory, db)

    def _history_rows(self, user_id: int) -> list[AttackHistory]:
        return list(self.db.scalars(
            select(AttackHistory).where(AttackHistory.user_id == user_id).order_by(AttackHistory.battle_date.asc())
        ).all())

    def performance_summary(self, user: User, *, save_snapshot: bool = False) -> dict:
        rows = self._history_rows(user.id)
        total = len(rows)
        wins = sum(1 for r in rows if r.result == "win")
        losses = sum(1 for r in rows if r.result == "loss")
        draws = sum(1 for r in rows if r.result == "draw")
        dests = [r.destruction_percentage for r in rows if r.destruction_percentage is not None]
        stars = [r.stars for r in rows if r.stars is not None]

        style_counts = Counter(r.attack_style for r in rows if r.attack_style)
        comp_counts = Counter(
            ", ".join(sorted(f"{k}:{v}" for k, v in (r.troop_composition or {}).items()))
            for r in rows if r.troop_composition
        )
        trends = [
            {
                "battle_id": r.battle_id,
                "date": r.battle_date.isoformat() if r.battle_date else None,
                "result": r.result,
                "stars": r.stars,
                "destruction_percentage": r.destruction_percentage,
                "strategy_name": r.strategy_name,
            }
            for r in rows[-20:]
        ]
        # Improvement over time: compare first half vs second half win rate
        improvement = None
        if total >= 4:
            mid = total // 2
            first_wr = sum(1 for r in rows[:mid] if r.result == "win") / mid
            second_wr = sum(1 for r in rows[mid:] if r.result == "win") / (total - mid)
            improvement = round((second_wr - first_wr) * 100, 1)

        summary = {
            "total_attacks": total,
            "successful_attacks": wins,
            "failed_attacks": losses,
            "draws": draws,
            "attack_success_rate": round(wins / total * 100, 1) if total else None,
            "average_destruction_percentage": round(sum(dests) / len(dests), 1) if dests else None,
            "average_stars": round(sum(stars) / len(stars), 2) if stars else None,
            "most_used_troop_combinations": [{"combination": k, "count": v} for k, v in comp_counts.most_common(5)],
            "preferred_attack_styles": [{"style": k, "count": v} for k, v in style_counts.most_common(5)],
            "performance_trends": trends,
            "win_rate_change_pct": improvement,
            "data_source": "computed_from_attack_history",
        }
        if save_snapshot:
            self.db.add(PlayerPerformance(
                user_id=user.id, period="all_time", total_attacks=total, successful_attacks=wins,
                failed_attacks=losses, success_rate=summary["attack_success_rate"],
                avg_destruction=summary["average_destruction_percentage"], avg_stars=summary["average_stars"],
                metrics={"win_rate_change_pct": improvement},
            ))
            self.db.flush()
        return summary

    def analyze_behavior(self, user: User) -> PlayerBehaviorProfile:
        rows = self._history_rows(user.id)
        strat_counts = Counter(r.strategy_name for r in rows if r.strategy_name)
        strat_wins = Counter(r.strategy_name for r in rows if r.strategy_name and r.result == "win")
        comp_counts = Counter(
            ", ".join(sorted((r.troop_composition or {}).keys()))
            for r in rows if r.troop_composition
        )
        mistakes = Counter(m for r in rows for m in (r.mistakes or []))

        frequent = [{"strategy": k, "count": v} for k, v in strat_counts.most_common(5)]
        successful = [
            {"strategy": k, "wins": strat_wins[k], "total": v, "win_rate": round(strat_wins[k] / v, 2)}
            for k, v in strat_counts.items() if strat_wins[k] > 0
        ]
        weak_areas = []
        for style in {r.attack_style for r in rows if r.attack_style}:
            s_rows = [r for r in rows if r.attack_style == style]
            wr = sum(1 for r in s_rows if r.result == "win") / len(s_rows)
            if wr < 0.5:
                weak_areas.append({"area": f"attack_style:{style}", "win_rate": round(wr, 2), "sample_size": len(s_rows)})
        if mistakes:
            weak_areas.append({"area": f"mistake:{mistakes.most_common(1)[0][0]}", "count": mistakes.most_common(1)[0][1]})

        patterns = []
        if frequent:
            patterns.append(f"Most frequently uses {frequent[0]['strategy']} ({frequent[0]['count']}x).")
        if rows:
            avg_comp = sum(r.steps_completed / max(r.steps_total, 1) for r in rows) / len(rows)
            patterns.append(f"Average plan step completion: {avg_comp:.0%}.")

        changes = []
        if len(rows) >= 4:
            mid = len(rows) // 2
            early_styles = Counter(r.attack_style for r in rows[:mid] if r.attack_style)
            late_styles = Counter(r.attack_style for r in rows[mid:] if r.attack_style)
            if early_styles and late_styles and early_styles.most_common(1)[0][0] != late_styles.most_common(1)[0][0]:
                changes.append(
                    f"Shifted primary style from {early_styles.most_common(1)[0][0]} to {late_styles.most_common(1)[0][0]}."
                )

        prof = PlayerBehaviorProfile(
            user_id=user.id,
            attacks_analyzed=len(rows),
            frequent_strategies=frequent,
            preferred_troop_combinations=[{"troops": k, "count": v} for k, v in comp_counts.most_common(5)],
            repeated_mistakes=[{"mistake": k, "count": v} for k, v in mistakes.most_common(5)],
            common_patterns=patterns,
            successful_strategies=successful,
            weak_areas=weak_areas,
            behavior_changes=changes,
            method="statistical",
        )
        self.db.add(prof)
        self.db.flush()
        return prof

    def latest_behavior(self, user: User) -> PlayerBehaviorProfile | None:
        return self.db.scalar(
            select(PlayerBehaviorProfile)
            .where(PlayerBehaviorProfile.user_id == user.id)
            .order_by(PlayerBehaviorProfile.id.desc())
        )

    def behavior_history(self, user: User) -> list[PlayerBehaviorProfile]:
        return list(self.db.scalars(
            select(PlayerBehaviorProfile)
            .where(PlayerBehaviorProfile.user_id == user.id)
            .order_by(PlayerBehaviorProfile.id.desc())
            .limit(20)
        ).all())

    def generate_recommendations(self, user: User, enemy_th: int | None = None, limit: int = 3) -> list[RecommendationHistory]:
        player = PlayerService(self.db).get_optional(user.id)
        prefs = player.preferences if player else None
        rows = [
            {
                "battle_id": r.battle_id, "battle_date": r.battle_date.isoformat() if r.battle_date else None,
                "strategy_name": r.strategy_name, "result": r.result, "stars": r.stars,
                "destruction_percentage": r.destruction_percentage, "mistakes": r.mistakes,
            }
            for r in self._history_rows(user.id)
        ]
        learned = (prefs.learned_weights if prefs else {}) or {}
        env = AdaptiveIntelligenceAgent().analyze_and_recommend(
            player_th=player.town_hall_level if player else 10,
            army_levels=player.army_levels if player else {},
            preferred_styles=prefs.preferred_attack_styles if prefs else [],
            preferred_troops=prefs.preferred_troops if prefs else [],
            learned_weights=learned,
            history_rows=rows,
            enemy_th=enemy_th,
            arm_states=learned.get("_linucb") if isinstance(learned.get("_linucb"), dict) else None,
            limit=limit,
        )
        saved = []
        for r in env.output["personalised_recommendations"]:
            clean = {k: v for k, v in r.items() if k != "linucb_score"}
            saved.append(self.rec_repo.create(user_id=user.id, **clean))
        return saved

    def list_recommendations(self, user: User, page: int, page_size: int):
        return self.rec_repo.list_owned(user.id, page=page, page_size=page_size)

    def submit_feedback(self, user: User, rec_id: int, data: RecommendationFeedbackIn):
        rec = self.rec_repo.get_owned(rec_id, user.id)
        player = PlayerService(self.db).get_optional(user.id)
        battle = Repository(Battle, self.db).get_owned(data.battle_id, user.id) if data.battle_id else None
        fb, exp = AdaptationEngine(self.db).record_feedback(
            user_id=user.id, rec=rec, accepted=data.accepted, outcome=data.outcome,
            rating=data.rating, comment=data.comment, battle=battle, player=player,
        )
        return rec, fb, exp

    def list_rl_experiences(self, user: User, page: int, page_size: int):
        return Repository(RLExperience, self.db).list_owned(user.id, page=page, page_size=page_size)
