"""Battles, progress, events, notifications and attack history."""
from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base, TimestampMixin


class Battle(Base, TimestampMixin):
    __tablename__ = "battles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    player_id: Mapped[int | None] = mapped_column(ForeignKey("player_profiles.id", ondelete="SET NULL"), index=True)
    strategy_id: Mapped[int | None] = mapped_column(ForeignKey("attack_strategies.id", ondelete="SET NULL"), index=True)
    enemy_base_id: Mapped[int | None] = mapped_column(ForeignKey("enemy_bases.id", ondelete="SET NULL"))
    battle_type: Mapped[str] = mapped_column(String(20), default="war")  # war|multiplayer|friendly|cwl|legend
    status: Mapped[str] = mapped_column(String(20), default="planned", index=True)  # planned|in_progress|completed|abandoned
    current_step: Mapped[int] = mapped_column(Integer, default=1)
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Outcome (player-reported; no private telemetry assumed)
    result: Mapped[str | None] = mapped_column(String(10), index=True)  # win|loss|draw
    stars: Mapped[int | None] = mapped_column(Integer)
    destruction_percentage: Mapped[float | None] = mapped_column(Float)
    player_feedback: Mapped[str | None] = mapped_column(Text)
    feedback_rating: Mapped[int | None] = mapped_column(Integer)  # 1..5
    mistakes: Mapped[list] = mapped_column(JSON, default=list)
    outcome_source: Mapped[str] = mapped_column(String(30), default="player_reported")

    progress: Mapped[list["BattleProgress"]] = relationship(back_populates="battle", cascade="all, delete-orphan")
    events: Mapped[list["BattleEvent"]] = relationship(
        back_populates="battle", cascade="all, delete-orphan", order_by="BattleEvent.id"
    )


class BattleProgress(Base, TimestampMixin):
    """Per-step completion status for a battle."""

    __tablename__ = "battle_progress"
    __table_args__ = (UniqueConstraint("battle_id", "step_number", name="uq_battle_step"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    battle_id: Mapped[int] = mapped_column(ForeignKey("battles.id", ondelete="CASCADE"), index=True)
    attack_step_id: Mapped[int | None] = mapped_column(ForeignKey("attack_steps.id", ondelete="SET NULL"))
    step_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(15), default="pending")  # pending|in_progress|completed|skipped
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)

    battle: Mapped[Battle] = relationship(back_populates="progress")


class BattleEvent(Base, TimestampMixin):
    __tablename__ = "battle_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    battle_id: Mapped[int] = mapped_column(ForeignKey("battles.id", ondelete="CASCADE"), index=True)
    event_type: Mapped[str] = mapped_column(String(40))  # step_completed|unexpected_event|status_change|...
    description: Mapped[str | None] = mapped_column(Text)
    step_number: Mapped[int | None] = mapped_column(Integer)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    reported_by: Mapped[str] = mapped_column(String(20), default="player")

    battle: Mapped[Battle] = relationship(back_populates="events")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    battle_id: Mapped[int | None] = mapped_column(ForeignKey("battles.id", ondelete="CASCADE"), index=True)
    strategy_id: Mapped[int | None] = mapped_column(ForeignKey("attack_strategies.id", ondelete="SET NULL"))
    # recommended_action|next_step|warning|reminder|recommendation_change|explanation|system
    category: Mapped[str] = mapped_column(String(30), index=True)
    priority: Mapped[str] = mapped_column(String(10), default="medium")  # low|medium|high|critical
    title: Mapped[str] = mapped_column(String(200))
    message: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str | None] = mapped_column(Text)
    step_number: Mapped[int | None] = mapped_column(Integer)
    annotation_ids: Mapped[list] = mapped_column(JSON, default=list)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    source: Mapped[str] = mapped_column(String(30), default="rule_based")


class AttackHistory(Base, TimestampMixin):
    """Denormalized snapshot of a completed battle for fast history queries."""

    __tablename__ = "attack_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    battle_id: Mapped[int] = mapped_column(ForeignKey("battles.id", ondelete="CASCADE"), unique=True)
    strategy_id: Mapped[int | None] = mapped_column(ForeignKey("attack_strategies.id", ondelete="SET NULL"), index=True)
    enemy_base_id: Mapped[int | None] = mapped_column(ForeignKey("enemy_bases.id", ondelete="SET NULL"))
    strategy_name: Mapped[str | None] = mapped_column(String(120), index=True)
    attack_style: Mapped[str | None] = mapped_column(String(30), index=True)
    enemy_town_hall: Mapped[int | None] = mapped_column(Integer)
    player_town_hall: Mapped[int | None] = mapped_column(Integer)
    troop_composition: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[str | None] = mapped_column(String(10), index=True)
    stars: Mapped[int | None] = mapped_column(Integer)
    destruction_percentage: Mapped[float | None] = mapped_column(Float)
    agent_summary: Mapped[dict] = mapped_column(JSON, default=dict)
    explanation_summary: Mapped[str | None] = mapped_column(Text)
    player_feedback: Mapped[str | None] = mapped_column(Text)
    steps_completed: Mapped[int] = mapped_column(Integer, default=0)
    steps_total: Mapped[int] = mapped_column(Integer, default=0)
    mistakes: Mapped[list] = mapped_column(JSON, default=list)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    battle_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
