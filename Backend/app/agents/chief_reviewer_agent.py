"""Chief Reviewer: synthesizes agent outputs, resolves conflicts, and produces final recommendation.

Note: Chief Reviewer is a final workflow synthesizer/validator, not another independent specialist agent.
"""
from __future__ import annotations

import time
from typing import Any

from app.agents.state import WarRoomState
from app.integrations.llm.provider import LLMError, LLMProvider


def run_chief_reviewer(state: WarRoomState, llm: LLMProvider, max_retries: int = 2) -> dict[str, Any]:
    t0 = time.perf_counter()
    scout = state.get("scout_output", {})
    strat = state.get("strategist_output", {})
    critic = state.get("critic_output", {})
    resolution = state.get("conflict_resolution", {})

    risks = critic.get("risks", [])
    adjustments = critic.get("recommended_adjustments", [])
    base_conf = float(strat.get("estimated_confidence") or 0.5)
    final_conf = round(max(0.1, min(0.95, base_conf - 0.04 * len(risks))), 3)

    rejected = resolution.get("alternatives_rejected") or [
        {"name": a.get("name"), "score": a.get("score"), "reason": a.get("rejected_reason")}
        for a in (strat.get("alternatives") or [])
    ]
    requires_user_review = bool(resolution.get("requires_user_review", False))
    hard_passed = bool(resolution.get("hard_constraints_passed", True))

    rejection_summary = (
        "; ".join(f"{r['name']} ({r['reason']})" for r in rejected[:2])
        if rejected else "No alternative strategies were available."
    )

    final_summary = (
        f"Final Plan: {strat.get('name')} ({strat.get('attack_style')}) entering from "
        f"{(strat.get('entry_point') or {}).get('side', 'recommended side')}. "
        f"Reviewed {len(risks)} critic risk(s); {len(strat.get('steps', []))} steps finalized. "
        f"Alternatives rejected: {rejection_summary}."
    )
    if requires_user_review:
        final_summary += " [REQUIRES USER REVIEW: unresolved major issues or hard-constraint violations remain.]"

    final_explanation = {
        "recommended_action": f"Execute {strat.get('name')} from {(strat.get('entry_point') or {}).get('side', 'selected side')}",
        "reason": "; ".join(strat.get("reasons", [])) or "Best-scoring archetype for scouted base and player army.",
        "why_alternatives_rejected": rejected,
        "supporting_observations": [
            f"Enemy TH{scout.get('enemy_town_hall')} with {len(scout.get('threat_zones', []))} threat zone(s)",
            *[w.get("description", "") for w in scout.get("weaknesses", [])[:3]],
        ],
        "strategic_objective": "Secure core destruction and Town Hall while minimizing splash/air-defense exposure.",
        "expected_benefit": "Balances troop-level compatibility with lowest-exposure entry route.",
        "potential_risks": risks,
        "adjustments_applied": adjustments,
        "hard_constraints_passed": hard_passed,
        "requires_user_review": requires_user_review,
        "user_approval_status": "pending_user_approval",
        "confidence": final_conf,
        "confidence_is_estimated": True,
        "confidence_method": "rule_based_weighted_score_minus_critic_risk_penalty",
    }

    prompt = f"Finalize {strat.get('name')} with confidence={final_conf}."
    llm_resp: dict[str, Any] = {}
    last_err = None
    attempt = 0
    for attempt in range(1, max_retries + 2):  # noqa: B007 - last value is reported after the loop
        try:
            llm_resp = llm.complete_json("Chief Reviewer", prompt, {"summary": final_summary})
            last_err = None
            break
        except LLMError as exc:
            last_err = str(exc)

    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    out = {
        "selected_strategy": strat.get("name"),
        "final_summary": final_summary,
        "final_explanation": final_explanation,
        "estimated_confidence": final_conf,
        "hard_constraints_passed": hard_passed,
        "requires_user_review": requires_user_review,
        "user_approval_status": "pending_user_approval",
        "alternatives_rejected": rejected,
        "narrative": llm_resp.get("narrative") or final_summary,
        "source": llm.name,
    }
    msg = {
        "agent_name": "chief_reviewer_agent",
        "message_type": "error" if last_err else "decision",
        "content": last_err or out["narrative"],
        "payload": out,
        "attempt": attempt,
        "duration_ms": elapsed,
    }
    statuses = {**state.get("agent_statuses", {}), "chief_reviewer_agent": "failed" if last_err else "completed"}
    errors = list(state.get("errors", []))
    if last_err:
        errors.append(f"chief_reviewer_agent: {last_err}")
    return {"chief_output": out, "agent_statuses": statuses, "messages": [*state.get("messages", []), msg], "errors": errors}
