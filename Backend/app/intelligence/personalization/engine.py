"""Personalized Attack Strategy engine (rule-based + statistical + player history)."""
from __future__ import annotations

from collections import Counter
from typing import Any

from app.utils.game_knowledge import ARCHETYPES


def generate_personalized_recommendations(
    *,
    player_th: int,
    army_levels: dict,
    preferred_styles: list[str],
    preferred_troops: list[str],
    learned_weights: dict[str, float],
    history_rows: list[dict[str, Any]],
    enemy_th: int | None = None,
) -> list[dict[str, Any]]:
    troops = army_levels.get("troops", {})
    # Compute historical win rates by strategy
    strat_stats: dict[str, dict[str, Any]] = {}
    mistake_counts: Counter[str] = Counter()
    for h in history_rows:
        sn = h.get("strategy_name")
        if sn:
            st = strat_stats.setdefault(sn, {"total": 0, "wins": 0, "stars": []})
            st["total"] += 1
            if h.get("result") == "win":
                st["wins"] += 1
            if h.get("stars") is not None:
                st["stars"].append(h["stars"])
        for m in h.get("mistakes") or []:
            mistake_counts[m] += 1

    recs: list[dict[str, Any]] = []
    for name, arch in ARCHETYPES.items():
        if player_th < arch["min_th"]:
            continue
        score = 0.45
        reasons: list[str] = []
        if arch["style"] in preferred_styles:
            score += 0.15
            reasons.append(f"Matches preferred style '{arch['style']}'")
        if any(t in preferred_troops for t in arch["troops"]):
            score += 0.1
            reasons.append("Includes player's preferred troops")
        have = sum(1 for t in arch["troops"] if t in troops)
        if troops:
            score += 0.15 * (have / max(len(arch["troops"]), 1))
            reasons.append(f"{have}/{len(arch['troops'])} core troops available in profile")
        hist = strat_stats.get(name)
        if hist and hist["total"] > 0:
            wr = hist["wins"] / hist["total"]
            score += (wr - 0.5) * 0.25
            reasons.append(f"Historical win rate {wr:.0%} across {hist['total']} attack(s)")
        w = learned_weights.get(name, 0.0)
        if isinstance(w, (int, float)) and w:
            score += max(min(w * 0.1, 0.15), -0.15)
            reasons.append(f"Adaptive preference weight {w:+.2f}")

        risks = []
        if enemy_th and enemy_th > player_th:
            risks.append(f"Attacking up (TH{player_th} vs TH{enemy_th}) increases 1-star risk.")
        if mistake_counts:
            top_m, cnt = mistake_counts.most_common(1)[0]
            risks.append(f"Watch repeated mistake: '{top_m}' ({cnt}x in history).")

        conf = round(min(max(score, 0.1), 0.95), 3)
        recs.append({
            "recommendation_type": "attack_style",
            "title": f"{name} ({arch['style']})",
            "recommendation": {
                "strategy_name": name, "attack_style": arch["style"],
                "troops": arch["troops"], "spells": arch["spells"],
            },
            "source": "hybrid" if hist else "rule_based",
            "reason": "; ".join(reasons) or f"Compatible with TH{player_th}.",
            "player_context": {"town_hall_level": player_th, "preferred_styles": preferred_styles},
            "supporting_history": hist or {"total": 0, "wins": 0},
            "expected_benefit": f"High synergy with TH{player_th} army and player preferences.",
            "risks": risks,
            "confidence": conf,
            "confidence_is_estimated": True,
        })
    recs.sort(key=lambda r: -r["confidence"])
    return recs
