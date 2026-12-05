"""Phase 3 Automation Jobs — all jobs delegate to existing WARROOM AI services."""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import utcnow
from app.integrations.clash_api import ClashApiNotConfigured, ClashOfClansAPI
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.models import (
    AttackHistory,
    AttackStrategy,
    EnemyBase,
    PlayerMemory,
    PlayerProfile,
    RecommendationFeedback,
    UpgradeRecommendation,
    User,
    VillageProfile,
)
from app.schemas.strategy import WarRoomRunIn
from app.services.base_service import AnalysisService
from app.services.companion_service import CompanionService
from app.services.game_data_service import GameDataService
from app.services.intelligence_service import IntelligenceService
from app.services.memory_service import MemoryCreate, MemoryService
from app.services.upgrade_service import UpgradeService
from app.services.village_service import VillageService
from app.services.war_room_service import WarRoomService
from app.websocket.manager import ws_manager

logger = logging.getLogger("warroom.automation.jobs")


def _target_users(db: Session, user_id: int | None) -> list[User]:
    if user_id is not None:
        u = db.get(User, user_id)
        return [u] if (u and u.is_active) else []
    return list(db.scalars(select(User).where(User.is_active.is_(True))).all())


def _notify(db: Session, user_id: int, *, category: str, title: str, message: str, event_type: str, data: dict[str, Any] | None = None) -> None:
    CompanionService(db).notify(
        user_id, category=category, title=title, message=message, priority="medium", source="automation"
    )
    ws_manager.emit_from_sync(user_id, event_type, {"title": title, "message": message, **(data or {})})


# ---------------------------------------------------------------------------
# A. Game Data Refresh
# ---------------------------------------------------------------------------
def game_data_refresh_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    gk = GameKnowledgeEngine()
    api = ClashOfClansAPI()
    api_checked = False
    locations_count = None
    note = "Validated local GameKnowledgeEngine; official CoC API token not configured."

    if api.configured:
        try:
            locs = api.get_locations()
            locations_count = len(locs.get("items", []))
            api_checked = True
            note = "Validated local knowledge and official CoC API /locations."
        except Exception as exc:  # noqa: BLE001 - preserve previous valid data on failure
            note = f"Official API check failed ({type(exc).__name__}); preserved local knowledge {gk.version}."

    if user_id is not None:
        _notify(
            db, user_id, category="system", title="Game Data Refresh",
            message=note, event_type="automation_data_refresh",
            data={"knowledge_version": gk.version, "api_checked": api_checked},
        )
    return {
        "knowledge_version": gk.version,
        "last_verified_date": gk.last_verified_date,
        "official_api_checked": api_checked,
        "locations_count": locations_count,
        "refreshed_at": utcnow().isoformat(),
        "note": note,
    }


# ---------------------------------------------------------------------------
# B. Player Data Refresh
# ---------------------------------------------------------------------------
def player_data_refresh_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    users = _target_users(db, user_id)
    gd = GameDataService(db)
    refreshed = 0
    skipped = 0
    errors: list[str] = []

    for u in users:
        prof = db.scalar(select(PlayerProfile).where(PlayerProfile.user_id == u.id))
        if not prof or not prof.player_tag:
            skipped += 1
            continue
        if not gd.api.configured:
            skipped += 1
            continue
        try:
            gd.sync_profile(u, prof.player_tag)
            refreshed += 1
            _notify(
                db, u.id, category="system", title="Player Profile Synced",
                message=f"Refreshed profile {prof.player_tag} from official CoC API.",
                event_type="automation_player_refresh",
            )
        except ClashApiNotConfigured:
            skipped += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(f"user={u.id}: {type(exc).__name__}")

    return {"users_checked": len(users), "refreshed": refreshed, "skipped": skipped, "errors": errors}


# ---------------------------------------------------------------------------
# C. Feedback Processing
# ---------------------------------------------------------------------------
def feedback_processing_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    stmt = select(AttackHistory).order_by(AttackHistory.id.desc()).limit(100)
    if user_id is not None:
        stmt = select(AttackHistory).where(AttackHistory.user_id == user_id).order_by(AttackHistory.id.desc()).limit(100)
    rows = list(db.scalars(stmt).all())

    memories_synced = 0
    for row in rows:
        exists = db.scalar(
            select(PlayerMemory.id).where(
                PlayerMemory.user_id == row.user_id,
                PlayerMemory.battle_id == row.battle_id,
                PlayerMemory.memory_type == "battle",
            )
        )
        if exists:
            continue
        u = db.get(User, row.user_id)
        if not u:
            continue
        content = (
            f"Battle #{row.battle_id}: {row.strategy_name or 'Custom'} ({row.attack_style or 'unknown'}) -> "
            f"{row.result or 'unknown'} ({row.stars or 0} stars, {row.destruction_percentage or 0}%)."
        )
        MemoryService(db).create(
            u,
            MemoryCreate(
                memory_type="battle",
                content=content,
                tags=[t for t in [row.attack_style, row.result] if t],
                battle_id=row.battle_id,
                strategy_id=row.strategy_id,
                source="automation",
                verified=True,
                importance=0.6,
            ),
        )
        memories_synced += 1

    fb_stmt = select(RecommendationFeedback)
    if user_id is not None:
        fb_stmt = fb_stmt.where(RecommendationFeedback.user_id == user_id)
    feedback_count = len(list(db.scalars(fb_stmt).all()))

    return {"battles_scanned": len(rows), "memories_synced": memories_synced, "feedback_records": feedback_count}


