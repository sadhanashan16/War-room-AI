"""Consolidated Live War Room Control Dashboard service."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AgentExecution,
    AttackHistory,
    AttackStrategy,
    BaseAnalysis,
    Battle,
    Notification,
    UpgradeRecommendation,
    User,
)
from app.schemas.base import BaseAnalysisOut
from app.schemas.battle import AttackHistoryOut, BattleOut, NotificationOut
from app.schemas.strategy import AgentExecutionOut, AttackStrategyOut
from app.schemas.upgrade import UpgradeRecommendationOut
from app.schemas.user import PlayerProfileOut
from app.schemas.village import VillageOut
from app.services.intelligence_service import IntelligenceService
from app.services.user_service import PlayerService
from app.services.village_service import VillageService


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_war_room_dashboard(self, user: User) -> dict:
        player = PlayerService(self.db).get_optional(user.id)
        latest_analysis = self.db.scalar(
            select(BaseAnalysis).where(BaseAnalysis.user_id == user.id).order_by(BaseAnalysis.id.desc())
        )
        latest_exec = self.db.scalar(
            select(AgentExecution).where(AgentExecution.user_id == user.id).order_by(AgentExecution.id.desc())
        )
        current_strategy = self.db.scalar(
            select(AttackStrategy).where(AttackStrategy.user_id == user.id).order_by(AttackStrategy.id.desc())
        )
        current_battle = self.db.scalar(
            select(Battle).where(Battle.user_id == user.id).order_by(Battle.id.desc())
        )
        notifications = list(self.db.scalars(
            select(Notification).where(Notification.user_id == user.id).order_by(Notification.id.desc()).limit(10)
        ).all())
        recent_history = list(self.db.scalars(
            select(AttackHistory).where(AttackHistory.user_id == user.id).order_by(AttackHistory.id.desc()).limit(5)
        ).all())
        perf = IntelligenceService(self.db).performance_summary(user)
        village = VillageService(self.db).get_optional(user.id)
        if village:
            VillageService(self.db).refresh_upgrades(village)
        pending_upgrades = list(self.db.scalars(
            select(UpgradeRecommendation)
            .where(UpgradeRecommendation.user_id == user.id, UpgradeRecommendation.status == "pending")
            .order_by(UpgradeRecommendation.priority.asc())
            .limit(5)
        ).all())

        v_out = None
        if village:
            v_out = VillageOut.model_validate(village)
            v_out.active_upgrades = VillageService.active_upgrades(village)

        return {
            "player_profile": PlayerProfileOut.model_validate(player) if player else None,
            "latest_base_analysis": BaseAnalysisOut.model_validate(latest_analysis) if latest_analysis else None,
            "agent_execution": AgentExecutionOut.model_validate(latest_exec) if latest_exec else None,
            "current_strategy": AttackStrategyOut.model_validate(current_strategy) if current_strategy else None,
            "current_battle": BattleOut.model_validate(current_battle) if current_battle else None,
            "notifications": [NotificationOut.model_validate(n) for n in notifications],
            "recent_attack_history": [AttackHistoryOut.model_validate(h) for h in recent_history],
            "performance_summary": perf,
            "village_progression": v_out,
            "pending_upgrade_recommendations": [UpgradeRecommendationOut.model_validate(u) for u in pending_upgrades],
        }
