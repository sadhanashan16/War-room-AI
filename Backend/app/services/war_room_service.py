"""Orchestrates LangGraph War Room runs and persists executions, messages, strategies, steps, explanations."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import utcnow
from app.integrations.llm.provider import LLMProvider, get_llm_provider
from app.intelligence.explainability.explainer import build_explanations
from app.models import (
    AgentExecution,
    AgentMessage,
    AttackHistory,
    AttackStep,
    AttackStrategy,
    StrategyAlternative,
    StrategyExplanation,
    User,
)
from app.orchestration.debate import MAX_ALLOWED_REVISION_ROUNDS
from app.orchestration.workflow import build_war_room_graph
from app.repositories import Repository
from app.schemas.strategy import WarRoomRunIn
from app.services.base_service import AnalysisService, BaseService
from app.services.user_service import PlayerService
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)


class WarRoomService:
    def __init__(self, db: Session, llm: LLMProvider | None = None):
        self.db = db
        self.llm = llm
        self.exec_repo = Repository(AgentExecution, db)

    def run(self, user: User, data: WarRoomRunIn, event_cb=None) -> tuple[AgentExecution, AttackStrategy]:
        base = BaseService(self.db).get(user, data.enemy_base_id)
        analysis = (
            AnalysisService(self.db).get(user, data.analysis_id)
            if data.analysis_id
            else AnalysisService(self.db).latest_for_base(user, base.id)
        )
        player = PlayerService(self.db).get_optional(user.id)
        provider = self.llm or get_llm_provider(data.llm_provider)

        execution = self.exec_repo.create(
            user_id=user.id,
            enemy_base_id=base.id,
            analysis_id=analysis.id if analysis else None,
            status="running",
            llm_provider=provider.name,
            started_at=utcnow(),
        )

        def _publish(ev_type: str, payload: dict):
            ws_manager.emit_from_sync(user.id, ev_type, {"execution_id": execution.id, **payload})
            if event_cb:
                event_cb(ev_type, {"execution_id": execution.id, **payload})

        strategist_runs = 0

        def _on_step(agent_name: str, delta: dict):
            nonlocal strategist_runs
            if agent_name.endswith(":started"):
                _publish("agent_started", {"agent": delta.get("agent"), "revision_count": delta.get("revision_count", 0)})
                return
            if agent_name == "scout_agent":
                _publish("analysis_completed", {"agent": agent_name, "statuses": delta.get("agent_statuses", {})})
            elif agent_name == "strategist_agent":
                strategist_runs += 1
                ev = "strategy_revised" if strategist_runs > 1 else "strategy_proposed"
                _publish(ev, {
                    "agent": agent_name,
                    "strategy": (delta.get("strategist_output") or {}).get("name"),
                    "revision_round": max(strategist_runs - 1, 0),
                })
            elif agent_name == "critic_agent":
                critic_out = delta.get("critic_output") or {}
                if delta.get("needs_revision") or critic_out.get("risks"):
                    _publish("critic_objection_raised", {"agent": agent_name, "risks": critic_out.get("risks", []), "needs_revision": delta.get("needs_revision", False)})
                _publish("verification_completed", {"agent": agent_name, "approved": critic_out.get("approved", False)})
            elif agent_name == "chief_reviewer_agent":
                _publish("final_recommendation_generated", {"agent": agent_name, "strategy": (delta.get("chief_output") or {}).get("selected_strategy")})

        hist_rows = [
            {
                "battle_id": h.battle_id, "battle_date": h.battle_date.isoformat() if h.battle_date else None,
                "strategy_name": h.strategy_name, "result": h.result, "stars": h.stars,
                "destruction_percentage": h.destruction_percentage, "mistakes": h.mistakes,
            }
            for h in self.db.scalars(select(AttackHistory).where(AttackHistory.user_id == user.id).order_by(AttackHistory.id.asc())).all()
        ]

        graph = build_war_room_graph(llm=provider, on_step=_on_step)
        requested_rev = settings.AGENT_MAX_REVISIONS if data.max_revisions is None else data.max_revisions
        initial_state = {
            "execution_id": execution.id,
            "user_id": user.id,
            "enemy_base_id": base.id,
            "analysis_id": analysis.id if analysis else None,
            "enemy_base": {
                "id": base.id, "town_hall_level": base.town_hall_level,
                "image_path": base.image_path, "known_defenses": base.known_defenses or [],
            },
            "analysis": {
                "id": analysis.id,
                "entry_points": analysis.entry_points,
                "threat_zones": analysis.threat_zones,
                "weaknesses": analysis.weaknesses,
                "attack_routes": analysis.attack_routes,
                "structures": [
                    {"structure_type": s.structure_type, "x": s.x, "y": s.y, "level": s.level, "source": s.source}
                    for s in analysis.structures
                ],
            } if analysis else {},
            "player": {
                "town_hall_level": player.town_hall_level if player else base.town_hall_level,
                "army_levels": player.army_levels if player else {},
                "preferences": {
                    "preferred_attack_styles": player.preferences.preferred_attack_styles if player and player.preferences else [],
                    "learned_weights": player.preferences.learned_weights if player and player.preferences else {},
                },
                "history_rows": hist_rows,
            },
            "user_notes": data.user_notes,
            "revision_count": 0,
            "max_revisions": min(requested_rev, MAX_ALLOWED_REVISION_ROUNDS),
            "agent_statuses": {},
            "messages": [],
            "errors": [],
            "llm_provider": provider.name,
        }

        try:
            final_state = graph.invoke(initial_state)
        except Exception as exc:  # noqa: BLE001
            logger.exception("LangGraph execution failed")
            execution.status = "failed"
            execution.error_message = str(exc)
            execution.completed_at = utcnow()
            self.db.flush()
            raise

        for m in final_state.get("messages", []):
            execution.messages.append(AgentMessage(**m))

        strat_out = final_state.get("strategist_output", {})
        chief_out = final_state.get("chief_output", {})
        strategy = AttackStrategy(
            user_id=user.id,
            enemy_base_id=base.id,
            execution_id=execution.id,
            name=strat_out.get("name", "Custom Strategy"),
            attack_style=strat_out.get("attack_style", "unknown"),
            troop_composition=strat_out.get("troop_composition", {}),
            spells=strat_out.get("spells", {}),
            heroes=strat_out.get("heroes", []),
            entry_point=strat_out.get("entry_point", {}),
            summary=chief_out.get("final_summary"),
            confidence=chief_out.get("estimated_confidence"),
            confidence_is_estimated=True,
            source=provider.name,
            status="proposed",
            is_final=True,
        )
        for alt in strat_out.get("alternatives", []):
            strategy.alternatives.append(StrategyAlternative(**alt))
        for st in strat_out.get("steps", []):
            strategy.steps.append(AttackStep(**st))
        for exp in build_explanations(final_state, source=provider.name):
            strategy.explanations.append(StrategyExplanation(execution_id=execution.id, **exp))

        self.db.add(strategy)
        self.db.flush()

        execution.status = "completed" if not final_state.get("errors") else "completed_with_warnings"
        execution.current_agent = "chief_reviewer_agent"
        execution.revision_count = final_state.get("revision_count", 0)
        execution.agent_statuses = final_state.get("agent_statuses", {})
        execution.final_state = {
            "strategy_id": strategy.id,
            "selected_strategy": chief_out.get("selected_strategy"),
            "final_summary": chief_out.get("final_summary"),
            "requires_user_review": chief_out.get("requires_user_review", False),
            "user_approval_status": "pending_user_approval",
            "unresolved_risks": (final_state.get("conflict_resolution") or {}).get("unresolved_risks", []),
            "alternatives_rejected": chief_out.get("alternatives_rejected", []),
            "errors": final_state.get("errors", []),
        }
        execution.completed_at = utcnow()
        self.db.flush()
        return execution, strategy

    def get_execution(self, user: User, exec_id: int) -> AgentExecution:
        return self.exec_repo.get_owned(exec_id, user.id)

    def list_executions(self, user: User, page: int, page_size: int):
        return self.exec_repo.list_owned(user.id, page=page, page_size=page_size)
