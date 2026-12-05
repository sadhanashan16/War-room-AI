"""Annotated Attack Blueprint generation and management.

Keeps annotation coordinate generation separate from strategy-generation logic and image rendering.
All coordinates are normalized between 0 and 1.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models import AttackBlueprint, BlueprintAnnotation, EnemyBase, User
from app.repositories import Repository
from app.schemas.strategy import BlueprintAnnotationIn, BlueprintCreate, BlueprintUpdate
from app.services.base_service import AnalysisService
from app.services.strategy_service import StrategyService


class BlueprintService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = Repository(AttackBlueprint, db)

    def _auto_annotations(self, user: User, strategy) -> list[dict]:
        annots: list[dict] = []
        ep = strategy.entry_point or {}
        if "x" in ep and "y" in ep:
            annots.append({
                "annotation_type": "entry_point",
                "label": f"Entry: {ep.get('side', 'main')}",
                "explanation": ep.get("reason", "Recommended attack entry point."),
                "points": [{"x": ep["x"], "y": ep["y"]}],
                "radius": 0.05,
                "style": {"color": "#22c55e"},
            })
            annots.append({
                "annotation_type": "attack_direction",
                "label": "Main Push",
                "explanation": "Primary army path toward base core.",
                "points": [{"x": ep["x"], "y": ep["y"]}, {"x": 0.5, "y": 0.5}],
                "style": {"color": "#eab308"},
            })
        if strategy.enemy_base_id:
            analysis = AnalysisService(self.db).latest_for_base(user, strategy.enemy_base_id)
            if analysis:
                for tz in (analysis.threat_zones or [])[:3]:
                    annots.append({
                        "annotation_type": "threat_zone",
                        "label": f"Threat: {', '.join(tz.get('members', [])[:2])}",
                        "explanation": f"Threat level {tz.get('level', 'high')} (score {tz.get('threat_score', '?')}).",
                        "points": [{"x": tz["x"], "y": tz["y"]}],
                        "radius": tz.get("radius", 0.12),
                        "style": {"color": "#ef4444"},
                    })
                for st in analysis.structures[:4]:
                    if st.category == "core":
                        annots.append({
                            "annotation_type": "important_structure",
                            "label": st.structure_type,
                            "explanation": f"Key {st.structure_type} target.",
                            "points": [{"x": st.x, "y": st.y}],
                            "style": {"color": "#f97316"},
                        })
        for step in strategy.steps:
            if step.deploy_x is not None and step.deploy_y is not None:
                atype = "spell_marker" if step.unit_type == "spell" else "troop_marker"
                annots.append({
                    "annotation_type": atype,
                    "label": f"#{step.step_number} {step.unit_name or step.action[:24]}",
                    "explanation": step.explanation or step.purpose,
                    "points": [{"x": step.deploy_x, "y": step.deploy_y}],
                    "step_number": step.step_number,
                    "style": {"color": "#3b82f6" if atype == "spell_marker" else "#a855f7"},
                })
        return annots

    def create(self, user: User, data: BlueprintCreate) -> AttackBlueprint:
        strat = StrategyService(self.db).get(user, data.strategy_id)
        base = self.db.get(EnemyBase, strat.enemy_base_id) if strat.enemy_base_id else None
        bp = AttackBlueprint(
            user_id=user.id,
            strategy_id=strat.id,
            enemy_base_id=strat.enemy_base_id,
            title=data.title or f"Blueprint: {strat.name}",
            base_image_path=base.image_path if base else None,
            meta={"coordinate_system": "normalized_0_to_1", "strategy_name": strat.name},
        )
        raw_annots = (
            [a.model_dump() for a in data.annotations]
            if data.annotations is not None
            else self._auto_annotations(user, strat)
        )
        for a in raw_annots:
            bp.annotations.append(BlueprintAnnotation(**a))
        self.db.add(bp)
        self.db.flush()
        return bp

    def get(self, user: User, blueprint_id: int) -> AttackBlueprint:
        return self.repo.get_owned(blueprint_id, user.id)

    def by_strategy(self, user: User, strategy_id: int) -> list[AttackBlueprint]:
        StrategyService(self.db).get(user, strategy_id)
        return list(self.db.scalars(
            select(AttackBlueprint)
            .where(AttackBlueprint.user_id == user.id, AttackBlueprint.strategy_id == strategy_id)
            .order_by(AttackBlueprint.id.desc())
        ).all())

    def update(self, user: User, blueprint_id: int, data: BlueprintUpdate) -> AttackBlueprint:
        bp = self.get(user, blueprint_id)
        if data.title is not None:
            bp.title = data.title
        if data.annotations is not None:
            bp.annotations.clear()
            for a in data.annotations:
                bp.annotations.append(BlueprintAnnotation(**a.model_dump()))
        bp.version += 1
        self.db.flush()
        return bp

    def add_annotation(self, user: User, blueprint_id: int, data: BlueprintAnnotationIn) -> BlueprintAnnotation:
        bp = self.get(user, blueprint_id)
        ann = BlueprintAnnotation(**data.model_dump())
        bp.annotations.append(ann)
        bp.version += 1
        self.db.flush()
        return ann

    def delete_annotation(self, user: User, blueprint_id: int, annotation_id: int) -> None:
        bp = self.get(user, blueprint_id)
        ann = self.db.get(BlueprintAnnotation, annotation_id)
        if not ann or ann.blueprint_id != bp.id:
            raise NotFoundError(f"Annotation {annotation_id} not found")
        self.db.delete(ann)
        bp.version += 1
        self.db.flush()

    def export_json(self, user: User, blueprint_id: int) -> dict:
        bp = self.get(user, blueprint_id)
        return {
            "blueprint_id": bp.id,
            "strategy_id": bp.strategy_id,
            "enemy_base_id": bp.enemy_base_id,
            "title": bp.title,
            "version": bp.version,
            "base_image_url": f"/api/v1/bases/{bp.enemy_base_id}/image" if bp.base_image_path and bp.enemy_base_id else None,
            "coordinate_system": "normalized_0_to_1",
            "annotations": [
                {
                    "id": a.id, "type": a.annotation_type, "label": a.label, "explanation": a.explanation,
                    "points": a.points, "radius": a.radius, "step_number": a.step_number, "style": a.style,
                }
                for a in bp.annotations
            ],
        }
