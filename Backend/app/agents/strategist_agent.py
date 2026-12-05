"""Agent 2: BATTLE TACTICIAN AGENT (Strategist).

Uses RulesEngine (constraint filtering), OptimizationEngine (weighted MCDA scoring +
NetworkX A* approximate route planning), StatisticalEngine (secondary historical factor),
and player preferences. Returns top-3 valid strategies + ordered deployment steps.
"""
from __future__ import annotations

import time
from typing import Any

from app.agents.state import WarRoomState
from app.integrations.llm.provider import LLMError, LLMProvider
from app.intelligence.explainability.explainer import make_explanation
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.intelligence.optimization.engine import OptimizationEngine
from app.intelligence.rules.engine import RulesEngine
from app.schemas.intelligence_engines import AgentEnvelope
from app.utils.game_knowledge import ARCHETYPES


def _score_archetype(
    name: str,
    arch: dict[str, Any],
    player_th: int,
    player_troops: dict[str, int],
    pref_styles: list[str],
    weaknesses: list[dict[str, Any]],
    learned_weights: dict[str, float],
    hist_win_rates: dict[str, float],
) -> tuple[float, dict[str, float], list[str], list[str]]:
    reasons: list[str] = []
    risks: list[str] = []

    # Base compatibility
    weak_targets = {w.get("applies_to") for w in weaknesses}
    base_compat = 0.7 if (arch["targets"] in weak_targets or "both" in weak_targets) else 0.45
    if base_compat > 0.5:
        reasons.append(f"Exploits base weakness for {arch['targets']} attacks")

    # Player army & preference compatibility
    avail = sum(1 for t in arch["troops"] if t in player_troops)
    army_compat = (avail / max(len(arch["troops"]), 1)) if player_troops else 0.65
    if player_troops:
        reasons.append(f"Player has {avail}/{len(arch['troops'])} core troops recorded")
    pref_bonus = 1.0 if arch["style"] in pref_styles else 0.4
    if arch["style"] in pref_styles:
        reasons.append(f"Matches player preferred style '{arch['style']}'")

    # Historical performance (secondary factor)
    hist_score = hist_win_rates.get(name, 0.5)
    if name in hist_win_rates:
        reasons.append(f"Historical win rate {hist_win_rates[name]:.0%}")

    # Adaptive learned weight
    adapt_bonus = max(min(learned_weights.get(name, 0.0) * 0.1, 0.15), -0.15)
    if name in learned_weights:
        reasons.append(f"Adjusted by player adaptation weight ({learned_weights[name]:+.2f})")

    th_penalty = -0.35 if player_th < arch["min_th"] else 0.0
    if th_penalty < 0:
        risks.append(f"Requires TH{arch['min_th']}+ (player is TH{player_th})")

    criteria = {
        "base_compat": base_compat,
        "army_compat": army_compat,
        "preference": pref_bonus,
        "history": hist_score,
    }
    weights = {"base_compat": 0.35, "army_compat": 0.30, "preference": 0.20, "history": 0.15}
    raw = OptimizationEngine.weighted_mcda_score(criteria, weights) + adapt_bonus + th_penalty
    score = round(min(max(raw, 0.05), 0.95), 3)
    return score, criteria, reasons, risks


