"""Shared schema primitives: response envelope, pagination, normalized coordinates."""
from datetime import datetime
from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")

# Provenance labels used throughout the system so mock/rule/statistical output is never
# confused with real model predictions or verified game data.
DataSource = Literal[
    "official_api", "coc_py", "manual", "json_import", "screenshot",
    "mock", "mock_vision", "mock_llm", "rule_based", "statistical", "hybrid",
    "model", "llm", "rl_policy", "player_reported", "system",
]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampedOut(ORMModel):
    id: int
    created_at: datetime
    updated_at: datetime


class PageMeta(BaseModel):
    page: int
    page_size: int
    total: int
    pages: int


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T
    meta: dict[str, Any] | None = None


class Paginated(BaseModel, Generic[T]):
    items: list[T]
    pagination: PageMeta


class Point(BaseModel):
    """Normalized image coordinate in [0, 1]."""

    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)


class MessageOut(BaseModel):
    message: str


def ok(data: Any, meta: dict | None = None) -> dict:
    return {"success": True, "data": data, "meta": meta}
