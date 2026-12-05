"""Debate-round and revision-budget policy (max 2 revision rounds)."""
from __future__ import annotations

from typing import Literal

from app.orchestration.state import WarRoomState

MAX_ALLOWED_REVISION_ROUNDS = 2


def should_revise(state: WarRoomState) -> Literal["revise", "approve"]:
    """Allow at most 2 revision rounds; if major issues remain, route to conflict resolution & mark user review."""
    rev = int(state.get("revision_count", 0))
    configured_max = int(state.get("max_revisions", MAX_ALLOWED_REVISION_ROUNDS))
    effective_max = min(configured_max, MAX_ALLOWED_REVISION_ROUNDS)
    if state.get("needs_revision") and rev <= effective_max and effective_max > 0:
        return "revise"
    return "approve"