def _build_steps(name: str, arch: dict[str, Any], entry: dict[str, Any], route: dict[str, Any]) -> list[dict[str, Any]]:
    ex, ey = entry.get("x", 0.5), entry.get("y", 0.05)
    waypoints = route.get("waypoints") or [{"x": ex, "y": ey}, {"x": 0.5, "y": 0.5}]
    core_pt = waypoints[-1]
    mid_pt = waypoints[1] if len(waypoints) > 2 else core_pt

    troops = list(arch["troops"].items())
    spells = list(arch["spells"].items())
    funnel_troop, funnel_qty = troops[-1] if troops else ("Wizard", 4)
    lead_troop, lead_qty = troops[0] if troops else ("Hog Rider", 10)

    steps: list[dict[str, Any]] = [
        {
            "step_number": 1,
            "action": f"Establish funnel on {entry.get('side', 'selected').replace('_', ' ')} flank with {funnel_troop}",
            "unit_type": "troop",
            "unit_name": funnel_troop,
            "quantity": min(funnel_qty, 4),
            "deploy_x": round(min(max(ex - 0.08, 0.02), 0.98), 3),
            "deploy_y": round(min(max(ey + 0.04, 0.02), 0.98), 3),
            "purpose": "Clear outside trash buildings so main army paths into the core.",
            "explanation": f"Funneling from {entry.get('side', 'entry')} prevents main troops from walking around the base.",
            "expected_result": "Outer corners cleared within 15 seconds.",
            "risk_level": "low",
            "timing_hint": "0:00 - 0:15",
        },
        {
            "step_number": 2,
            "action": f"Deploy main {name} force ({lead_troop}) along approximate route toward core",
            "unit_type": "troop",
            "unit_name": lead_troop,
            "quantity": lead_qty,
            "deploy_x": round(ex, 3),
            "deploy_y": round(ey, 3),
            "purpose": "Breach primary compartment and overwhelm outer defenses.",
            "explanation": entry.get("reason", "Lowest defensive exposure entry point."),
            "expected_result": "Army enters first defensive ring intact.",
            "risk_level": "medium",
            "timing_hint": "0:15 - 0:30",
        },
        {
            "step_number": 3,
            "action": "Deploy Heroes behind main push to support core breach",
            "unit_type": "hero",
            "unit_name": "Heroes",
            "quantity": None,
            "deploy_x": round(ex, 3),
            "deploy_y": round(ey, 3),
            "purpose": "Add high DPS and tanking for Town Hall / core defenses.",
            "explanation": "Following behind tanking troops keeps heroes alive for core abilities.",
            "expected_result": "Core defenses and Town Hall engaged.",
            "risk_level": "medium",
            "timing_hint": "0:25 - 0:45",
        },
    ]
    if spells:
        sp_name, sp_qty = spells[0]
        steps.append({
            "step_number": 4,
            "action": f"Drop {sp_name} spell over high-threat cluster",
            "unit_type": "spell",
            "unit_name": sp_name,
            "quantity": min(sp_qty, 2),
            "deploy_x": round(mid_pt["x"], 3),
            "deploy_y": round(mid_pt["y"], 3),
            "purpose": "Sustain or accelerate army through heavy defensive DPS.",
            "explanation": "Placed ahead of approximate troop route into high-threat zone.",
            "expected_result": "Main squad survives core splash/single-target fire.",
            "risk_level": "high",
            "timing_hint": "0:40 - 1:15",
        })
    steps.append({
        "step_number": len(steps) + 1,
        "action": "Deploy remaining cleanup troops and save Freeze/Hero abilities for Town Hall",
        "unit_type": "troop",
        "unit_name": troops[1][0] if len(troops) > 1 else "Wizard",
        "quantity": troops[1][1] if len(troops) > 1 else 4,
        "deploy_x": round(core_pt["x"], 3),
        "deploy_y": round(core_pt["y"], 3),
        "purpose": "Secure 2-3 stars and prevent time-fail.",
        "explanation": "Cleanup behind cleared compartments avoids defensive aggro.",
        "expected_result": "Remaining perimeter buildings cleared.",
        "risk_level": "low",
        "timing_hint": "1:15 - 3:00",
    })
    return steps


