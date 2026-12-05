"""LangGraph multi-agent War Room orchestration graph.

Workflow:
1. Input validation (WarRoomService / initial state)
2. Scout Agent analyzes base
3. Adaptive Intelligence provides historical player context (if sufficient)
4. Battle Tactician generates initial strategy
5. Critic Agent challenges proposal
6. Conditional Debate Revision (max 2 rounds) -> Tactician -> Critic
7. Conflict Resolution (hard constraints override preferences; no majority voting)
8. Chief Reviewer synthesizes final recommendation + user-approval flag
"""
from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from langgraph.graph import END, START, StateGraph

from app.agents.adaptive_agent import AdaptiveIntelligenceAgent
from app.agents.chief_reviewer_agent import run_chief_reviewer
from app.agents.critic_agent import run_critic
from app.agents.scout_agent import run_scout
from app.agents.strategist_agent import run_strategist
from app.core.config import settings
from app.integrations.llm.provider import LLMProvider, get_llm_provider
from app.orchestration.communication import build_agent_message, merge_agent_status
from app.orchestration.conflict_resolution import resolve_conflicts
from app.orchestration.debate import MAX_ALLOWED_REVISION_ROUNDS, should_revise
from app.orchestration.state import WarRoomState

logger = logging.getLogger("warroom.orchestration")


def _enrich_last_message(state: WarRoomState, res: dict[str, Any], agent_name: str) -> dict[str, Any]:
    """Ensure the latest message carries full StructuredAgentMessage metadata."""
    msgs = list(res.get("messages") or [])
    if not msgs:
        return res
    last = msgs[-1]
    sid = state.get("execution_id", 0)
    rev = int(res.get("revision_count", state.get("revision_count", 0)))

    recipient_map = {
        "scout_agent": "strategist_agent",
        "strategist_agent": "critic_agent",
        "critic_agent": "strategist_agent" if res.get("needs_revision") else "chief_reviewer_agent",
        "chief_reviewer_agent": "user",
    }
    payload = last.get("payload") or {}
    if "structured" not in payload:
        enriched = build_agent_message(
            session_id=sid,
            agent_name=agent_name,
            recipient_agent=recipient_map.get(agent_name, "orchestrator"),
            message_type=last.get("message_type", "observation"),
            content=last.get("content", ""),
            debate_round=rev,
            recommendation=str(payload.get("name") or payload.get("selected_strategy") or last.get("content", ""))[:200],
            supporting_evidence=[
                str(x) for x in (
                    payload.get("reasons")
                    or payload.get("high_threat_defenses")
                    or []
                )[:4]
            ] if isinstance(payload, dict) else [],
            identified_risks=[str(r) for r in (payload.get("risks", []) if isinstance(payload, dict) else [])[:5]],
            confidence_or_uncertainty=str(payload.get("estimated_confidence", "estimated")),
            response_required=(agent_name in ("scout_agent", "strategist_agent") or bool(res.get("needs_revision"))),
            payload=payload,
            attempt=int(last.get("attempt", 1)),
            duration_ms=last.get("duration_ms"),
        )
        msgs[-1] = enriched
        res = {**res, "messages": msgs}
    return res


def build_war_room_graph(
    llm: LLMProvider | None = None,
    max_retries: int | None = None,
    on_step: Callable[[str, dict], None] | None = None,
):
    provider = llm or get_llm_provider()
    retries = settings.AGENT_MAX_RETRIES if max_retries is None else max_retries

    def _emit(event_name: str, payload: dict[str, Any]) -> None:
        if on_step:
            on_step(event_name, payload)

    def _wrap(name: str, fn):
        def node(state: WarRoomState) -> dict:
            _emit(f"{name}:started", {"agent": name, "revision_count": state.get("revision_count", 0)})
            try:
                res = fn(state, provider, retries)
                res = _enrich_last_message(state, res, name)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Agent %s failed", name)
                err_msg = build_agent_message(
                    session_id=state.get("execution_id", 0),
                    agent_name=name,
                    recipient_agent="orchestrator",
                    message_type="error",
                    content=f"Agent unavailable: {exc}",
                    debate_round=int(state.get("revision_count", 0)),
                    identified_risks=[str(exc)],
                    confidence_or_uncertainty="unavailable",
                )
                res = {
                    "agent_statuses": merge_agent_status(state, name, "failed"),
                    "messages": [*state.get("messages", []), err_msg],
                    "errors": [*state.get("errors", []), f"{name}: {exc}"],
                    "needs_revision": False,
                }
            _emit(name, res)
            return res

        return node

    def _adaptive_node(state: WarRoomState) -> dict:
        player = state.get("player", {})
        history_rows = player.get("history_rows") or []
        pers = dict(state.get("personalization") or {})
        if history_rows:
            env = AdaptiveIntelligenceAgent().analyze_and_recommend(
                player_th=int(player.get("town_hall_level") or 10),
                army_levels=player.get("army_levels") or {},
                preferred_styles=(player.get("preferences") or {}).get("preferred_attack_styles", []),
                preferred_troops=[],
                learned_weights=(player.get("preferences") or {}).get("learned_weights", {}),
                history_rows=history_rows,
                enemy_th=(state.get("enemy_base") or {}).get("town_hall_level"),
            )
            strat_comp = env.output["behaviour_summary"].get("strategy_comparison", [])
            pers = {
                **pers,
                "adaptation_status": env.output["adaptation_status"],
                "sample_size": env.output["sample_size"],
                "strategy_win_rates": {
                    s["strategy_name"]: (s["win_rate"] / 100.0)
                    for s in strat_comp if s.get("win_rate") is not None
                },
            }
        else:
            pers = {**pers, "adaptation_status": "insufficient_history", "sample_size": 0}
        return {"personalization": pers}

    def _resolve_node(state: WarRoomState) -> dict:
        max_rev = min(int(state.get("max_revisions", MAX_ALLOWED_REVISION_ROUNDS)), MAX_ALLOWED_REVISION_ROUNDS)
        resolution = resolve_conflicts(
            scout_output=state.get("scout_output", {}),
            strategist_output=state.get("strategist_output", {}),
            critic_output=state.get("critic_output", {}),
            revision_count=int(state.get("revision_count", 0)),
            max_revisions=max_rev,
        )
        return {"conflict_resolution": resolution}

    graph = StateGraph(WarRoomState)
    graph.add_node("scout", _wrap("scout_agent", run_scout))
    graph.add_node("adaptive_context", _adaptive_node)
    graph.add_node("strategist", _wrap("strategist_agent", run_strategist))
    graph.add_node("critic", _wrap("critic_agent", run_critic))
    graph.add_node("resolve_conflicts", _resolve_node)
    graph.add_node("chief_reviewer", _wrap("chief_reviewer_agent", run_chief_reviewer))

    graph.add_edge(START, "scout")
    graph.add_edge("scout", "adaptive_context")
    graph.add_edge("adaptive_context", "strategist")
    graph.add_edge("strategist", "critic")
    graph.add_conditional_edges("critic", should_revise, {"revise": "strategist", "approve": "resolve_conflicts"})
    graph.add_edge("resolve_conflicts", "chief_reviewer")
    graph.add_edge("chief_reviewer", END)
    return graph.compile()
