"""Users, player profiles and preferences."""
from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str | None] = mapped_column(String(120))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    player_profile: Mapped["PlayerProfile | None"] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )


class PlayerProfile(Base, TimestampMixin):
    __tablename__ = "player_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    player_tag: Mapped[str | None] = mapped_column(String(20), index=True)
    player_name: Mapped[str | None] = mapped_column(String(80))
    town_hall_level: Mapped[int] = mapped_column(Integer, default=1)
    experience_level: Mapped[int | None] = mapped_column(Integer)
    trophies: Mapped[int | None] = mapped_column(Integer)
    war_stars: Mapped[int | None] = mapped_column(Integer)
    clan_tag: Mapped[str | None] = mapped_column(String(20))
    # {"troops": {"Hog Rider": 10}, "spells": {...}, "heroes": {...}}
    army_levels: Mapped[dict] = mapped_column(JSON, default=dict)
    goals: Mapped[list] = mapped_column(JSON, default=list)
    data_source: Mapped[str] = mapped_column(String(30), default="manual")

    user: Mapped[User] = relationship(back_populates="player_profile")
    preferences: Mapped["PlayerPreference | None"] = relationship(
        back_populates="player", cascade="all, delete-orphan", uselist=False
    )


class PlayerPreference(Base, TimestampMixin):
    __tablename__ = "player_preferences"
    id: Mapped[int] = mapped_column(primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("player_profiles.id", ondelete="CASCADE"), unique=True)
    preferred_attack_styles: Mapped[list] = mapped_column(JSON, default=list)  # e.g. ["ground","hybrid"]
    preferred_troops: Mapped[list] = mapped_column(JSON, default=list)
    preferred_spells: Mapped[list] = mapped_column(JSON, default=list)
    risk_tolerance: Mapped[str] = mapped_column(String(10), default="medium")
    notification_settings: Mapped[dict] = mapped_column(JSON, default=dict)
    notes: Mapped[str | None] = mapped_column(Text)
    # Adaptive weights updated by the adaptation engine: {"strategy_name": weight}
    learned_weights: Mapped[dict] = mapped_column(JSON, default=dict)

    player: Mapped[PlayerProfile] = relationship(back_populates="preferences")
