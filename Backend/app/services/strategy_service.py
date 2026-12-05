"""Strategy & explanation CRUD service."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models import AttackStep, AttackStrategy, StrategyExplanation, User
from app.repositories import Repository
from app.schemas.strategy import AttackStrategyCreate, AttackStrategyUpdate


class StrategyService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = Repository(AttackStrategy, db)

    def create(self, user: User, data: AttackStrategyCreate) -> AttackStrategy:
        payload = data.model_dump(exclude={"steps"})
        strat = AttackStrategy(user_id=user.id, source="manual", confidence_is_estimated=True, **payload)
        for st in data.steps:
            strat.steps.append(AttackStep(**st.model_dump()))
        self.db.add(strat)
        self.db.flush()
        return strat

    def get(self, user: User, strategy_id: int) -> AttackStrategy:
        return self.repo.get_owned(strategy_id, user.id)

    def list(self, user: User, page: int, page_size: int, enemy_base_id: int | None = None):
        filters = [AttackStrategy.enemy_base_id == enemy_base_id] if enemy_base_id else []
        return self.repo.list_owned(user.id, filters=filters, page=page, page_size=page_size)

    def update(self, user: User, strategy_id: int, data: AttackStrategyUpdate) -> AttackStrategy:
        strat = self.get(user, strategy_id)
        return self.repo.update(strat, data.model_dump(exclude_unset=True))

    def select(self, user: User, strategy_id: int) -> AttackStrategy:
        strat = self.get(user, strategy_id)
        strat.status = "selected"
        self.db.flush()
        return strat

    def delete(self, user: User, strategy_id: int) -> None:
        self.repo.delete(self.get(user, strategy_id))

    def explanations_for_strategy(self, user: User, strategy_id: int) -> list[StrategyExplanation]:
        strat = self.get(user, strategy_id)
        return strat.explanations

    def get_explanation(self, user: User, explanation_id: int) -> StrategyExplanation:
        exp = self.db.get(StrategyExplanation, explanation_id)
        if not exp:
            raise NotFoundError(f"Explanation {explanation_id} not found")
        self.get(user, exp.strategy_id)  # enforce ownership
        return exp

    def list_explanations(self, user: User, strategy_id: int | None = None) -> list[StrategyExplanation]:
        stmt = (
            select(StrategyExplanation)
            .join(AttackStrategy, AttackStrategy.id == StrategyExplanation.strategy_id)
            .where(AttackStrategy.user_id == user.id)
        )
        if strategy_id is not None:
            stmt = stmt.where(StrategyExplanation.strategy_id == strategy_id)
        return list(self.db.scalars(stmt.order_by(StrategyExplanation.id)).all())
