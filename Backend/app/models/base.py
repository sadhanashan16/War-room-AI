"""Enemy bases, analyses and identified structures."""
from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base, TimestampMixin


class EnemyBase(Base, TimestampMixin):
    __tablename__ = "enemy_bases"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str | None] = mapped_column(String(120))
    town_hall_level: Mapped[int] = mapped_column(Integer)
    image_path: Mapped[str | None] = mapped_column(String(500))  # storage reference, not binary
    image_width: Mapped[int | None] = mapped_column(Integer)
    image_height: Mapped[int | None] = mapped_column(Integer)
    known_defenses: Mapped[list] = mapped_column(JSON, default=list)  # [{"type":"Inferno Tower","level":7,"x":..}]
    additional_info: Mapped[dict] = mapped_column(JSON, default=dict)
    notes: Mapped[str | None] = mapped_column(Text)
    data_source: Mapped[str] = mapped_column(String(30), default="manual")

    analyses: Mapped[list["BaseAnalysis"]] = relationship(back_populates="enemy_base", cascade="all, delete-orphan")


class BaseAnalysis(Base, TimestampMixin):
    __tablename__ = "base_analyses"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    enemy_base_id: Mapped[int] = mapped_column(ForeignKey("enemy_bases.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|completed|failed
    analyzer: Mapped[str] = mapped_column(String(50))  # e.g. "mock_vision", "yolo_v8", "manual"
    is_mock: Mapped[bool] = mapped_column(default=True)
    image_metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    entry_points: Mapped[list] = mapped_column(JSON, default=list)
    threat_zones: Mapped[list] = mapped_column(JSON, default=list)
    weaknesses: Mapped[list] = mapped_column(JSON, default=list)
    attack_routes: Mapped[list] = mapped_column(JSON, default=list)
    summary: Mapped[str | None] = mapped_column(Text)
    overall_confidence: Mapped[float | None] = mapped_column(Float)
    error_message: Mapped[str | None] = mapped_column(Text)

    enemy_base: Mapped[EnemyBase] = relationship(back_populates="analyses")
    structures: Mapped[list["IdentifiedStructure"]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan"
    )


class IdentifiedStructure(Base, TimestampMixin):
    __tablename__ = "identified_structures"
    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("base_analyses.id", ondelete="CASCADE"), index=True)
    structure_type: Mapped[str] = mapped_column(String(60), index=True)
    category: Mapped[str] = mapped_column(String(30), default="defense")  # defense|resource|trap|core|other
    level: Mapped[int | None] = mapped_column(Integer)
    x: Mapped[float] = mapped_column(Float)  # normalized 0..1
    y: Mapped[float] = mapped_column(Float)
    width: Mapped[float | None] = mapped_column(Float)
    height: Mapped[float | None] = mapped_column(Float)
    confidence: Mapped[float | None] = mapped_column(Float)
    threat_level: Mapped[str | None] = mapped_column(String(10))
    source: Mapped[str] = mapped_column(String(30))  # mock|manual|model

    analysis: Mapped[BaseAnalysis] = relationship(back_populates="structures")
