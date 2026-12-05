"""Agent 3: CRITIC / VERIFICATION AGENT.

Independently audits the Battle Tactician's proposal using RulesEngine + adversarial checks.
Hard constraint violations can NEVER be overridden by an LLM recommendation.
"""
from __future__ import annotations

import time
from typing import Any

from app.agents.state import WarRoomState
from app.integrations.llm.provider import LLMError, LLMProvider
from app.intelligence.explainability.explainer import make_explanation
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.intelligence.rules.engine import RulesEngine
from app.schemas.intelligence_engines import AgentEnvelope
from app.utils.game_knowledge import ARCHETYPES


class CriticVerificationAgent:
    agent_name = "critic_agent"

    def __init__(self, rules: RulesEngine | None = None, knowledge: GameKnowledgeEngine | None = None):
        self.knowledge = knowledge or GameKnowledgeEngine()
        self.rules = rules or RulesEngine(self.knowledge)

    def review(
        self,
        *,
        scout_output: dict[str, Any],
        strategist_output: dict[str, Any],
        player: dict[str, Any],
        revision_count: int = 0,
        max_revisions: int = 2,
        llm: LLMProvider | None = None,
        max_retries: int = 2,
    ) -> AgentEnvelope:
        t0 = time.perf_counter()
        player_th = int(player.get("town_hall_level") or 10)
        army_levels = player.get("army_levels") or {}
        sname = strategist_output.get("name", "")
        arch = ARCHETYPES.get(sname, {})

        troop_comp = strategist_output.get("troop_composition") or {}
        spells = strategist_output.get("spells") or {}
        heroes = strategist_output.get("heroes") or []
        steps = strategist_output.get("steps") or []

        rule_evals = self.rules.validate_strategy(
            town_hall_level=player_th,
            troop_composition=troop_comp,
            spells=spells,
            heroes=heroes,
            player_army_levels=army_levels,
            attack_style=strategist_output.get("attack_style"),
            has_steps=bool(steps),
        )

        violated_constraints: list[dict[str, Any]] = []
        structured_risks: list[dict[str, Any]] = []
        risk_texts: list[str] = []
        critical_issues: list[str] = []
        adjustments: list[str] = []

        for ev in rule_evals:
            if ev.status == "failed":
                violated_constraints.append(ev.model_dump())
                risk_texts.append(ev.explanation)
                if ev.category == "hard_constraint":
                    critical_issues.append(ev.explanation)
                structured_risks.append({
                    "category": ev.category,
                    "severity": ev.severity,
                    "evidence": ev.evidence,
                    "impact": ev.explanation,
                    "suggested_correction": ev.suggested_correction or "Fix violated constraint.",
                })
                if ev.suggested_correction:
                    adjustments.append(ev.suggested_correction)
            elif ev.status == "warning" and ev.category == "player_constraint":
                risk_texts.append(ev.explanation)
                structured_risks.append({
                    "category": "player_constraint",
                    "severity": ev.severity,
                    "evidence": ev.evidence,
                    "impact": ev.explanation,
                    "suggested_correction": ev.suggested_correction or "Verify player levels.",
                })
                if ev.suggested_correction:
                    adjustments.append(ev.suggested_correction)

        # Adversarial defensive counter check
        high_threats = set(scout_output.get("high_threat_defenses", []))
        counters = sorted(high_threats.intersection(set(arch.get("weak_vs", []))))
        if counters:
            msg = f"Enemy base has counters to {sname}: {', '.join(counters)}."
            risk_texts.append(msg)
            adj = f"Reserve Freeze/Heal spells specifically for {', '.join(counters)}."
            adjustments.append(adj)
            structured_risks.append({
                "category": "defensive_counter",
                "severity": "medium",
                "evidence": [f"scout_high_threat:{c}" for c in counters],
                "impact": msg,
                "suggested_correction": adj,
            })

        # Challenge high-exposure entry point
        entry = strategist_output.get("entry_point") or {}
        if float(entry.get("total", entry.get("ground_exposure", 0.0))) > 2.5:
            msg = f"Proposed entry side '{entry.get('side')}' has elevated defensive exposure."
            risk_texts.append(msg)
            adj = "Switch to second-lowest exposure entry point if funneling is contested."
            adjustments.append(adj)
            structured_risks.append({
                "category": "entry_exposure",
                "severity": "medium",
                "evidence": [f"entry_side={entry.get('side')}"],
                "impact": msg,
                "suggested_correction": adj,
            })

        missing_info = list(scout_output.get("missing_information", []))
        hard_failed = self.rules.has_hard_violations(rule_evals)
        needs_revision = (
            hard_failed
            or (revision_count < max_revisions and (not steps or bool(critical_issues)))
        )
        approved = (not hard_failed) and (not needs_revision)

        narrative = f"Critic audited {sname}: {len(structured_risks)} risk(s), hard_violations={hard_failed}, approved={approved}."
        source = llm.name if llm else "rule_based"
        is_mock = bool(llm.is_mock) if llm else False
        errors: list[str] = []
        attempt = 1

        if llm is not None:
            prompt = f"Critique {sname}: {len(risk_texts)} risks, hard_failed={hard_failed}, needs_revision={needs_revision}."
            for attempt in range(1, max_retries + 2):  # noqa: B007 - last value is reported after the loop
                try:
                    resp = llm.complete_json("Critic Agent", prompt, {"risks": risk_texts, "needs_revision": needs_revision})
                    narrative = resp.get("narrative") or narrative
                    errors.clear()
                    break
                except LLMError as exc:
                    errors = [str(exc)]

        elapsed = round((time.perf_counter() - t0) * 1000, 2)
        output = {
            "approved": approved,
            "needs_revision": needs_revision,
            "flagged_strategy": sname if needs_revision else None,
            "risks": risk_texts,
            "structured_risks": structured_risks,
            "critical_issues": critical_issues,
            "recommended_adjustments": adjustments,
            "violated_constraints": violated_constraints,
            "missing_information": missing_info,
            "revision_instructions": adjustments if needs_revision else [],
            "narrative": narrative,
            "source": source,
            "attempt": attempt,
        }

        explanation = make_explanation(
            agent_name=self.agent_name,
            decision=f"{'Rejected / requested revision' if needs_revision else 'Approved with caveats'} for {sname}.",
            recommendation=adjustments[0] if adjustments else "Proceed with proposed deployment sequence.",
            evidence=[e["impact"] for e in structured_risks[:4]] or ["All deterministic rules passed."],
            constraints_checked=[ev.rule_id for ev in rule_evals],
            risks=risk_texts,
            assumptions=["Hard constraints cannot be overridden by LLM output."],
            confidence=None,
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
            input_summary={"strategy": sname, "player_th": player_th, "revision": revision_count},
            output=output,
            explanation=explanation,
            warnings=missing_info,
            errors=errors,
        )


