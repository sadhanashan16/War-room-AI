"""Vision integration contracts (input/output schemas + analyzer interface)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Literal

from pydantic import BaseModel, Field


class KnownDefense(BaseModel):
    type: str
    level: int | None = None
    x: float | None = Field(default=None, ge=0, le=1)
    y: float | None = Field(default=None, ge=0, le=1)


class VisionInput(BaseModel):
    image_path: str | None = None  # absolute local path (or None for manual-only analysis)
    image_width: int | None = None
    image_height: int | None = None
    town_hall_level: int
    known_defenses: list[KnownDefense] = Field(default_factory=list)


class DetectedStructure(BaseModel):
    structure_type: str
    category: Literal["defense", "resource", "trap", "core", "other"] = "defense"
    level: int | None = None
    x: float = Field(ge=0, le=1)  # normalized center
    y: float = Field(ge=0, le=1)
    width: float | None = Field(default=None, ge=0, le=1)
    height: float | None = Field(default=None, ge=0, le=1)
    confidence: float | None = Field(default=None, ge=0, le=1)
    source: Literal["mock", "manual", "model"]


class VisionOutput(BaseModel):
    analyzer: str
    is_mock: bool
    structures: list[DetectedStructure]
    image_metadata: dict = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)


class VisionNotConfigured(RuntimeError):
    pass


class VisionAnalyzer(ABC):
    """Replace with a real implementation (YOLO / Vision-LLM) without touching services."""

    name: str = "abstract"
    is_mock: bool = False

    @abstractmethod
    def analyze(self, data: VisionInput) -> VisionOutput: ...
