"""Tests for app/orchestration and app/automation layer integration."""
from datetime import datetime, timedelta, timezone

from app.automation.service import AutomationService
from app.database.session import SessionLocal
from app.integrations.llm.provider import MockLLMProvider
from app.orchestration import build_war_room_graph, resolve_conflicts, should_revise


def test_orchestration_debate_and_conflict_resolution():
    assert should_revise({"needs_revision": True, "revision_count": 0, "max_revisions": 2}) == "revise"
    assert should_revise({"needs_revision": True, "revision_count": 3, "max_revisions": 2}) == "approve"

    res = resolve_conflicts(
        scout_output={"missing_information": ["No screenshot"]},
        strategist_output={"entry_point": {"side": "north"}},
        critic_output={
            "violated_constraints": [{"category": "hard_constraint", "rule_id": "RULE_ARMY_CAPACITY"}],
            "risks": ["Over capacity"],
            "recommended_adjustments": ["Reduce troops"],
        },
    )
    assert res["hard_constraints_passed"] is False
    assert res["resolution_status"] == "blocked_by_hard_constraint"

    graph = build_war_room_graph(llm=MockLLMProvider(), max_retries=1)
    out = graph.invoke({
        "enemy_base": {"town_hall_level": 12, "known_defenses": [{"type": "Eagle Artillery", "x": 0.5, "y": 0.5}]},
        "analysis": {},
        "player": {"town_hall_level": 12, "army_levels": {"troops": {"Hog Rider": 9, "Miner": 6}}},
        "revision_count": 0,
        "max_revisions": 1,
        "agent_statuses": {},
        "messages": [],
        "errors": [],
    })
    assert "conflict_resolution" in out
    assert out["conflict_resolution"]["hard_constraints_passed"] is True
    assert out["chief_output"]["selected_strategy"] is not None


def test_automation_jobs_with_services(client, auth, player):
    # Create village with an expired active upgrade + complete a battle
    client.put("/api/v1/village", headers=auth, json={
        "town_hall_level": 12,
        "builders_total": 3,
        "builders_available": 3,
        "buildings": [{"name": "Cannon", "level": 10, "category": "defense"}],
    })
    v = client.get("/api/v1/village", headers=auth).json()["data"]
    past = (datetime.now(timezone.utc) - timedelta(hours=5)).isoformat()
    client.post("/api/v1/village/upgrades/start", headers=auth, json={
        "kind": "building", "item_id": v["buildings"][0]["id"], "duration_hours": 1, "started_at": past,
    })

    strat = client.post("/api/v1/strategies", headers=auth, json={
        "name": "Hybrid (Hog-Miner)", "attack_style": "hybrid", "troop_composition": {"Hog Rider": 12},
    }).json()["data"]
    b = client.post("/api/v1/battles", headers=auth, json={"strategy_id": strat["id"]}).json()["data"]
    client.post(f"/api/v1/battles/{b['id']}/complete", headers=auth, json={
        "result": "win", "stars": 3, "destruction_percentage": 100.0,
    })

    db = SessionLocal()
    try:
        svc = AutomationService(db)
        assert "refresh_village_upgrades" in svc.list_jobs()
        results = svc.run_all()
        db.commit()
    finally:
        db.close()

    assert results["refresh_village_upgrades"]["upgrades_completed"] >= 1
    assert results["refresh_intelligence_snapshots"]["users_refreshed"] == 1
    assert results["sync_battles_to_memory"]["memories_synced"] == 1