def run_critic(state: WarRoomState, llm: LLMProvider, max_retries: int = 2) -> dict[str, Any]:
    """LangGraph node wrapper preserving WarRoomState compatibility."""
    rev = state.get("revision_count", 0)
    max_rev = state.get("max_revisions", 2)
    env = CriticVerificationAgent().review(
        scout_output=state.get("scout_output", {}),
        strategist_output=state.get("strategist_output", {}),
        player=state.get("player", {}),
        revision_count=rev,
        max_revisions=max_rev,
        llm=llm,
        max_retries=max_retries,
    )
    out = {**env.output, "agent_envelope": env.model_dump()}
    needs_rev = bool(env.output["needs_revision"]) and rev < max_rev
    msg = {
        "agent_name": "critic_agent",
        "message_type": "error" if env.errors else "critique",
        "content": env.errors[0] if env.errors else env.output["narrative"],
        "payload": out,
        "attempt": env.output.get("attempt", 1),
        "duration_ms": env.execution_time_ms,
    }
    statuses = {**state.get("agent_statuses", {}), "critic_agent": "failed" if env.errors else "completed"}
    errors = list(state.get("errors", []))
    if env.errors:
        errors.append(f"critic_agent: {env.errors[0]}")
    return {
        "critic_output": out,
        "needs_revision": needs_rev,
        "revision_count": rev + (1 if needs_rev else 0),
        "agent_statuses": statuses,
        "messages": [*state.get("messages", []), msg],
        "errors": errors,
    }
