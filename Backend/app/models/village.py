"""Village progression, upgrades and scheduling."""
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base, TimestampMixin


class VillageProfile(Base, TimestampMixin):
    __tablename__ = "village_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    town_hall_level: Mapped[int] = mapped_column(Integer, default=1)
    builders_total: Mapped[int] = mapped_column(Integer, default=2)
    builders_available: Mapped[int] = mapped_column(Integer, default=2)
    gold: Mapped[int] = mapped_column(Integer, default=0)
    elixir: Mapped[int] = mapped_column(Integer, default=0)
    dark_elixir: Mapped[int] = mapped_column(Integer, default=0)
    gems: Mapped[int] = mapped_column(Integer, default=0)
    goals: Mapped[list] = mapped_column(JSON, default=list)  # ["war","farming","trophy","max_th"]
    data_source: Mapped[str] = mapped_column(String(30), default="manual")
    history: Mapped[list] = mapped_column(JSON, default=list)  # progression snapshots

    buildings: Mapped[list["Building"]] = relationship(back_populates="village", cascade="all, delete-orphan")
    troops: Mapped[list["Troop"]] = relationship(back_populates="village", cascade="all, delete-orphan")
    heroes: Mapped[list["Hero"]] = relationship(back_populates="village", cascade="all, delete-orphan")
    spells: Mapped[list["Spell"]] = relationship(back_populates="village", cascade="all, delete-orphan")


class _UpgradeableMixin:
    name: Mapped[str] = mapped_column(String(60), index=True)
    level: Mapped[int] = mapped_column(Integer, default=1)
    max_level: Mapped[int | None] = mapped_column(Integer)
    is_upgrading: Mapped[bool] = mapped_column(default=False)
    upgrade_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    upgrade_completes_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    data_source: Mapped[str] = mapped_column(String(30), default="manual")


class Building(Base, TimestampMixin, _UpgradeableMixin):
    __tablename__ = "buildings"
    id: Mapped[int] = mapped_column(primary_key=True)
    village_id: Mapped[int] = mapped_column(ForeignKey("village_profiles.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(20), default="defense")  # defense|resource|army|trap|other
    count: Mapped[int] = mapped_column(Integer, default=1)
    village: Mapped[VillageProfile] = relationship(back_populates="buildings")


class Troop(Base, TimestampMixin, _UpgradeableMixin):
    __tablename__ = "troops"
    id: Mapped[int] = mapped_column(primary_key=True)
    village_id: Mapped[int] = mapped_column(ForeignKey("village_profiles.id", ondelete="CASCADE"), index=True)
    village: Mapped[VillageProfile] = relationship(back_populates="troops")


class Hero(Base, TimestampMixin, _UpgradeableMixin):
    __tablename__ = "heroes"
    id: Mapped[int] = mapped_column(primary_key=True)
    village_id: Mapped[int] = mapped_column(ForeignKey("village_profiles.id", ondelete="CASCADE"), index=True)
    village: Mapped[VillageProfile] = relationship(back_populates="heroes")


class Spell(Base, TimestampMixin, _UpgradeableMixin):
    __tablename__ = "spells"
    id: Mapped[int] = mapped_column(primary_key=True)
    village_id: Mapped[int] = mapped_column(ForeignKey("village_profiles.id", ondelete="CASCADE"), index=True)
    village: Mapped[VillageProfile] = relationship(back_populates="spells")


class UpgradeRecommendation(Base, TimestampMixin):
    __tablename__ = "upgrade_recommendations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    target_type: Mapped[str] = mapped_column(String(20))  # building|troop|hero|spell
    target_name: Mapped[str] = mapped_column(String(60))
    current_level: Mapped[int] = mapped_column(Integer)
    target_level: Mapped[int] = mapped_column(Integer)
    priority: Mapped[int] = mapped_column(Integer, index=True)  # 1 = highest
    priority_score: Mapped[float] = mapped_column(Float)
    reason: Mapped[str] = mapped_column(Text)
    resource_type: Mapped[str] = mapped_column(String(15))
    resource_cost: Mapped[int] = mapped_column(Integer)
    duration_hours: Mapped[float] = mapped_column(Float)
    estimate_note: Mapped[str | None] = mapped_column(String(200))
    expected_benefit: Mapped[str] = mapped_column(Text)
    dependencies: Mapped[list] = mapped_column(JSON, default=list)
    data_source: Mapped[str] = mapped_column(String(40), default="rule_based_estimates")
    status: Mapped[str] = mapped_column(String(15), default="pending", index=True)  # pending|scheduled|done|dismissed


class UpgradeSchedule(Base, TimestampMixin):
    __tablename__ = "upgrade_schedules"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recommendation_id: Mapped[int | None] = mapped_column(
        ForeignKey("upgrade_recommendations.id", ondelete="SET NULL")
    )
    target_type: Mapped[str] = mapped_column(String(20))
    target_name: Mapped[str] = mapped_column(String(60))
    builder_slot: Mapped[int] = mapped_column(Integer)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    resource_type: Mapped[str] = mapped_column(String(15))
    resource_cost: Mapped[int] = mapped_column(Integer)
    resources_sufficient: Mapped[bool] = mapped_column(default=True)
    status: Mapped[str] = mapped_column(String(15), default="planned")
    conflicts: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str | None] = mapped_column(Text)
