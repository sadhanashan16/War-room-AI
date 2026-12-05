"""Agent 1: SCOUT AGENT – Enemy Base Intelligence Agent.

Uses VisionAnalyzer (manual / mock / YOLO), OpenCV preprocessing metadata,
DBSCAN spatial clustering, and transparent weighted threat scoring.
"""
from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
from sklearn.cluster import DBSCAN

from app.agents.state import WarRoomState
from app.integrations.llm.provider import LLMError, LLMProvider
from app.integrations.vision.analyzers import get_vision_analyzer
from app.integrations.vision.base import KnownDefense, VisionInput
from app.intelligence.explainability.explainer import make_explanation
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.schemas.intelligence_engines import AgentEnvelope
from app.services.spatial_analysis import full_spatial_analysis
from app.utils.game_knowledge import CORE_STRUCTURES, DEFENSES


def dbscan_defensive_clusters(structures: list[dict[str, Any]], eps: float = 0.16, min_samples: int = 2) -> list[dict[str, Any]]:
    """Group nearby defensive structures using DBSCAN over normalized (x, y) coordinates."""
    defs = [s for s in structures if DEFENSES.get(s.get("structure_type", ""), {}).get("threat", 0.0) >= 0.4]
    if len(defs) < min_samples:
        return []
    coords = np.array([[float(s["x"]), float(s["y"])] for s in defs], dtype=np.float64)
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(coords)

    clusters: list[dict[str, Any]] = []
    for lbl in sorted(set(labels)):
        if lbl == -1:
            continue
        members = [defs[i] for i, label in enumerate(labels) if label == lbl]
        cx = round(float(np.mean([m["x"] for m in members])), 3)
        cy = round(float(np.mean([m["y"] for m in members])), 3)
        base_threat = sum(DEFENSES.get(m["structure_type"], {}).get("threat", 0.3) for m in members)
        has_core = any(m["structure_type"] in CORE_STRUCTURES for m in members)
        weighted_threat = round(base_threat * (1.2 if has_core else 1.0), 3)
        clusters.append({
            "cluster_id": int(lbl),
            "center": {"x": cx, "y": cy},
            "structures": [m["structure_type"] for m in members],
            "count": len(members),
            "contains_core": has_core,
            "weighted_threat_score": weighted_threat,
            "method": "sklearn_dbscan",
        })
    clusters.sort(key=lambda c: -c["weighted_threat_score"])
    return clusters


