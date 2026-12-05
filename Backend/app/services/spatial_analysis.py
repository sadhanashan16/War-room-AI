"""Rule-based spatial reasoning over identified structures (normalized coords).

Derives entry points, threat zones, weaknesses and attack routes. Works identically on
manual, mock or model-detected structures; provenance is carried through by the caller.
"""
from __future__ import annotations

import math

from app.utils.game_knowledge import CORE_STRUCTURES, DEFENSES

SIDES = {
    "north": (0.5, 0.03), "north_east": (0.9, 0.1), "east": (0.97, 0.5), "south_east": (0.9, 0.9),
    "south": (0.5, 0.97), "south_west": (0.1, 0.9), "west": (0.03, 0.5), "north_west": (0.1, 0.1),
}


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def threat_of(s: dict) -> float:
    return DEFENSES.get(s["structure_type"], {}).get("threat", 0.2)


def side_exposure(structures: list[dict], radius: float = 0.4) -> dict[str, dict]:
    out = {}
    for side, pt in SIDES.items():
        ground = air = 0.0
        near = []
        for s in structures:
            d = _dist(pt, (s["x"], s["y"]))
            if d > radius:
                continue
            w = threat_of(s) * (1 - d / radius)
            tgt = DEFENSES.get(s["structure_type"], {}).get("targets", "both")
            if tgt in ("ground", "both"):
                ground += w
            if tgt in ("air", "both"):
                air += w
            near.append(s["structure_type"])
        out[side] = {"ground": round(ground, 3), "air": round(air, 3), "total": round(ground + air, 3),
                     "nearby": sorted(set(near))}
    return out


def entry_points(structures: list[dict], top_n: int = 3) -> list[dict]:
    exp = side_exposure(structures)
    ranked = sorted(exp.items(), key=lambda kv: kv[1]["total"])
    max_total = max((v["total"] for v in exp.values()), default=1) or 1
    res = []
    for side, v in ranked[:top_n]:
        x, y = SIDES[side]
        res.append({
            "side": side, "x": x, "y": y,
            "ground_exposure": v["ground"], "air_exposure": v["air"],
            "relative_safety": round(1 - v["total"] / max_total, 3),
            "nearby_defenses": v["nearby"],
            "reason": f"Lowest weighted defensive exposure on the {side.replace('_', ' ')} side",
        })
    return res


def threat_zones(structures: list[dict], min_threat: float = 0.7, merge_dist: float = 0.15) -> list[dict]:
    hot = [s for s in structures if threat_of(s) >= min_threat]
    zones: list[dict] = []
    for s in hot:
        for z in zones:
            if _dist((z["x"], z["y"]), (s["x"], s["y"])) <= merge_dist:
                z["members"].append(s["structure_type"])
                n = len(z["members"])
                z["x"] = round((z["x"] * (n - 1) + s["x"]) / n, 3)
                z["y"] = round((z["y"] * (n - 1) + s["y"]) / n, 3)
                z["threat_score"] = round(z["threat_score"] + threat_of(s), 3)
                break
        else:
            zones.append({"x": s["x"], "y": s["y"], "members": [s["structure_type"]], "threat_score": threat_of(s)})
    for z in zones:
        z["radius"] = round(min(0.08 + 0.03 * len(z["members"]), 0.25), 3)
        z["level"] = "critical" if z["threat_score"] >= 1.6 else "high" if z["threat_score"] >= 0.85 else "medium"
    return sorted(zones, key=lambda z: -z["threat_score"])


def weaknesses(structures: list[dict], th: int) -> list[dict]:
    out = []
    exp = side_exposure(structures)
    by_type: dict[str, list[dict]] = {}
    for s in structures:
        by_type.setdefault(s["structure_type"], []).append(s)

    weakest_side = min(exp.items(), key=lambda kv: kv[1]["total"])
    out.append({"type": "weak_side", "side": weakest_side[0],
                "description": f"{weakest_side[0].replace('_', ' ').title()} side has the lowest defensive coverage.",
                "applies_to": "both"})
    air_def = by_type.get("Air Defense", [])
    if th >= 4 and len(air_def) <= 2:
        out.append({"type": "low_air_defense_count", "description": f"Only {len(air_def)} Air Defense(s) identified; air attacks may be viable.",
                    "applies_to": "air"})
    if air_def:
        xs = [a["x"] for a in air_def]
        ys = [a["y"] for a in air_def]
        if max(xs) - min(xs) < 0.3 and max(ys) - min(ys) < 0.3:
            out.append({"type": "clustered_air_defense", "description": "Air Defenses are clustered; one side is under-protected against air.",
                        "applies_to": "air"})
    splash = sum(len(by_type.get(n, [])) for n, d in DEFENSES.items() if d["splash"] and d["targets"] in ("ground", "both"))
    if splash <= 2:
        out.append({"type": "low_ground_splash", "description": "Few ground splash defenses identified; mass ground troops (e.g. Hog/Miner) are favoured.",
                    "applies_to": "ground"})
    th_pos = by_type.get("Town Hall", [None])[0]
    if th_pos and _dist((th_pos["x"], th_pos["y"]), (0.5, 0.5)) > 0.25:
        out.append({"type": "exposed_town_hall", "description": "Town Hall is off-centre and may be reachable early.",
                    "applies_to": "both"})
    return out


def attack_routes(structures: list[dict], entries: list[dict], zones: list[dict]) -> list[dict]:
    th = next((s for s in structures if s["structure_type"] == "Town Hall"), {"x": 0.5, "y": 0.5})
    core = [s for s in structures if s["structure_type"] in CORE_STRUCTURES and s["structure_type"] != "Town Hall"]
    routes = []
    for e in entries:
        start = (e["x"], e["y"])
        mid = core and min(core, key=lambda c: _dist(start, (c["x"], c["y"])))
        waypoints = [{"x": e["x"], "y": e["y"]}]
        if mid:
            waypoints.append({"x": mid["x"], "y": mid["y"]})
        waypoints.append({"x": th["x"], "y": th["y"]})
        crossed = [z for z in zones if any(_dist((w["x"], w["y"]), (z["x"], z["y"])) <= z["radius"] for w in waypoints)]
        routes.append({
            "entry_side": e["side"], "waypoints": waypoints,
            "first_target": mid["structure_type"] if mid else "Town Hall",
            "threat_zones_crossed": len(crossed),
            "estimated_difficulty": "high" if len(crossed) >= 2 else "medium" if crossed else "low",
        })
    return sorted(routes, key=lambda r: r["threat_zones_crossed"])


def full_spatial_analysis(structures: list[dict], th: int) -> dict:
    entries = entry_points(structures)
    zones = threat_zones(structures)
    return {
        "entry_points": entries,
        "threat_zones": zones,
        "weaknesses": weaknesses(structures, th),
        "attack_routes": attack_routes(structures, entries, zones),
        "side_exposure": side_exposure(structures),
    }