# ---------------------------------------------------------------------------
# D. Adaptive Intelligence Update
# ---------------------------------------------------------------------------
def adaptive_intelligence_update_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    users = _target_users(db, user_id)
    isvc = IntelligenceService(db)
    updated = 0
    cold_start_users = 0

    for u in users:
        has_hist = db.scalar(select(AttackHistory.id).where(AttackHistory.user_id == u.id).limit(1))
        if not has_hist:
            cold_start_users += 1
            continue
        summary = isvc.performance_summary(u, save_snapshot=True)
        isvc.analyze_behavior(u)
        isvc.generate_recommendations(u, limit=3)
        updated += 1
        _notify(
            db, u.id, category="recommendation_change",
            title="Strategy Insights Updated",
            message=f"Updated stats & recommendations across {summary['total_attacks']} recorded attack(s).",
            event_type="automation_intelligence_updated",
            data={"total_attacks": summary["total_attacks"]},
        )
    return {"users_updated": updated, "cold_start_users": cold_start_users}


# ---------------------------------------------------------------------------
# E. Upgrade Re-evaluation
# ---------------------------------------------------------------------------
def upgrade_reevaluation_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    vsvc = VillageService(db)
    usvc = UpgradeService(db)
    users = _target_users(db, user_id)
    villages_checked = 0
    upgrades_completed = 0
    reevaluated = 0

    for u in users:
        v = db.scalar(select(VillageProfile).where(VillageProfile.user_id == u.id))
        if not v:
            continue
        villages_checked += 1
        done = vsvc.refresh_upgrades(v)
        upgrades_completed += len(done)

        has_pending = db.scalar(
            select(UpgradeRecommendation.id).where(
                UpgradeRecommendation.user_id == u.id, UpgradeRecommendation.status == "pending"
            ).limit(1)
        )
        # Avoid unnecessary recalculation unless upgrades completed or no pending recommendations exist
        if done or not has_pending:
            recs = usvc.generate_priorities(u, limit=10)
            reevaluated += 1
            if recs:
                _notify(
                    db, u.id, category="recommended_action",
                    title="Upgrade Priorities Refreshed",
                    message=f"Top priority: {recs[0].target_name} (Lv {recs[0].current_level} -> {recs[0].target_level}).",
                    event_type="automation_upgrades_updated",
                    data={"top_upgrade": recs[0].target_name, "upgrades_completed": len(done)},
                )

    return {
        "villages_checked": villages_checked,
        "upgrades_completed": upgrades_completed,
        "reevaluated": reevaluated,
    }


# ---------------------------------------------------------------------------
# F. War Briefing
# ---------------------------------------------------------------------------
def war_briefing_job(db: Session, *, user_id: int | None = None) -> dict[str, Any]:
    users = _target_users(db, user_id)
    briefings_created = 0
    workflows_triggered = 0

    for u in users:
        latest_base = db.scalar(
            select(EnemyBase).where(EnemyBase.user_id == u.id).order_by(EnemyBase.id.desc())
        )
        if not latest_base:
            continue

        strategy = db.scalar(
            select(AttackStrategy)
            .where(AttackStrategy.user_id == u.id, AttackStrategy.enemy_base_id == latest_base.id)
            .order_by(AttackStrategy.id.desc())
        )
        # Trigger orchestration workflow ONLY when agent analysis is genuinely needed
        if strategy is None:
            analysis = AnalysisService(db).latest_for_base(u, latest_base.id)
            if analysis is None:
                analysis = AnalysisService(db).run(u, latest_base.id)
            _, strategy = WarRoomService(db).run(u, WarRoomRunIn(enemy_base_id=latest_base.id, analysis_id=analysis.id))
            workflows_triggered += 1

        perf = IntelligenceService(db).performance_summary(u)
        content = (
            f"War Briefing for Base #{latest_base.id} (TH{latest_base.town_hall_level}): "
            f"Recommended plan '{strategy.name}' ({strategy.attack_style}); "
            f"historical attacks={perf['total_attacks']}."
        )
        MemoryService(db).create(
            u,
            MemoryCreate(
                memory_type="war_briefing",
                content=content,
                tags=["war_briefing", strategy.attack_style],
                strategy_id=strategy.id,
                source="automation",
                verified=False,
                importance=0.8,
            ),
        )
        briefings_created += 1
        _notify(
            db, u.id, category="recommended_action",
            title="War Briefing Ready",
            message=content,
            event_type="automation_war_briefing",
            data={"strategy_id": strategy.id, "base_id": latest_base.id},
        )

    return {"briefings_created": briefings_created, "workflows_triggered": workflows_triggered}


# ---------------------------------------------------------------------------
# Backward-compatible aliases (used by existing tests)
# ---------------------------------------------------------------------------
def refresh_all_village_upgrades(db: Session) -> dict[str, int]:
    res = upgrade_reevaluation_job(db)
    return {"villages_checked": res["villages_checked"], "upgrades_completed": res["upgrades_completed"]}


def refresh_player_intelligence_snapshots(db: Session) -> dict[str, int]:
    res = adaptive_intelligence_update_job(db)
    return {"users_refreshed": res["users_updated"]}


def sync_recent_battles_to_memory(db: Session) -> dict[str, int]:
    res = feedback_processing_job(db)
    return {"memories_synced": res["memories_synced"]}