class BattleTacticianAgent:
    agent_name = "strategist_agent"

    def __init__(self, rules: RulesEngine | None = None, knowledge: GameKnowledgeEngine | None = None):
        self.knowledge = knowledge or GameKnowledgeEngine()
        self.rules = rules or RulesEngine(self.knowledge)

    def plan(
        self,
        *,
        scout_output: dict[str, Any],
        player: dict[str, Any],
        critic_output: dict[str, Any] | None = None,
        personalization: dict[str, Any] | None = None,
        revision_count: int = 0,
        llm: LLMProvider | None = None,
        max_retries: int = 2,
    ) -> AgentEnvelope:
        t0 = time.perf_counter()
        critic_output = critic_output or {}
        personalization = personalization or {}

        player_th = int(player.get("town_hall_level") or scout_output.get("enemy_town_hall") or 10)
        army_levels = player.get("army_levels") or {}
        player_troops = army_levels.get("troops", {})
        prefs = player.get("preferences") or {}
        pref_styles = prefs.get("preferred_attack_styles", [])
        learned = prefs.get("learned_weights", {})
        weaknesses = scout_output.get("weaknesses", [])
        hist_win_rates = personalization.get("strategy_win_rates", {})

        scored: list[tuple[float, str, dict[str, Any], list[str], list[str], list[dict[str, Any]]]] = []
        rejected: list[dict[str, Any]] = []

        for name, arch in ARCHETYPES.items():
            rule_evals = self.rules.validate_strategy(
                town_hall_level=player_th,
                troop_composition=arch["troops"],
                spells=arch["spells"],
                player_army_levels=army_levels,
                preferred_styles=pref_styles,
                attack_style=arch["style"],
                has_steps=True,
            )
            if self.rules.has_hard_violations(rule_evals):
                rejected.append({
                    "name": name,
                    "reason": "; ".join(r.explanation for r in rule_evals if r.status == "failed"),
                })
                continue

            sc, _, reasons, risks = _score_archetype(
                name, arch, player_th, player_troops, pref_styles, weaknesses, learned, hist_win_rates
            )
            if revision_count > 0 and critic_output.get("flagged_strategy") == name:
                sc = round(max(0.05, sc - 0.12), 3)
                reasons.append("Penalized after Critic feedback on prior revision")
            scored.append((sc, name, arch, reasons, risks, [r.model_dump() for r in rule_evals]))

        # Fallback if all archetypes failed hard constraints (e.g. very low TH)
        if not scored:
            lowest_name, lowest_arch = min(ARCHETYPES.items(), key=lambda kv: kv[1]["min_th"])
            scored.append((0.2, lowest_name, lowest_arch, ["Fallback lowest-TH archetype"], ["Below recommended TH"], []))

        scored.sort(key=lambda x: -x[0])
        top_sc, top_name, top_arch, top_reasons, top_risks, top_rules = scored[0]

        if revision_count > 0 and critic_output.get("recommended_adjustments"):
            top_reasons.append(f"Revised per Critic: {critic_output['recommended_adjustments'][0]}")

        entries = scout_output.get("entry_points") or [{"side": "south", "x": 0.5, "y": 0.97, "reason": "Default entry"}]
        entry = entries[0]
        route = OptimizationEngine.astar_approximate_route(
            start=(float(entry.get("x", 0.5)), float(entry.get("y", 0.95))),
            goal=(0.5, 0.5),
            threat_zones=scout_output.get("threat_zones", []),
        )
        steps = _build_steps(top_name, top_arch, entry, route)

        alternatives = [
            {
                "name": n,
                "attack_style": a["style"],
                "troop_composition": a["troops"],
                "spells": a["spells"],
                "rationale": "; ".join(r),
                "score": s,
                "rejected_reason": f"Ranked below {top_name} ({s:.2f} vs {top_sc:.2f})",
            }
            for s, n, a, r, _, _ in scored[1:4]
        ]

        narrative = f"Proposed {top_name} entering from {entry.get('side')} (heuristic score {top_sc:.2f})."
        source = llm.name if llm else "rule_based"
        is_mock = bool(llm.is_mock) if llm else False
        errors: list[str] = []
        attempt = 1

        if llm is not None:
            prompt = f"Generate strategy (rev {revision_count}) for TH{scout_output.get('enemy_town_hall')} -> {top_name}."
            for attempt in range(1, max_retries + 2):  # noqa: B007 - last value is reported after the loop
                try:
                    resp = llm.complete_json("Battle Strategist Agent", prompt, {"strategy": top_name, "rev": revision_count})
                    narrative = resp.get("narrative") or narrative
                    errors.clear()
                    break
                except LLMError as exc:
                    errors = [str(exc)]

        elapsed = round((time.perf_counter() - t0) * 1000, 2)
        heroes = list(army_levels.get("heroes", {}).keys()) or ["Barbarian King", "Archer Queen"]

        output = {
            "name": top_name,
            "selected_strategy": top_name,
            "attack_style": top_arch["style"],
            "troop_composition": dict(top_arch["troops"]),
            "army_composition": dict(top_arch["troops"]),
            "spells": dict(top_arch["spells"]),
            "spell_composition": dict(top_arch["spells"]),
            "heroes": heroes,
            "entry_point": entry,
            "attack_route": route,
            "steps": steps,
            "deployment_steps": steps,
            "alternatives": alternatives,
            "alternative_strategies": alternatives,
            "rejected_strategies": rejected,
            "constraints_checked": top_rules,
            "reasons": top_reasons,
            "risks": top_risks,
            "estimated_confidence": top_sc,
            "confidence": top_sc,
            "confidence_method": "rule_based_mcda_heuristic_not_calibrated_probability",
            "data_sources": [self.knowledge.version, source],
            "personalization_applied": bool(personalization or pref_styles or learned),
            "narrative": narrative,
            "source": source,
            "attempt": attempt,
        }

        explanation = make_explanation(
            agent_name=self.agent_name,
            decision=f"Selected {top_name} ({top_arch['style']}) over {len(alternatives)} alternative(s).",
            recommendation=f"Deploy {top_name} from {entry.get('side')} using A* approximate route.",
            evidence=top_reasons[:4],
            constraints_checked=[r["rule_id"] for r in top_rules],
            risks=top_risks,
            assumptions=["Route uses A* grid approximation, not exact Clash of Clans troop pathfinding."],
            confidence=top_sc,
            confidence_type="rule_based_score",
            data_sources=[self.knowledge.version, source],
            explanation=narrative,
        )

        return AgentEnvelope(
            agent_name=self.agent_name,
            status="failed" if errors else "completed",
            execution_time_ms=elapsed,
            source=source,
            is_mock=is_mock,
            input_summary={"player_th": player_th, "enemy_th": scout_output.get("enemy_town_hall"), "revision": revision_count},
            output=output,
            explanation=explanation,
            warnings=["Attack route is a strategic approximation, not an exact troop simulator."],
            errors=errors,
        )


