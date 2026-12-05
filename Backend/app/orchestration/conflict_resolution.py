"""Evidence-based conflict resolution between Strategist, Critic, and Scout.

Rules:
- Hard game constraints override agent preferences.
- Evidence-backed decisions take priority over unsupported assumptions.
- Disagreements are evaluated using measurable criteria (never simple majority voting).
- Unresolved disagreements are preserved and flagged for user review.
"""
from __future__ import annotations

from typing import Any


def resolve_conflicts(
    *,
    scout_output: dict[str, Any],
    strategist_output: dict[str, Any],
    critic_output: dict[str, Any],
    revision_count: int = 0,
    max_revisions: int = 2,
) -> dict[str, Any]:
    violated = critic_output.get("violated_constraints") or []
    hard_violations = [v for v in violated if v.get("category") == "hard_constraint"]
    risks = list(critic_output.get("risks") or [])
    adjustments = list(critic_output.get("recommended_adjustments") or [])
    still_needs_rev = bool(critic_output.get("needs_revision", False))

    requires_user_review = bool(hard_violations) or still_needs_rev or (revision_count >= max_revisions and bool(critic_output.get("critical_issues")))
    selected_name = strategist_output.get("name", "Unknown")
    alternatives = strategist_output.get("alternatives") or []
    rejected_reasons = [
        {"name": a.get("name"), "score": a.get("score"), "reason": a.get("rejected_reason")}
        for a in alternatives
    ]

    return {
        "method": "evidence_and_constraint_hierarchy_not_majority_vote",
        "hard_constraints_passed": len(hard_violations) == 0,
        "hard_violations": hard_violations,
        "unresolved_risks": risks,
        "unresolved_risk_count": len(risks),
        "adjustments_carried_forward": adjustments,
        "scout_entry_used": (strategist_output.get("entry_point") or {}).get("side"),
        "scout_missing_info": scout_output.get("missing_information") or [],
        "selected_strategy": selected_name,
        "selected_score": strategist_output.get("estimated_confidence"),
        "alternatives_rejected": rejected_reasons,
        "requires_user_review": requires_user_review,
        "user_approval_status": "pending_user_approval",
        "resolution_status": (
            "blocked_by_hard_constraint"
            if hard_violations
            else "requires_user_review"
            if requires_user_review
            else "resolved_with_caveats"
            if risks
            else "verified_consensus"
        ),
    }
