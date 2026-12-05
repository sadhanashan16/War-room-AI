"""Structured inter-agent communication and status tracking."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class StructuredAgentMessage(BaseModel):
    session_id: str | int
    sender_agent: str
    recipient_agent: str
    message_type: str
    debate_round: int = 0
    recommendation: str = ""
    supporting_evidence: list[str] = Field(default_factory=list)
    identified_risks: list[str] = Field(default_factory=list)
    confidence_or_uncertainty: str = "estimated"
    response_required: bool = False


def build_agent_message(
    *,
    session_id: str | int = 0,
    agent_name: str,
    recipient_agent: str = "orchestrator",
    message_type: str,
    content: str,
    debate_round: int = 0,
    recommendation: str = "",
    supporting_evidence: list[str] | None = None,
    identified_risks: list[str] | None = None,
    confidence_or_uncertainty: str = "estimated",
    response_required: bool = False,
    payload: dict[str, Any] | None = None,
    attempt: int = 1,
    duration_ms: float | None = None,
) -> dict[str, Any]:
    structured = StructuredAgentMessage(
        session_id=session_id,
        sender_agent=agent_name,
        recipient_agent=recipient_agent,
        message_type=message_type,
        debate_round=debate_round,
        recommendation=recommendation or content[:200],
        supporting_evidence=supporting_evidence or [],
        identified_risks=identified_risks or [],
        confidence_or_uncertainty=confidence_or_uncertainty,
        response_required=response_required,
    ).model_dump()
    merged_payload = {**(payload or {}), "structured": structured}
    return {
        "agent_name": agent_name,
        "message_type": message_type,
        "content": content,
        "payload": merged_payload,
        "attempt": attempt,
        "duration_ms": duration_ms,
    }


def merge_agent_status(state: dict[str, Any], agent_name: str, status: str) -> dict[str, str]:
    return {**state.get("agent_statuses", {}), agent_name: status}
