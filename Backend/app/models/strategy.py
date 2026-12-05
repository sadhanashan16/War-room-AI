"""Strategies, agent executions/messages, explanations, blueprints and steps."""
from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base, TimestampMixin


class AgentExecution(Base, TimestampMixin):
    """One full run of the LangGraph war-room workflow."""

    __tablename__ = "agent_executions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    enemy_base_id: Mapped[int | None] = mapped_column(ForeignKey("enemy_bases.id", ondelete="SET NULL"))
    analysis_id: Mapped[int | None] = mapped_column(ForeignKey("base_analyses.id", ondelete="SET NULL"))
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)  # pending|running|completed|failed
    current_agent: Mapped[str | None] = mapped_column(String(40))
    revision_count: Mapped[int] = mapped_column(Integer, default=0)
    llm_provider: Mapped[str] = mapped_column(String(40), default="mock")
    agent_statuses: Mapped[dict] = mapped_column(JSON, default=dict)
    final_state: Mapped[dict] = mapped_column(JSON, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    messages: Mapped[list["AgentMessage"]] = relationship(
        back_populates="execution", cascade="all, delete-orphan", order_by="AgentMessage.id"
    )


class AgentMessage(Base, TimestampMixin):
    __tablename__ = "agent_messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    execution_id: Mapped[int] = mapped_column(ForeignKey("agent_executions.id", ondelete="CASCADE"), index=True)
    agent_name: Mapped[str] = mapped_column(String(40), index=True)
    message_type: Mapped[str] = mapped_column(String(30))  # observation|proposal|critique|decision|error
    content: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    attempt: Mapped[int] = mapped_column(Integer, default=1)
    duration_ms: Mapped[float | None] = mapped_column(Float)

    execution: Mapped[AgentExecution] = relationship(back_populates="messages")


class AttackStrategy(Base, TimestampMixin):
    __tablename__ = "attack_strategies"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    enemy_base_id: Mapped[int | None] = mapped_column(ForeignKey("enemy_bases.id", ondelete="SET NULL"), index=True)
    execution_id: Mapped[int | None] = mapped_column(ForeignKey("agent_executions.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(120))
    attack_style: Mapped[str] = mapped_column(String(30))
    troop_composition: Mapped[dict] = mapped_column(JSON, default=dict)
    spells: Mapped[dict] = mapped_column(JSON, default=dict)
    heroes: Mapped[list] = mapped_column(JSON, default=list)
    entry_point: Mapped[dict] = mapped_column(JSON, default=dict)
    summary: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None] = mapped_column(Float)
    confidence_is_estimated: Mapped[bool] = mapped_column(Boolean, default=True)
    source: Mapped[str] = mapped_column(String(30), default="mock_llm")
    status: Mapped[str] = mapped_column(String(20), default="proposed")  # proposed|selected|archived
    is_final: Mapped[bool] = mapped_column(Boolean, default=False)

    alternatives: Mapped[list["StrategyAlternative"]] = relationship(
        back_populates="strategy", cascade="all, delete-orphan"
    )
    explanations: Mapped[list["StrategyExplanation"]] = relationship(
        back_populates="strategy", cascade="all, delete-orphan"
    )
    steps: Mapped[list["AttackStep"]] = relationship(
        back_populates="strategy", cascade="all, delete-orphan", order_by="AttackStep.step_number"
    )


class StrategyAlternative(Base, TimestampMixin):
    __tablename__ = "strategy_alternatives"
    id: Mapped[int] = mapped_column(primary_key=True)
    strategy_id: Mapped[int] = mapped_column(ForeignKey("attack_strategies.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    attack_style: Mapped[str] = mapped_column(String(30))
    troop_composition: Mapped[dict] = mapped_column(JSON, default=dict)
    spells: Mapped[dict] = mapped_column(JSON, default=dict)
    rationale: Mapped[str | None] = mapped_column(Text)
    score: Mapped[float | None] = mapped_column(Float)
    rejected_reason: Mapped[str | None] = mapped_column(Text)

    strategy: Mapped[AttackStrategy] = relationship(back_populates="alternatives")


class StrategyExplanation(Base, TimestampMixin):
    __tablename__ = "strategy_explanations"
    id: Mapped[int] = mapped_column(primary_key=True)
    strategy_id: Mapped[int] = mapped_column(ForeignKey("attack_strategies.id", ondelete="CASCADE"), index=True)
    execution_id: Mapped[int | None] = mapped_column(ForeignKey("agent_executions.id", ondelete="SET NULL"))
    scope: Mapped[str] = mapped_column(String(20), default="decision")  # decision|final|step
    agent_name: Mapped[str] = mapped_column(String(40))
    recommended_action: Mapped[str] = mapped_column(Text)
    reason: Mapped[str] = mapped_column(Text)
    supporting_observations: Mapped[list] = mapped_column(JSON, default=list)
    strategic_objective: Mapped[str | None] = mapped_column(Text)
    expected_benefit: Mapped[str | None] = mapped_column(Text)
    potential_risks: Mapped[list] = mapped_column(JSON, default=list)
    confidence: Mapped[float | None] = mapped_column(Float)
    confidence_is_estimated: Mapped[bool] = mapped_column(Boolean, default=True)
    confidence_method: Mapped[str | None] = mapped_column(String(120))
    related_step_number: Mapped[int | None] = mapped_column(Integer)
    source: Mapped[str] = mapped_column(String(30), default="mock_llm")

    strategy: Mapped[AttackStrategy] = relationship(back_populates="explanations")


class AttackBlueprint(Base, TimestampMixin):
    __tablename__ = "attack_blueprints"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    strategy_id: Mapped[int] = mapped_column(ForeignKey("attack_strategies.id", ondelete="CASCADE"), index=True)
    enemy_base_id: Mapped[int | None] = mapped_column(ForeignKey("enemy_bases.id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(String(120))
    base_image_path: Mapped[str | None] = mapped_column(String(500))
    version: Mapped[int] = mapped_column(Integer, default=1)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)

    annotations: Mapped[list["BlueprintAnnotation"]] = relationship(
        back_populates="blueprint", cascade="all, delete-orphan", order_by="BlueprintAnnotation.id"
    )


class BlueprintAnnotation(Base, TimestampMixin):
    __tablename__ = "blueprint_annotations"
    id: Mapped[int] = mapped_column(primary_key=True)
    blueprint_id: Mapped[int] = mapped_column(ForeignKey("attack_blueprints.id", ondelete="CASCADE"), index=True)
    # entry_point|attack_direction|deployment_zone|threat_zone|important_structure|troop_marker|spell_marker|step_number|label
    annotation_type: Mapped[str] = mapped_column(String(30), index=True)
    label: Mapped[str | None] = mapped_column(String(200))
    explanation: Mapped[str | None] = mapped_column(Text)
    # Normalized coordinates: points [{x,y}], optional radius (normalized)
    points: Mapped[list] = mapped_column(JSON, default=list)
    radius: Mapped[float | None] = mapped_column(Float)
    step_number: Mapped[int | None] = mapped_column(Integer)
    style: Mapped[dict] = mapped_column(JSON, default=dict)

    blueprint: Mapped[AttackBlueprint] = relationship(back_populates="annotations")


class AttackStep(Base, TimestampMixin):
    __tablename__ = "attack_steps"
    id: Mapped[int] = mapped_column(primary_key=True)
    strategy_id: Mapped[int] = mapped_column(ForeignKey("attack_strategies.id", ondelete="CASCADE"), index=True)
    step_number: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(Text)
    unit_type: Mapped[str | None] = mapped_column(String(10))  # troop|spell|hero|siege
    unit_name: Mapped[str | None] = mapped_column(String(60))
    quantity: Mapped[int | None] = mapped_column(Integer)
    deploy_x: Mapped[float | None] = mapped_column(Float)
    deploy_y: Mapped[float | None] = mapped_column(Float)
    purpose: Mapped[str | None] = mapped_column(Text)
    explanation: Mapped[str | None] = mapped_column(Text)
    expected_result: Mapped[str | None] = mapped_column(Text)
    risk_level: Mapped[str] = mapped_column(String(10), default="medium")
    timing_hint: Mapped[str | None] = mapped_column(String(120))

    strategy: Mapped[AttackStrategy] = relationship(back_populates="steps")