def run_strategist(state: WarRoomState, llm: LLMProvider, max_retries: int = 2) -> dict[str, Any]:
    """LangGraph node wrapper preserving WarRoomState compatibility."""
    env = BattleTacticianAgent().plan(
        scout_output=state.get("scout_output", {}),
        player=state.get("player", {}),
        critic_output=state.get("critic_output", {}),
        personalization=state.get("personalization", {}),
        revision_count=state.get("revision_count", 0),
        llm=llm,
        max_retries=max_retries,
    )
    out = {**env.output, "agent_envelope": env.model_dump()}
    msg = {
        "agent_name": "strategist_agent",
        "message_type": "error" if env.errors else "proposal",
        "content": env.errors[0] if env.errors else env.output["narrative"],
        "payload": {
            "name": env.output["name"], "style": env.output["attack_style"],
            "estimated_confidence": env.output["estimated_confidence"], "revision": state.get("revision_count", 0),
        },
        "attempt": env.output.get("attempt", 1),
        "duration_ms": env.execution_time_ms,
    }
    statuses = {**state.get("agent_statuses", {}), "strategist_agent": "failed" if env.errors else "completed"}
    errors = list(state.get("errors", []))
    if env.errors:
        errors.append(f"strategist_agent: {env.errors[0]}")
    return {"strategist_output": out, "agent_statuses": statuses, "messages": [*state.get("messages", []), msg], "errors": errors}
