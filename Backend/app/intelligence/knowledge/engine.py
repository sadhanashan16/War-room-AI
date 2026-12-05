"""Engine D: Structured Game Knowledge Engine with explicit provenance & reliability."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

from app.utils.game_knowledge import (
    ARCHETYPES,
    CORE_STRUCTURES,
    DEFENSES,
    MAX_LEVEL_BY_TH_HINT,
    OFFENSE_PRIORITY,
    UPGRADE_BASE,
)

ReliabilityStatus = Literal["verified", "community_sourced", "approximate_estimate", "user_supplied"]

KNOWLEDGE_VERSION = "1.1.0-warroom"
LAST_VERIFIED_DATE = "2026-12-01"


@dataclass(frozen=True)
class KnowledgeMetadata:
    source: str
    data_version: str
    last_verified_date: str
    reliability_status: ReliabilityStatus
    provenance: str


TROOP_SPECS: dict[str, dict[str, Any]] = {
    "Hog Rider": {"housing": 5, "min_th": 7, "type": "ground"},
    "Miner": {"housing": 6, "min_th": 10, "type": "ground"},
    "Balloon": {"housing": 5, "min_th": 4, "type": "air"},
    "Lava Hound": {"housing": 30, "min_th": 9, "type": "air"},
    "Dragon": {"housing": 20, "min_th": 7, "type": "air"},
    "Electro Dragon": {"housing": 30, "min_th": 11, "type": "air"},
    "Pekka": {"housing": 25, "min_th": 8, "type": "ground"},
    "Wizard": {"housing": 4, "min_th": 5, "type": "ground"},
    "Golem": {"housing": 30, "min_th": 8, "type": "ground"},
    "Healer": {"housing": 14, "min_th": 6, "type": "air"},
    "Baby Dragon": {"housing": 10, "min_th": 9, "type": "air"},
    "Wall Breaker": {"housing": 2, "min_th": 3, "type": "ground"},
    "Minion": {"housing": 2, "min_th": 7, "type": "air"},
    "Bowler": {"housing": 6, "min_th": 10, "type": "ground"},
    "Barbarian": {"housing": 1, "min_th": 1, "type": "ground"},
    "Archer": {"housing": 1, "min_th": 1, "type": "ground"},
}

SPELL_SPECS: dict[str, dict[str, Any]] = {
    "Rage": {"housing": 2, "min_th": 7},
    "Heal": {"housing": 2, "min_th": 6},
    "Freeze": {"housing": 1, "min_th": 9},
    "Haste": {"housing": 1, "min_th": 9},
    "Lightning": {"housing": 1, "min_th": 5},
    "Jump": {"housing": 2, "min_th": 9},
    "Poison": {"housing": 1, "min_th": 8},
}

HERO_SPECS: dict[str, dict[str, Any]] = {
    "Barbarian King": {"min_th": 7},
    "Archer Queen": {"min_th": 9},
    "Grand Warden": {"min_th": 11},
    "Royal Champion": {"min_th": 13},
}

SIEGE_SPECS: dict[str, dict[str, Any]] = {
    "Wall Wrecker": {"min_th": 12},
    "Battle Blimp": {"min_th": 12},
    "Stone Slammer": {"min_th": 12},
    "Log Launcher": {"min_th": 13},
    "Flame Flinger": {"min_th": 14},
    "Battle Drill": {"min_th": 15},
}

ARMY_CAPACITY_BY_TH: dict[int, int] = {
    1: 20, 2: 30, 3: 70, 4: 80, 5: 135, 6: 150, 7: 200, 8: 200, 9: 220,
    10: 240, 11: 260, 12: 280, 13: 300, 14: 300, 15: 320, 16: 320, 17: 320,
}

SPELL_CAPACITY_BY_TH: dict[int, int] = {
    1: 0, 2: 0, 3: 0, 4: 0, 5: 2, 6: 4, 7: 6, 8: 7, 9: 9,
    10: 11, 11: 11, 12: 11, 13: 11, 14: 11, 15: 11, 16: 11, 17: 11,
}

UPGRADE_PREREQUISITES: dict[str, list[str]] = {
    "Hog Rider": ["Laboratory"],
    "Miner": ["Laboratory"],
    "Balloon": ["Laboratory"],
    "Lava Hound": ["Laboratory"],
    "Dragon": ["Laboratory"],
    "Pekka": ["Laboratory"],
    "Wizard": ["Laboratory"],
    "Rage": ["Laboratory", "Spell Factory"],
    "Heal": ["Laboratory", "Spell Factory"],
    "Freeze": ["Laboratory", "Spell Factory"],
    "Haste": ["Laboratory", "Spell Factory"],
    "Jump": ["Laboratory", "Spell Factory"],
}


class GameKnowledgeEngine:
    """Central structured game knowledge layer separating verified, community, and approximate data."""

    version = KNOWLEDGE_VERSION
    last_verified_date = LAST_VERIFIED_DATE

    def metadata(self, reliability: ReliabilityStatus, source: str) -> dict[str, Any]:
        return asdict(KnowledgeMetadata(
            source=source,
            data_version=self.version,
            last_verified_date=self.last_verified_date,
            reliability_status=reliability,
            provenance=f"{reliability}:{source}",
        ))

    def get_defense(self, name: str) -> dict[str, Any] | None:
        d = DEFENSES.get(name)
        if not d:
            return None
        return {**d, "name": name, "is_core": name in CORE_STRUCTURES,
                **self.metadata("approximate_estimate", "warroom_static_defenses")}

    def get_troop(self, name: str) -> dict[str, Any] | None:
        t = TROOP_SPECS.get(name)
        return {**t, "name": name, **self.metadata("community_sourced", "coc_troop_housing")} if t else None

    def get_spell(self, name: str) -> dict[str, Any] | None:
        s = SPELL_SPECS.get(name)
        return {**s, "name": name, **self.metadata("community_sourced", "coc_spell_housing")} if s else None

    def get_hero(self, name: str) -> dict[str, Any] | None:
        h = HERO_SPECS.get(name)
        return {**h, "name": name, **self.metadata("community_sourced", "coc_hero_unlocks")} if h else None

    def get_siege(self, name: str) -> dict[str, Any] | None:
        s = SIEGE_SPECS.get(name)
        return {**s, "name": name, **self.metadata("community_sourced", "coc_siege_unlocks")} if s else None

    def army_capacity(self, th: int) -> int:
        return ARMY_CAPACITY_BY_TH.get(th, 200)

    def spell_capacity(self, th: int) -> int:
        return SPELL_CAPACITY_BY_TH.get(th, 6)

    def archetypes(self) -> dict[str, dict[str, Any]]:
        return ARCHETYPES

    def upgrade_estimate(self, kind: str, name: str, th: int, current_level: int) -> dict[str, Any]:
        base = UPGRADE_BASE.get(kind, UPGRADE_BASE["building"])
        mult = max(0.2, 0.25 + 0.075 * th) * (0.7 + 0.05 * max(current_level, 1))
        return {
            "resource_type": base["resource"],
            "resource_cost": int(base["cost"] * mult),
            "duration_hours": round(base["hours"] * mult, 1),
            "dependencies": UPGRADE_PREREQUISITES.get(name, []),
            "offense_weight": OFFENSE_PRIORITY.get(name, 0.55 if kind in ("troop", "spell", "hero") else 0.35),
            "defense_weight": DEFENSES.get(name, {}).get("threat", 0.3),
            "max_level_hint": MAX_LEVEL_BY_TH_HINT.get(th, 50) if kind == "hero" else th + 2,
            **self.metadata("approximate_estimate", "warroom_upgrade_heuristics"),
        }
