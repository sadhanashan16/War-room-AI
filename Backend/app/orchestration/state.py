"""Canonical shared workflow state for the multi-agent War Room orchestration."""
from __future__ import annotations

from typing import Any, TypedDict


class WarRoomState(TypedDict, total=False):
    execution_id: int
    user_id: int
    enemy_base_id: int
    analysis_id: int | None
    # Inputs
    enemy_base: dict[str, Any]
    analysis: dict[str, Any]
    player: dict[str, Any]
    memories: list[dict[str, Any]]
    personalization: dict[str, Any]
    user_notes: str | None
    # Agent outputs
    scout_output: dict[str, Any]
    strategist_output: dict[str, Any]
    critic_output: dict[str, Any]
    chief_output: dict[str, Any]
    conflict_resolution: dict[str, Any]
    # Workflow control
    revision_count: int
    max_revisions: int
    needs_revision: bool
    agent_statuses: dict[str, str]
    messages: list[dict[str, Any]]
    errors: list[str]
    llm_provider: str