class ScoutAgent:
    agent_name = "scout_agent"

    def __init__(self, knowledge: GameKnowledgeEngine | None = None):
        self.knowledge = knowledge or GameKnowledgeEngine()

    def analyze(
        self,
        *,
        enemy_base: dict[str, Any],
        analysis: dict[str, Any] | None = None,
        player: dict[str, Any] | None = None,
        llm: LLMProvider | None = None,
        max_retries: int = 2,
        vision_provider: str | None = None,
    ) -> AgentEnvelope:
        t0 = time.perf_counter()
        analysis = analysis or {}
        player = player or {}
        th = int(enemy_base.get("town_hall_level", 1))

        structures: list[dict[str, Any]] = list(analysis.get("structures") or [])
        detection_source = analysis.get("analyzer") or "none"
        is_mock = bool(analysis.get("is_mock", False))

        # If no pre-computed structures, invoke VisionAnalyzer interface or manual defenses
        if not structures:
            if enemy_base.get("image_path") or vision_provider:
                analyzer = get_vision_analyzer(vision_provider)
                vout = analyzer.analyze(VisionInput(
                    image_path=enemy_base.get("image_path"),
                    image_width=enemy_base.get("image_width"),
                    image_height=enemy_base.get("image_height"),
                    town_hall_level=th,
                    known_defenses=[KnownDefense(**d) for d in enemy_base.get("known_defenses") or []],
                ))
                structures = [s.model_dump() for s in vout.structures]
                detection_source = vout.analyzer
                is_mock = vout.is_mock
            elif enemy_base.get("known_defenses"):
                structures = [
                    {
                        "structure_type": d["type"],
                        "level": d.get("level"),
                        "x": d.get("x", 0.5),
                        "y": d.get("y", 0.5),
                        "confidence": None,
                        "source": "manual",
                    }
                    for d in enemy_base["known_defenses"]
                ]
                detection_source = "manual"
                is_mock = False

        spatial = (
            {
                "entry_points": analysis.get("entry_points", []),
                "threat_zones": analysis.get("threat_zones", []),
                "weaknesses": analysis.get("weaknesses", []),
                "attack_routes": analysis.get("attack_routes", []),
            }
            if analysis.get("entry_points")
            else full_spatial_analysis(structures, th)
        )

        clusters = dbscan_defensive_clusters(structures)
        high_threats = sorted({
            s["structure_type"]
            for s in structures
            if DEFENSES.get(s.get("structure_type", ""), {}).get("threat", 0.0) >= 0.75
        })
        core_found = sorted({s["structure_type"] for s in structures if s.get("structure_type") in CORE_STRUCTURES})

        # Transparent threat scoring per structure (no fabricated range/damage values)
        core_pts = [(s["x"], s["y"]) for s in structures if s.get("structure_type") in CORE_STRUCTURES]
        scored_threats: list[dict[str, Any]] = []
        for s in structures:
            dinfo = DEFENSES.get(s.get("structure_type", ""), {})
            base_t = float(dinfo.get("threat", 0.25))
            prox_bonus = 0.0
            if core_pts and s.get("structure_type") not in CORE_STRUCTURES:
                min_d = min(math.hypot(s["x"] - cx, s["y"] - cy) for cx, cy in core_pts)
                prox_bonus = round(max(0.0, 0.15 * (1.0 - min(min_d / 0.3, 1.0))), 3)
            scored_threats.append({
                "structure_type": s.get("structure_type"),
                "threat_score": round(min(base_t + prox_bonus, 1.0), 3),
                "targets": dinfo.get("targets", "unknown"),
                "source": s.get("source", detection_source),
            })

        confidence_scores = [
            {"structure_type": s.get("structure_type"), "confidence": s.get("confidence"), "source": s.get("source")}
            for s in structures
        ]

        missing_info: list[str] = []
        warnings: list[str] = []
        if not structures:
            missing_info.append("No defensive structure coordinates provided; scouting relies on Town Hall level only.")
        if not enemy_base.get("image_path"):
            missing_info.append("No enemy base screenshot uploaded.")
        if not (player.get("army_levels") or {}).get("troops"):
            missing_info.append("Player troop levels not set.")
        if is_mock:
            warnings.append("MOCK_VISION: Detected structures are synthetic placeholders, NOT real CV predictions.")

        narrative = f"Scouted TH{th} base ({len(structures)} structures via {detection_source}); {len(spatial['entry_points'])} candidate entry points."
        errors: list[str] = []
        attempt = 1
        if llm is not None:
            prompt = f"Scout enemy TH{th} base. High threats: {high_threats}. Weaknesses: {len(spatial['weaknesses'])}."
            for attempt in range(1, max_retries + 2):  # noqa: B007 - last value is reported after the loop
                try:
                    resp = llm.complete_json("Scout Agent", prompt, {"th": th, "weaknesses": spatial["weaknesses"]})
                    narrative = resp.get("narrative") or narrative
                    errors.clear()
                    break
                except LLMError as exc:
                    errors = [str(exc)]

        elapsed = round((time.perf_counter() - t0) * 1000, 2)
        real_confs = [s["confidence"] for s in structures if s.get("confidence") is not None]
        est_conf = round(sum(real_confs) / len(real_confs), 3) if real_confs else None

        output = {
            "enemy_town_hall": th,
            "detected_structures": structures,
            "detection_source": detection_source,
            "is_mock": is_mock,
            "confidence_scores": confidence_scores,
            "high_threat_defenses": high_threats,
            "core_structures": core_found,
            "threat_scores": scored_threats,
            "threat_zones": spatial["threat_zones"],
            "defensive_clusters": clusters,
            "weaknesses": spatial["weaknesses"],
            "entry_points": spatial["entry_points"],
            "candidate_entry_points": spatial["entry_points"],
            "attack_routes": spatial["attack_routes"],
            "missing_information": missing_info,
            "estimated_confidence": est_conf,
            "narrative": narrative,
            "source": detection_source,
            "attempt": attempt,
        }

        explanation = make_explanation(
            agent_name=self.agent_name,
            decision=f"Identified {len(spatial['entry_points'])} candidate entry points and {len(clusters)} DBSCAN defensive clusters.",
            recommendation=f"Best entry: {(spatial['entry_points'][0]['side'] if spatial['entry_points'] else 'unknown')}.",
            evidence=[
                f"detection_source={detection_source}",
                f"high_threats={high_threats}",
                f"dbscan_clusters={len(clusters)}",
            ],
            risks=missing_info + warnings,
            assumptions=["Attack type compatibility uses static defense target metadata (ground/air/both)."],
            confidence=est_conf,
            confidence_type="model_confidence" if real_confs and not is_mock else "estimated_confidence",
            data_sources=[detection_source, self.knowledge.version],
            explanation=narrative,
        )

        return AgentEnvelope(
            agent_name=self.agent_name,
            status="failed" if errors else ("completed_with_warnings" if warnings else "completed"),
            execution_time_ms=elapsed,
            source=detection_source,
            is_mock=is_mock,
            input_summary={"enemy_town_hall": th, "has_image": bool(enemy_base.get("image_path")), "structure_count": len(structures)},
            output=output,
            explanation=explanation,
            warnings=warnings,
            errors=errors,
        )


def run_scout(state: WarRoomState, llm: LLMProvider, max_retries: int = 2) -> dict[str, Any]:
    """LangGraph node wrapper preserving WarRoomState compatibility."""
    env = ScoutAgent().analyze(
        enemy_base=state.get("enemy_base", {}),
        analysis=state.get("analysis", {}),
        player=state.get("player", {}),
        llm=llm,
        max_retries=max_retries,
    )
    scout_out = {**env.output, "agent_envelope": env.model_dump()}
    msg = {
        "agent_name": "scout_agent",
        "message_type": "error" if env.errors else "observation",
        "content": env.errors[0] if env.errors else env.output["narrative"],
        "payload": scout_out,
        "attempt": env.output.get("attempt", 1),
        "duration_ms": env.execution_time_ms,
    }
    statuses = {**state.get("agent_statuses", {}), "scout_agent": "failed" if env.errors else "completed"}
    errors = list(state.get("errors", []))
    if env.errors:
        errors.append(f"scout_agent: {env.errors[0]}")
    return {"scout_output": scout_out, "agent_statuses": statuses, "messages": [*state.get("messages", []), msg], "errors": errors}
