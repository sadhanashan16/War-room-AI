"""Player intelligence: performance, behaviour, recommendations, RL experiences, memories."""
from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base, TimestampMixin


class PlayerPerformance(Base, TimestampMixin):
    """Periodic computed performance snapshot (derived from attack_history)."""

    __tablename__ = "player_performance"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    period: Mapped[str] = mapped_column(String(20), default="all_time")
    total_attacks: Mapped[int] = mapped_column(Integer, default=0)
    successful_attacks: Mapped[int] = mapped_column(Integer, default=0)
    failed_attacks: Mapped[int] = mapped_column(Integer, default=0)
    success_rate: Mapped[float | None] = mapped_column(Float)
    avg_destruction: Mapped[float | None] = mapped_column(Float)
    avg_stars: Mapped[float | None] = mapped_column(Float)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)


class PlayerBehaviorProfile(Base, TimestampMixin):
    """Behaviour analysis snapshot; multiple rows = history of snapshots."""

    __tablename__ = "player_behavior_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    attacks_analyzed: Mapped[int] = mapped_column(Integer, default=0)
    frequent_strategies: Mapped[list] = mapped_column(JSON, default=list)
    preferred_troop_combinations: Mapped[list] = mapped_column(JSON, default=list)
    repeated_mistakes: Mapped[list] = mapped_column(JSON, default=list)
    common_patterns: Mapped[list] = mapped_column(JSON, default=list)
    successful_strategies: Mapped[list] = mapped_column(JSON, default=list)
    weak_areas: Mapped[list] = mapped_column(JSON, default=list)
    behavior_changes: Mapped[list] = mapped_column(JSON, default=list)
    method: Mapped[str] = mapped_column(String(30), default="statistical")


class RecommendationHistory(Base, TimestampMixin):
    __tablename__ = "recommendation_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    strategy_id: Mapped[int | None] = mapped_column(ForeignKey("attack_strategies.id", ondelete="SET NULL"))
    battle_id: Mapped[int | None] = mapped_column(ForeignKey("battles.id", ondelete="SET NULL"))
    recommendation_type: Mapped[str] = mapped_column(String(30), index=True)  # attack_style|army|tactic|upgrade
    title: Mapped[str] = mapped_column(String(200))
    recommendation: Mapped[dict] = mapped_column(JSON, default=dict)
    source: Mapped[str] = mapped_column(String(30))  # rule_based|statistical|rl_policy|hybrid
    reason: Mapped[str] = mapped_column(Text)
    player_context: Mapped[dict] = mapped_column(JSON, default=dict)
    supporting_history: Mapped[dict] = mapped_column(JSON, default=dict)
    expected_benefit: Mapped[str | None] = mapped_column(Text)
    risks: Mapped[list] = mapped_column(JSON, default=list)
    confidence: Mapped[float | None] = mapped_column(Float)
    confidence_is_estimated: Mapped[bool] = mapped_column(Boolean, default=True)
    status: Mapped[str] = mapped_column(String(15), default="pending", index=True)  # pending|accepted|rejected
    outcome: Mapped[str | None] = mapped_column(String(15))  # success|failure


class RecommendationFeedback(Base, TimestampMixin):
    __tablename__ = "recommendation_feedback"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recommendation_id: Mapped[int] = mapped_column(
        ForeignKey("recommendation_history.id", ondelete="CASCADE"), index=True
    )
    accepted: Mapped[bool] = mapped_column(Boolean)
    outcome: Mapped[str | None] = mapped_column(String(15))
    rating: Mapped[int | None] = mapped_column(Integer)
    comment: Mapped[str | None] = mapped_column(Text)
    battle_id: Mapped[int | None] = mapped_column(ForeignKey("battles.id", ondelete="SET NULL"))


class RLExperience(Base, TimestampMixin):
    """(state, action, reward, next_state) tuples for future RL training. No policy is trained here."""

    __tablename__ = "rl_experiences"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recommendation_id: Mapped[int | None] = mapped_column(ForeignKey("recommendation_history.id", ondelete="SET NULL"))
    battle_id: Mapped[int | None] = mapped_column(ForeignKey("battles.id", ondelete="SET NULL"))
    state: Mapped[dict] = mapped_column(JSON, default=dict)
    action: Mapped[dict] = mapped_column(JSON, default=dict)
    reward: Mapped[float] = mapped_column(Float, default=0.0)
    next_state: Mapped[dict | None] = mapped_column(JSON)
    reward_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    policy_name: Mapped[str] = mapped_column(String(40), default="rule_based_fallback")


class PlayerMemory(Base, TimestampMixin):
    __tablename__ = "player_memories"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    memory_type: Mapped[str] = mapped_column(String(30), index=True)  # battle|strategy|preference|base_insight|note
    content: Mapped[str] = mapped_column(Text)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    battle_id: Mapped[int | None] = mapped_column(ForeignKey("battles.id", ondelete="SET NULL"), index=True)
    strategy_id: Mapped[int | None] = mapped_column(ForeignKey("attack_strategies.id", ondelete="SET NULL"), index=True)
    source: Mapped[str] = mapped_column(String(30), default="system")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    importance: Mapped[float] = mapped_column(Float, default=0.5)
    vector_id: Mapped[str | None] = mapped_column(String(64))
