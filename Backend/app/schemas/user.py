from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.common import ORMModel, TimestampedOut


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=120)

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if not any(c.isdigit() for c in v) or not any(c.isalpha() for c in v):
            raise ValueError("Password must contain letters and digits")
        return v


class UserLogin(BaseModel):
    username: str  # username or email
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=120)
    email: EmailStr | None = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class UserOut(TimestampedOut):
    email: str
    username: str
    full_name: str | None
    is_active: bool


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105
    expires_in: int
    user: UserOut


AttackStyle = Literal["ground", "air", "hybrid", "spam", "siege", "queen_charge", "lavaloon", "unknown"]


class ArmyLevels(BaseModel):
    troops: dict[str, int] = Field(default_factory=dict)
    spells: dict[str, int] = Field(default_factory=dict)
    heroes: dict[str, int] = Field(default_factory=dict)
    siege_machines: dict[str, int] = Field(default_factory=dict)


class PlayerProfileBase(BaseModel):
    player_tag: str | None = Field(default=None, max_length=20)
    player_name: str | None = Field(default=None, max_length=80)
    town_hall_level: int = Field(default=1, ge=1, le=17)
    experience_level: int | None = Field(default=None, ge=1)
    trophies: int | None = Field(default=None, ge=0)
    war_stars: int | None = Field(default=None, ge=0)
    clan_tag: str | None = None
    army_levels: ArmyLevels = Field(default_factory=ArmyLevels)
    goals: list[str] = Field(default_factory=list)


class PlayerProfileCreate(PlayerProfileBase):
    pass


class PlayerProfileUpdate(BaseModel):
    player_tag: str | None = None
    player_name: str | None = None
    town_hall_level: int | None = Field(default=None, ge=1, le=17)
    experience_level: int | None = None
    trophies: int | None = None
    war_stars: int | None = None
    clan_tag: str | None = None
    army_levels: ArmyLevels | None = None
    goals: list[str] | None = None


class PlayerPreferenceIn(BaseModel):
    preferred_attack_styles: list[AttackStyle] = Field(default_factory=list)
    preferred_troops: list[str] = Field(default_factory=list)
    preferred_spells: list[str] = Field(default_factory=list)
    risk_tolerance: Literal["low", "medium", "high"] = "medium"
    notification_settings: dict = Field(default_factory=dict)
    notes: str | None = None


class PlayerPreferenceOut(ORMModel):
    preferred_attack_styles: list[str]
    preferred_troops: list[str]
    preferred_spells: list[str]
    risk_tolerance: str
    notification_settings: dict
    notes: str | None
    learned_weights: dict
    updated_at: datetime


class PlayerProfileOut(TimestampedOut):
    user_id: int
    player_tag: str | None
    player_name: str | None
    town_hall_level: int
    experience_level: int | None
    trophies: int | None
    war_stars: int | None
    clan_tag: str | None
    army_levels: dict
    goals: list
    data_source: str
    preferences: PlayerPreferenceOut | None = None
