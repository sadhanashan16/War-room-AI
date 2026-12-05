"""Static, approximate Clash of Clans domain knowledge used by rule-based engines.

IMPORTANT: Values here are simplified approximations for rule-based reasoning (threat weights,
rough upgrade costs/durations). They are NOT official game data and every consumer must label
outputs derived from them as estimates.
"""

# threat weight (0..1), targets: ground/air/both, splash: bool
DEFENSES: dict[str, dict] = {
    "Eagle Artillery": {"threat": 0.95, "targets": "both", "splash": True, "min_th": 11},
    "Scattershot": {"threat": 0.85, "targets": "both", "splash": True, "min_th": 13},
    "Inferno Tower": {"threat": 0.9, "targets": "both", "splash": False, "min_th": 10},
    "Monolith": {"threat": 0.85, "targets": "both", "splash": False, "min_th": 15},
    "X-Bow": {"threat": 0.75, "targets": "both", "splash": False, "min_th": 9},
    "Air Defense": {"threat": 0.8, "targets": "air", "splash": False, "min_th": 4},
    "Air Sweeper": {"threat": 0.45, "targets": "air", "splash": False, "min_th": 6},
    "Wizard Tower": {"threat": 0.6, "targets": "both", "splash": True, "min_th": 5},
    "Bomb Tower": {"threat": 0.55, "targets": "ground", "splash": True, "min_th": 8},
    "Mortar": {"threat": 0.4, "targets": "ground", "splash": True, "min_th": 3},
    "Archer Tower": {"threat": 0.4, "targets": "both", "splash": False, "min_th": 2},
    "Cannon": {"threat": 0.35, "targets": "ground", "splash": False, "min_th": 1},
    "Hidden Tesla": {"threat": 0.5, "targets": "both", "splash": False, "min_th": 7},
    "Clan Castle": {"threat": 0.7, "targets": "both", "splash": False, "min_th": 3},
    "Town Hall": {"threat": 0.6, "targets": "both", "splash": False, "min_th": 1},
    "Spell Tower": {"threat": 0.5, "targets": "both", "splash": False, "min_th": 15},
}

CORE_STRUCTURES = {"Town Hall", "Clan Castle", "Eagle Artillery", "Inferno Tower", "Scattershot", "Monolith"}

# Attack archetypes: style -> army template (troop: count), spells, counters/weak-against
ARCHETYPES: dict[str, dict] = {
    "Hybrid (Hog-Miner)": {
        "style": "hybrid", "min_th": 10,
        "troops": {"Hog Rider": 12, "Miner": 10, "Baby Dragon": 1, "Wizard": 4},
        "spells": {"Heal": 3, "Rage": 1, "Freeze": 1},
        "strong_vs": ["spread_defenses", "low_splash"], "weak_vs": ["Bomb Tower", "Scattershot"],
        "targets": "ground",
    },
    "Queen Charge Lalo": {
        "style": "air", "min_th": 10,
        "troops": {"Lava Hound": 2, "Balloon": 14, "Minion": 8, "Healer": 4},
        "spells": {"Rage": 2, "Haste": 2, "Freeze": 2},
        "strong_vs": ["ground_heavy", "weak_air_defense"], "weak_vs": ["Air Defense", "Air Sweeper", "Wizard Tower"],
        "targets": "air",
    },
    "Pekka Smash": {
        "style": "ground", "min_th": 9,
        "troops": {"Pekka": 4, "Wizard": 8, "Bowler": 4, "Wall Breaker": 6},
        "spells": {"Rage": 3, "Freeze": 2},
        "strong_vs": ["compact_core", "air_heavy"], "weak_vs": ["Inferno Tower", "Bomb Tower", "Hidden Tesla"],
        "targets": "ground",
    },
    "Mass Dragon": {
        "style": "air", "min_th": 7,
        "troops": {"Dragon": 10, "Balloon": 4},
        "spells": {"Rage": 3, "Lightning": 2},
        "strong_vs": ["weak_air_defense"], "weak_vs": ["Air Defense", "Inferno Tower"],
        "targets": "air",
    },
    "Goho (GoWiPe)": {
        "style": "ground", "min_th": 8,
        "troops": {"Golem": 2, "Wizard": 10, "Pekka": 2, "Wall Breaker": 4},
        "spells": {"Rage": 2, "Heal": 2, "Jump": 1},
        "strong_vs": ["compact_core"], "weak_vs": ["Bomb Tower", "Inferno Tower"],
        "targets": "ground",
    },
}

# Rough upgrade estimates by target type (per level step); refined by TH multiplier.
UPGRADE_BASE = {
    "building": {"resource": "gold", "cost": 1_500_000, "hours": 72},
    "troop": {"resource": "elixir", "cost": 3_000_000, "hours": 96},
    "spell": {"resource": "elixir", "cost": 2_500_000, "hours": 84},
    "hero": {"resource": "dark_elixir", "cost": 120_000, "hours": 120},
}

# Offensive importance of items for war goals (rule weights)
OFFENSE_PRIORITY = {
    "Laboratory": 1.0, "Archer Queen": 0.95, "Barbarian King": 0.9, "Grand Warden": 0.9,
    "Royal Champion": 0.85, "Army Camp": 0.85, "Clan Castle": 0.8, "Spell Factory": 0.7,
    "Rage": 0.7, "Freeze": 0.65, "Heal": 0.6,
}
DEFENSE_PRIORITY = {k: v["threat"] for k, v in DEFENSES.items()}

MAX_LEVEL_BY_TH_HINT = {  # extremely rough hero cap hint by TH (for gap scoring)
    7: 10, 8: 20, 9: 30, 10: 40, 11: 50, 12: 65, 13: 75, 14: 85, 15: 90, 16: 95, 17: 100,
}


def th_multiplier(th: int) -> float:
    return max(0.2, 0.25 + 0.075 * th)
