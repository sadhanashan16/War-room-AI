"""Agent 4: UPGRADE & ECONOMY AGENT.

Uses MCDA weighted scoring, RulesEngine (resource, builder, lab, prerequisite feasibility),
and OptimizationEngine (DAG topological sort + greedy builder scheduling).
All costs/durations come from GameKnowledgeEngine and are explicitly labelled as estimates.
"""
from __future__ import annotations

import time
from typing import Any

from app.intelligence.explainability.explainer import make_explanation
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.intelligence.optimization.engine import OptimizationEngine
from app.intelligence.rules.engine import RulesEngine
from app.schemas.intelligence_engines import AgentEnvelope

MCDA_WEIGHTS = {
    "war_importance": 0.35,
    "offense_defense": 0.25,
    "level_gap": 0.20,
    "affordability": 0.12,
    "time_suitability": 0.08,
}


class UpgradeEconomyAgent:
    agent_name = "upgrade_economy_agent"

    def __init__(self, rules: RulesEngine | None = None, knowledge: GameKnowledgeEngine | None = None):
        self.knowledge = knowledge or GameKnowledgeEngine()
        self.rules = rules or RulesEngine(self.knowledge)

    def recommend_and_schedule(
        self,
        *,
        town_hall_level: int,
        builders_total: int,
        builders_available: int,
        resources: dict[str, int],
        goals: list[str],
        items: list[dict[str, Any]],
        active_upgrades: list[dict[str, Any]] | None = None,
        limit: int = 10,
        include_only_affordable: bool = False,
    ) -> AgentEnvelope:
        t0 = time.perf_counter()
        active_upgrades = active_upgrades or []
        owned_names = {it["name"] for it in items}
        lab_busy = any(a.get("kind") in ("troop", "spell") for a in active_upgrades)
        goal_set = set(goals or ["war"])

        candidates: list[dict[str, Any]] = []
        deps_by_name: dict[str, list[str]] = {}
        skipped: list[dict[str, Any]] = []

        for it in items:
            kind = it["kind"]
            name = it["name"]
            cur_lv = int(it["level"])
            max_lv = it.get("max_level")
            is_up = bool(it.get("is_upgrading", False))

            rule_evals = self.rules.validate_upgrade(
                kind=kind,
                name=name,
                current_level=cur_lv,
                max_level=max_lv,
                is_upgrading=is_up,
                town_hall_level=town_hall_level,
                owned_names=owned_names,
                resources=resources,
                builders_available=builders_available,
                lab_busy=lab_busy,
            )
            if self.rules.has_hard_violations(rule_evals):
                skipped.append({"name": name, "reason": "; ".join(r.explanation for r in rule_evals if r.status == "failed")})
                continue

            est = self.knowledge.upgrade_estimate(kind, name, town_hall_level, cur_lv)
            cap = max_lv or est["max_level_hint"]
            gap = max(cap - cur_lv, 0)

            off_w = est["offense_weight"]
            def_w = est["defense_weight"]
            war_imp = off_w if "war" in goal_set else (0.5 * off_w + 0.5 * def_w)
            off_def = max(off_w, def_w)
            gap_norm = min(gap / 10.0, 1.0)
            avail = resources.get(est["resource_type"], 0)
            afford = 1.0 if avail >= est["resource_cost"] else min(avail / max(est["resource_cost"], 1), 0.9)
            time_suit = max(1.0 - est["duration_hours"] / 240.0, 0.1)

            score = OptimizationEngine.weighted_mcda_score(
                {
                    "war_importance": war_imp,
                    "offense_defense": off_def,
                    "level_gap": gap_norm,
                    "affordability": afford,
                    "time_suitability": time_suit,
                },
                MCDA_WEIGHTS,
            )

            feasibility_ok = not any(r.status == "failed" for r in rule_evals)
            deps_by_name[name] = est["dependencies"]
            candidates.append({
                "target_type": kind,
                "target_name": name,
                "upgrade_name": f"{name} (Lv {cur_lv} -> {cur_lv + 1})",
                "current_level": cur_lv,
                "target_level": cur_lv + 1,
                "priority_score": score,
                "resource_type": est["resource_type"],
                "resource_cost": est["resource_cost"],
                "duration": est["duration_hours"],
                "duration_hours": est["duration_hours"],
                "dependencies": est["dependencies"],
                "feasibility": {
                    "feasible": feasibility_ok,
                    "resources_sufficient": avail >= est["resource_cost"],
                    "rules": [r.model_dump() for r in rule_evals],
                },
                "expected_benefit": f"Raises {name} to level {cur_lv + 1} for TH{town_hall_level} ({', '.join(goal_set)} goal).",
                "reason": (
                    f"MCDA score {score:.3f} (war={war_imp:.2f}, gap={gap}); "
                    + ("affordable now." if avail >= est["resource_cost"] else f"needs {est['resource_cost']:,} {est['resource_type']}.")
                ),
                "data_source": est["provenance"],
                "last_verified_date": est["last_verified_date"],
                "estimate_warning": "Approximate TH-scaled cost/duration estimate; not official Supercell API data.",
            })

        ordered = OptimizationEngine.topological_priority_order(candidates, deps_by_name)[:limit]
        for idx, rec in enumerate(ordered, start=1):
            rec["priority_rank"] = idx

        # Account for active building/hero upgrades occupying builder slots
        slot_free = {s: 0.0 for s in range(1, max(builders_total, 1) + 1)}
        for idx, act in enumerate(active_upgrades):
            if act.get("kind") in ("building", "hero") and idx < builders_total:
                slot_free[idx + 1] = float(act.get("remaining_hours") or 0.0)

        schedule = OptimizationEngine.greedy_builder_schedule(
            ordered,
            builders_total=builders_total,
            slot_free_hours=slot_free,
            resources=resources,
            include_only_affordable=include_only_affordable,
        )
        for s in schedule:
            s["recommendation"]["builder_assignment"] = (
                "Laboratory" if s["builder_slot"] == 0 else f"Builder {s['builder_slot']}"
            )

        elapsed = round((time.perf_counter() - t0) * 1000, 2)
        summary_text = (
            f"Ranked {len(ordered)} upgrade(s) via MCDA + DAG topological sort and scheduled across "
            f"{builders_total} builder(s) ({builders_available} currently free)."
        )

        explanation = make_explanation(
            agent_name=self.agent_name,
            decision=f"Prioritized {len(ordered)} upgrades with topological dependency ordering.",
            recommendation=ordered[0]["upgrade_name"] if ordered else "No eligible upgrades found.",
            evidence=[r["reason"] for r in ordered[:3]],
            constraints_checked=["RULE_UPGRADE_NOT_ALREADY_RUNNING", "RULE_UPGRADE_BELOW_MAX",
                                 "RULE_UPGRADE_PREREQUISITES", "RULE_UPGRADE_RESOURCE_FEASIBILITY"],
            risks=["Costs and durations are approximate TH-scaled estimates, not official game values."],
            assumptions=[f"Knowledge version {self.knowledge.version}, verified {self.knowledge.last_verified_date}."],
            confidence=None,
            confidence_type="rule_based_score",
            data_sources=[self.knowledge.version, "user_supplied_village"],
            explanation=summary_text,
        )

        return AgentEnvelope(
            agent_name=self.agent_name,
            status="completed",
            execution_time_ms=elapsed,
            source="rule_based_mcda_dag",
            is_mock=False,
            input_summary={"town_hall_level": town_hall_level, "items_evaluated": len(items), "builders_available": builders_available},
            output={"recommendations": ordered, "schedule": schedule, "skipped": skipped},
            explanation=explanation,
            warnings=["Upgrade costs and durations are approximate estimates (last verified " + self.knowledge.last_verified_date + ")."],
            errors=[],
        )
