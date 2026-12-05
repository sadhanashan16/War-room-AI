"""Engine A: Central Deterministic Rules Engine.

Classifies rules into:
1. hard_constraint   - violations block recommendation (LLM cannot override)
2. game_constraint   - violations block or require explicit correction
3. player_constraint - player-specific restrictions / missing units
4. soft_preference   - influences ranking, does not block
"""
from __future__ import annotations

from typing import Any

from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.schemas.intelligence_engines import RuleEvaluation


class RulesEngine:
    def __init__(self, knowledge: GameKnowledgeEngine | None = None):
        self.knowledge = knowledge or GameKnowledgeEngine()

    def validate_strategy(
        self,
        *,
        town_hall_level: int,
        troop_composition: dict[str, int],
        spells: dict[str, int],
        heroes: list[str] | None = None,
        siege_machines: list[str] | None = None,
        player_army_levels: dict[str, dict[str, int]] | None = None,
        preferred_styles: list[str] | None = None,
        attack_style: str | None = None,
        has_steps: bool = True,
    ) -> list[RuleEvaluation]:
        evals: list[RuleEvaluation] = []
        player_troops = (player_army_levels or {}).get("troops", {})
        player_spells = (player_army_levels or {}).get("spells", {})
        player_heroes = (player_army_levels or {}).get("heroes", {})
        player_sieges = (player_army_levels or {}).get("siege_machines", {})

        # 1. Input completeness (game_constraint / warning)
        missing_inputs = []
        if not troop_composition:
            missing_inputs.append("troop_composition is empty")
        if not has_steps:
            missing_inputs.append("deployment_steps missing")
        evals.append(RuleEvaluation(
            rule_id="RULE_INPUT_COMPLETENESS",
            category="hard_constraint" if not troop_composition else "game_constraint",
            description="Strategy must define troops and deployment steps.",
            status="passed" if not missing_inputs else "failed",
            severity="critical" if not troop_composition else "high" if missing_inputs else "low",
            evidence=[f"troop_types={len(troop_composition)}", f"has_steps={has_steps}"],
            explanation="Inputs complete." if not missing_inputs else "; ".join(missing_inputs),
            suggested_correction="Provide non-empty troop_composition and ordered deployment steps." if missing_inputs else None,
        ))

        # 2. Troop TH restrictions & army capacity (hard_constraint)
        troop_housing = 0
        th_bad_troops: list[str] = []
        unknown_troops: list[str] = []
        for t, qty in troop_composition.items():
            spec = self.knowledge.get_troop(t)
            if not spec:
                unknown_troops.append(t)
                continue
            if town_hall_level < spec["min_th"]:
                th_bad_troops.append(f"{t} (min TH{spec['min_th']})")
            troop_housing += spec["housing"] * max(int(qty), 0)

        evals.append(RuleEvaluation(
            rule_id="RULE_TROOP_TH_RESTRICTION",
            category="hard_constraint",
            description="All troops must be unlocked at the player's Town Hall level.",
            status="passed" if not th_bad_troops else "failed",
            severity="critical" if th_bad_troops else "low",
            evidence=[f"player_th={town_hall_level}", f"violations={th_bad_troops}"],
            explanation="All troops valid for TH." if not th_bad_troops else f"Locked at TH{town_hall_level}: {', '.join(th_bad_troops)}",
            suggested_correction="Replace locked troops with TH-compatible alternatives." if th_bad_troops else None,
        ))

        cap = self.knowledge.army_capacity(town_hall_level)
        cap_ok = troop_housing <= cap
        evals.append(RuleEvaluation(
            rule_id="RULE_ARMY_CAPACITY",
            category="hard_constraint",
            description="Total troop housing must not exceed Town Hall camp capacity.",
            status="passed" if cap_ok else "failed",
            severity="critical" if not cap_ok else "low",
            evidence=[f"troop_housing={troop_housing}", f"max_capacity={cap}"],
            explanation=f"Army housing {troop_housing}/{cap}." if cap_ok else f"Army housing {troop_housing} exceeds TH{town_hall_level} limit {cap}.",
            suggested_correction="Reduce troop counts to fit within camp housing." if not cap_ok else None,
        ))

        # 3. Spell TH restrictions & spell capacity (hard_constraint)
        spell_housing = 0
        th_bad_spells: list[str] = []
        for s, qty in spells.items():
            spec = self.knowledge.get_spell(s)
            if not spec:
                continue
            if town_hall_level < spec["min_th"]:
                th_bad_spells.append(f"{s} (min TH{spec['min_th']})")
            spell_housing += spec["housing"] * max(int(qty), 0)

        spell_cap = self.knowledge.spell_capacity(town_hall_level)
        spell_ok = not th_bad_spells and spell_housing <= spell_cap
        evals.append(RuleEvaluation(
            rule_id="RULE_SPELL_CAPACITY_AND_TH",
            category="hard_constraint",
            description="Spells must be unlocked at TH and fit within spell housing capacity.",
            status="passed" if spell_ok else "failed",
            severity="critical" if not spell_ok else "low",
            evidence=[f"spell_housing={spell_housing}", f"max_spell_capacity={spell_cap}", f"locked={th_bad_spells}"],
            explanation=f"Spells {spell_housing}/{spell_cap} valid." if spell_ok else f"Spell constraint failed: housing={spell_housing}/{spell_cap}, locked={th_bad_spells}.",
            suggested_correction="Adjust spell selection or counts to fit spell capacity." if not spell_ok else None,
        ))

        # 4. Hero & Siege TH restrictions (hard_constraint)
        bad_heroes = [
            f"{h} (min TH{self.knowledge.get_hero(h)['min_th']})"
            for h in (heroes or [])
            if self.knowledge.get_hero(h) and town_hall_level < self.knowledge.get_hero(h)["min_th"]
        ]
        bad_sieges = [
            f"{s} (min TH{self.knowledge.get_siege(s)['min_th']})"
            for s in (siege_machines or [])
            if self.knowledge.get_siege(s) and town_hall_level < self.knowledge.get_siege(s)["min_th"]
        ]
        hs_ok = not bad_heroes and not bad_sieges
        evals.append(RuleEvaluation(
            rule_id="RULE_HERO_AND_SIEGE_TH",
            category="hard_constraint",
            description="Heroes and siege machines must be unlocked at Town Hall.",
            status="passed" if hs_ok else "failed",
            severity="critical" if not hs_ok else "low",
            evidence=[f"bad_heroes={bad_heroes}", f"bad_sieges={bad_sieges}"],
            explanation="Heroes/siege valid." if hs_ok else f"Unavailable at TH{town_hall_level}: {', '.join(bad_heroes + bad_sieges)}",
            suggested_correction="Remove heroes or siege machines locked at this TH." if not hs_ok else None,
        ))

        # 5. Player troop/spell/hero availability (player_constraint)
        if player_troops:
            missing_t = [t for t in troop_composition if t not in player_troops]
            evals.append(RuleEvaluation(
                rule_id="RULE_PLAYER_TROOP_AVAILABILITY",
                category="player_constraint",
                description="Recommended troops should exist in the player's recorded troop levels.",
                status="passed" if not missing_t else "warning",
                severity="medium" if missing_t else "low",
                evidence=[f"missing_troops={missing_t}"],
                explanation="All troops recorded in player profile." if not missing_t else f"Unrecorded troop levels: {', '.join(missing_t)}",
                suggested_correction=f"Verify or substitute {', '.join(missing_t)}." if missing_t else None,
            ))
        if player_spells:
            missing_s = [s for s in spells if s not in player_spells]
            evals.append(RuleEvaluation(
                rule_id="RULE_PLAYER_SPELL_AVAILABILITY",
                category="player_constraint",
                description="Recommended spells should exist in the player's recorded spell levels.",
                status="passed" if not missing_s else "warning",
                severity="medium" if missing_s else "low",
                evidence=[f"missing_spells={missing_s}"],
                explanation="All spells recorded." if not missing_s else f"Unrecorded spell levels: {', '.join(missing_s)}",
                suggested_correction=f"Verify or substitute {', '.join(missing_s)}." if missing_s else None,
            ))
        if player_heroes and heroes:
            missing_h = [h for h in heroes if h not in player_heroes]
            if missing_h:
                evals.append(RuleEvaluation(
                    rule_id="RULE_PLAYER_HERO_AVAILABILITY",
                    category="player_constraint",
                    description="Recommended heroes should be unlocked in player profile.",
                    status="warning",
                    severity="medium",
                    evidence=[f"missing_heroes={missing_h}"],
                    explanation=f"Heroes not recorded in profile: {', '.join(missing_h)}",
                    suggested_correction="Adjust hero assumptions or update player profile.",
                ))
        if player_sieges and siege_machines:
            missing_sg = [s for s in siege_machines if s not in player_sieges]
            if missing_sg:
                evals.append(RuleEvaluation(
                    rule_id="RULE_PLAYER_SIEGE_AVAILABILITY",
                    category="player_constraint",
                    description="Siege machines should be available or donated via Clan Castle.",
                    status="warning",
                    severity="low",
                    evidence=[f"missing_sieges={missing_sg}"],
                    explanation=f"Siege machines not in profile (may require CC donation): {', '.join(missing_sg)}",
                    suggested_correction="Request siege machine in Clan Castle.",
                ))

        # 6. Soft preference (soft_preference)
        if preferred_styles and attack_style:
            matched = attack_style in preferred_styles
            evals.append(RuleEvaluation(
                rule_id="RULE_SOFT_STYLE_PREFERENCE",
                category="soft_preference",
                description="Strategy style aligns with player's preferred attack styles.",
                status="passed" if matched else "warning",
                severity="low",
                evidence=[f"style={attack_style}", f"preferred={preferred_styles}"],
                explanation="Matches preferred style." if matched else f"'{attack_style}' differs from preferred styles {preferred_styles}.",
            ))

        if unknown_troops:
            evals.append(RuleEvaluation(
                rule_id="RULE_UNKNOWN_TROOP_NAME",
                category="game_constraint",
                description="Troop names should match known game knowledge entries.",
                status="warning",
                severity="medium",
                evidence=[f"unknown={unknown_troops}"],
                explanation=f"Unknown troop(s) not in knowledge base: {', '.join(unknown_troops)}",
            ))

        return evals

    def validate_upgrade(
        self,
        *,
        kind: str,
        name: str,
        current_level: int,
        max_level: int | None,
        is_upgrading: bool,
        town_hall_level: int,
        owned_names: set[str],
        resources: dict[str, int],
        builders_available: int,
        lab_busy: bool,
    ) -> list[RuleEvaluation]:
        est = self.knowledge.upgrade_estimate(kind, name, town_hall_level, current_level)
        evals: list[RuleEvaluation] = []

        # 1. Already upgrading (hard_constraint)
        evals.append(RuleEvaluation(
            rule_id="RULE_UPGRADE_NOT_ALREADY_RUNNING",
            category="hard_constraint",
            description="Item must not already be upgrading.",
            status="failed" if is_upgrading else "passed",
            severity="critical" if is_upgrading else "low",
            evidence=[f"is_upgrading={is_upgrading}"],
            explanation="Item is already upgrading." if is_upgrading else "Item is idle.",
            suggested_correction="Wait for current upgrade to finish." if is_upgrading else None,
        ))

        # 2. Max level check (hard_constraint)
        at_max = max_level is not None and current_level >= max_level
        evals.append(RuleEvaluation(
            rule_id="RULE_UPGRADE_BELOW_MAX",
            category="hard_constraint",
            description="Item must be below its maximum level.",
            status="failed" if at_max else "passed",
            severity="critical" if at_max else "low",
            evidence=[f"current={current_level}", f"max={max_level}"],
            explanation="Already at max level." if at_max else "Upgrade level available.",
        ))

        # 3. Prerequisites (game_constraint)
        missing_deps = [d for d in est["dependencies"] if d not in owned_names]
        evals.append(RuleEvaluation(
            rule_id="RULE_UPGRADE_PREREQUISITES",
            category="game_constraint",
            description="Required buildings (e.g. Laboratory, Spell Factory) must exist.",
            status="failed" if missing_deps else "passed",
            severity="high" if missing_deps else "low",
            evidence=[f"dependencies={est['dependencies']}", f"missing={missing_deps}"],
            explanation="Prerequisites satisfied." if not missing_deps else f"Missing prerequisite(s): {', '.join(missing_deps)}",
            suggested_correction=f"Build/record {', '.join(missing_deps)} first." if missing_deps else None,
        ))

        # 4. Resource feasibility (player_constraint)
        rtype = est["resource_type"]
        cost = est["resource_cost"]
        avail = resources.get(rtype, 0)
        res_ok = avail >= cost
        evals.append(RuleEvaluation(
            rule_id="RULE_UPGRADE_RESOURCE_FEASIBILITY",
            category="player_constraint",
            description="Player resources must cover estimated upgrade cost.",
            status="passed" if res_ok else "warning",
            severity="medium" if not res_ok else "low",
            evidence=[f"resource={rtype}", f"available={avail}", f"estimated_cost={cost}"],
            explanation=f"Sufficient {rtype} ({avail:,} >= {cost:,} est.)." if res_ok else f"Short {cost - avail:,} {rtype} (est.).",
            suggested_correction=f"Farm {cost - avail:,} more {rtype} before starting." if not res_ok else None,
        ))

        # 5. Builder / Laboratory availability (player_constraint)
        if kind in ("troop", "spell"):
            evals.append(RuleEvaluation(
                rule_id="RULE_LAB_AVAILABILITY",
                category="player_constraint",
                description="Laboratory must be idle for troop/spell upgrades.",
                status="warning" if lab_busy else "passed",
                severity="medium" if lab_busy else "low",
                evidence=[f"lab_busy={lab_busy}"],
                explanation="Laboratory is currently busy." if lab_busy else "Laboratory slot available.",
            ))
        else:
            b_ok = builders_available > 0
            evals.append(RuleEvaluation(
                rule_id="RULE_BUILDER_AVAILABILITY",
                category="player_constraint",
                description="At least one builder must be available.",
                status="passed" if b_ok else "warning",
                severity="medium" if not b_ok else "low",
                evidence=[f"builders_available={builders_available}"],
                explanation=f"{builders_available} builder(s) free." if b_ok else "All builders busy; schedule will queue.",
            ))

        return evals

    @staticmethod
    def has_hard_violations(evals: list[RuleEvaluation]) -> bool:
        return any(e.category == "hard_constraint" and e.status == "failed" for e in evals)
