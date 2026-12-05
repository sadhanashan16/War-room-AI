"""Battle lifecycle, step-by-step guidance, progress tracking, and attack history."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationAppError
from app.database.session import utcnow
from app.models import (
    AttackHistory,
    AttackStep,
    AttackStrategy,
    Battle,
    BattleEvent,
    BattleProgress,
    EnemyBase,
    User,
)
from app.repositories import Repository
from app.schemas.battle import BattleCompleteIn, BattleCreate, BattleEventIn, StepProgressUpdateIn
from app.services.companion_service import CompanionService
from app.services.strategy_service import StrategyService
from app.services.user_service import PlayerService


class BattleService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = Repository(Battle, db)
        self.hist_repo = Repository(AttackHistory, db)

    def create(self, user: User, data: BattleCreate) -> Battle:
        player = PlayerService(self.db).get_optional(user.id)
        strat = StrategyService(self.db).get(user, data.strategy_id) if data.strategy_id else None
        enemy_base_id = data.enemy_base_id or (strat.enemy_base_id if strat else None)
        battle = Battle(
            user_id=user.id,
            player_id=player.id if player else None,
            strategy_id=strat.id if strat else None,
            enemy_base_id=enemy_base_id,
            battle_type=data.battle_type,
            status="in_progress" if data.start_immediately else "planned",
            started_at=utcnow() if data.start_immediately else None,
            current_step=1,
            progress_percentage=0.0,
        )
        if strat:
            strat.status = "selected"
            for st in strat.steps:
                battle.progress.append(BattleProgress(attack_step_id=st.id, step_number=st.step_number, status="pending"))
        self.db.add(battle)
        self.db.flush()

        if strat and strat.steps:
            first = strat.steps[0]
            CompanionService(self.db).notify(
                user.id, battle_id=battle.id, strategy_id=strat.id, step_number=first.step_number,
                category="next_step", priority="high",
                title=f"Step 1: {first.unit_name or 'Start'}",
                message=first.action, explanation=first.explanation,
            )
        return battle

    def get(self, user: User, battle_id: int) -> Battle:
        return self.repo.get_owned(battle_id, user.id)

    def list(self, user: User, page: int, page_size: int, status: str | None = None):
        filters = [Battle.status == status] if status else []
        return self.repo.list_owned(user.id, filters=filters, page=page, page_size=page_size)

    def start(self, user: User, battle_id: int) -> Battle:
        b = self.get(user, battle_id)
        if b.status == "completed":
            raise ValidationAppError("Battle already completed")
        b.status = "in_progress"
        b.started_at = b.started_at or utcnow()
        b.events.append(BattleEvent(event_type="status_change", description="Battle started", reported_by="player"))
        self.db.flush()
        return b

    def _recompute_progress(self, b: Battle) -> None:
        total = len(b.progress)
        if total == 0:
            b.progress_percentage = 0.0
            return
        done = sum(1 for p in b.progress if p.status in ("completed", "skipped"))
        b.progress_percentage = round(100.0 * done / total, 1)
        pending = [p.step_number for p in sorted(b.progress, key=lambda x: x.step_number) if p.status == "pending"]
        b.current_step = pending[0] if pending else total

    def update_step(self, user: User, battle_id: int, step_number: int, data: StepProgressUpdateIn) -> Battle:
        b = self.get(user, battle_id)
        if b.status == "planned":
            b.status = "in_progress"
            b.started_at = b.started_at or utcnow()
        prog = next((p for p in b.progress if p.step_number == step_number), None)
        if not prog:
            raise NotFoundError(f"Step {step_number} not found in battle {battle_id}")
        prog.status = data.status
        prog.note = data.note
        prog.completed_at = utcnow() if data.status == "completed" else None
        self._recompute_progress(b)
        b.events.append(BattleEvent(
            event_type="step_updated", step_number=step_number,
            description=f"Step {step_number} marked {data.status}", reported_by="player",
        ))
        self.db.flush()

        # Notify next pending step
        if b.strategy_id:
            next_step = self.db.scalar(
                select(AttackStep).where(AttackStep.strategy_id == b.strategy_id, AttackStep.step_number == b.current_step)
            )
            if next_step and next_step.step_number != step_number:
                CompanionService(self.db).notify(
                    user.id, battle_id=b.id, strategy_id=b.strategy_id, step_number=next_step.step_number,
                    category="next_step", priority="high",
                    title=f"Next Step #{next_step.step_number}: {next_step.unit_name or ''}".strip(),
                    message=next_step.action, explanation=next_step.explanation,
                )
        return b

    def report_event(self, user: User, battle_id: int, data: BattleEventIn) -> Battle:
        b = self.get(user, battle_id)
        ev = BattleEvent(**data.model_dump(), reported_by="player")
        b.events.append(ev)
        self.db.flush()
        CompanionService(self.db).notify(
            user.id, battle_id=b.id, strategy_id=b.strategy_id, step_number=data.step_number,
            category="warning", priority="high",
            title=f"Battle Alert: {data.event_type.replace('_', ' ').title()}",
            message=f"Player reported: {data.description}. Consider holding remaining Freeze/Hero abilities for recovery.",
            explanation="Contextual reminder triggered by unexpected battle event.",
        )
        return b

    def next_action(self, user: User, battle_id: int) -> dict:
        b = self.get(user, battle_id)
        if not b.strategy_id:
            return {"battle_id": b.id, "status": b.status, "next_step": None, "message": "No strategy attached."}
        step = self.db.scalar(
            select(AttackStep).where(AttackStep.strategy_id == b.strategy_id, AttackStep.step_number == b.current_step)
        )
        prog = next((p for p in b.progress if p.step_number == b.current_step), None)
        return {
            "battle_id": b.id,
            "status": b.status,
            "progress_percentage": b.progress_percentage,
            "current_step": b.current_step,
            "step_status": prog.status if prog else None,
            "next_step": {
                "step_number": step.step_number, "action": step.action, "unit_type": step.unit_type,
                "unit_name": step.unit_name, "quantity": step.quantity,
                "deploy_x": step.deploy_x, "deploy_y": step.deploy_y,
                "explanation": step.explanation, "risk_level": step.risk_level, "timing_hint": step.timing_hint,
            } if step else None,
        }

    def complete(self, user: User, battle_id: int, data: BattleCompleteIn) -> Battle:
        b = self.get(user, battle_id)
        b.status = "completed"
        b.completed_at = utcnow()
        b.started_at = b.started_at or b.completed_at
        b.result = data.result
        b.stars = data.stars
        b.destruction_percentage = data.destruction_percentage
        b.player_feedback = data.player_feedback
        b.feedback_rating = data.feedback_rating
        b.mistakes = data.mistakes
        b.events.append(BattleEvent(
            event_type="battle_completed",
            description=f"{data.result.upper()} ({data.stars} stars, {data.destruction_percentage}%)",
            reported_by="player",
        ))
        self.db.flush()
        self._record_history(user, b)
        return b

    def _record_history(self, user: User, b: Battle) -> AttackHistory:
        existing = self.db.scalar(select(AttackHistory).where(AttackHistory.battle_id == b.id))
        strat = self.db.get(AttackStrategy, b.strategy_id) if b.strategy_id else None
        base = self.db.get(EnemyBase, b.enemy_base_id) if b.enemy_base_id else None
        player = PlayerService(self.db).get_optional(user.id)
        steps_done = sum(1 for p in b.progress if p.status == "completed")
        payload = {
            "user_id": user.id, "battle_id": b.id, "strategy_id": b.strategy_id,
            "enemy_base_id": b.enemy_base_id,
            "strategy_name": strat.name if strat else None,
            "attack_style": strat.attack_style if strat else None,
            "enemy_town_hall": base.town_hall_level if base else None,
            "player_town_hall": player.town_hall_level if player else None,
            "troop_composition": strat.troop_composition if strat else {},
            "result": b.result, "stars": b.stars, "destruction_percentage": b.destruction_percentage,
            "agent_summary": {"execution_id": strat.execution_id} if strat else {},
            "explanation_summary": strat.summary if strat else None,
            "player_feedback": b.player_feedback,
            "steps_completed": steps_done, "steps_total": len(b.progress),
            "mistakes": b.mistakes or [],
            "metrics": {"progress_percentage": b.progress_percentage, "rating": b.feedback_rating},
            "battle_date": b.completed_at or utcnow(),
        }
        if existing:
            return self.hist_repo.update(existing, payload)
        return self.hist_repo.create(**payload)

    def list_history(
        self, user: User, page: int, page_size: int, *,
        result: str | None = None, attack_style: str | None = None,
        strategy_name: str | None = None, date_from: datetime | None = None, date_to: datetime | None = None,
    ):
        filters = []
        if result:
            filters.append(AttackHistory.result == result)
        if attack_style:
            filters.append(AttackHistory.attack_style == attack_style)
        if strategy_name:
            filters.append(AttackHistory.strategy_name.ilike(f"%{strategy_name}%"))
        if date_from:
            filters.append(AttackHistory.battle_date >= date_from)
        if date_to:
            filters.append(AttackHistory.battle_date <= date_to)
        return self.hist_repo.list_owned(user.id, filters=filters, page=page, page_size=page_size)

    def get_history(self, user: User, history_id: int) -> AttackHistory:
        return self.hist_repo.get_owned(history_id, user.id)
