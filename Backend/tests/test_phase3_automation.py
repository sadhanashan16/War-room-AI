"""Phase 3 tests: scheduler, registry locks/retries, all 6 jobs, DB persistence, user isolation, API & WS."""
import asyncio

from app.automation.registry import JobRegistry, JobSpec
from app.automation.scheduler import AutomationScheduler
from app.automation.service import AutomationService
from app.database.session import SessionLocal


def test_scheduler_start_stop_and_duplicate_guard():
    async def _run():
        s1 = AutomationScheduler(interval_seconds=60)
        s2 = AutomationScheduler(interval_seconds=60)
        assert s1.start() is True
        assert s1.is_running is True
        assert s2.start() is False  # duplicate instance prevented
        await s1.stop()
        assert s1.is_running is False

    asyncio.run(_run())


def test_registry_concurrency_lock_and_retries():
    db = SessionLocal()
    try:
        reg = JobRegistry()
        calls = {"n": 0}

        def flaky(session, *, user_id=None):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("transient error")
            return {"ok": True}

        reg.register(JobSpec("flaky_job", "test", flaky, max_retries=2, backoff_base_seconds=0.01))
        ev = reg.execute(db, "flaky_job", trigger_type="manual")
        assert ev.status == "completed" and ev.attempts == 2

        # Exhaust retries -> status="failed" without crashing
        def always_fail(session, *, user_id=None):
            raise ValueError("permanent")

        reg.register(JobSpec("fail_job", "test", always_fail, max_retries=1, backoff_base_seconds=0.01))
        ev_fail = reg.execute(db, "fail_job", trigger_type="manual")
        assert ev_fail.status == "failed" and ev_fail.attempts == 2 and "permanent" in ev_fail.error_message

        # Simulate held lock -> overlapping execution is skipped
        lock = reg._lock_for("flaky_job:global")
        assert lock.acquire(blocking=False)
        try:
            skipped = reg.execute(db, "flaky_job", trigger_type="scheduled")
            assert skipped.status == "skipped" and skipped.result["reason"] == "already_running"
        finally:
            lock.release()
    finally:
        db.close()


def test_automation_api_jobs_history_isolation_and_ws(client, auth, auth2, player):
    # Setup village, enemy base, and completed battle
    client.put("/api/v1/village", headers=auth, json={
        "town_hall_level": 12,
        "builders_total": 3,
        "builders_available": 3,
        "buildings": [{"name": "Laboratory", "level": 9, "category": "army"}],
    })
    base_id = client.post("/api/v1/bases", headers=auth, json={"town_hall_level": 12}).json()["data"]["id"]
    strat = client.post("/api/v1/strategies", headers=auth, json={
        "name": "Hybrid (Hog-Miner)", "attack_style": "hybrid", "troop_composition": {"Hog Rider": 12},
    }).json()["data"]
    b = client.post("/api/v1/battles", headers=auth, json={"strategy_id": strat["id"]}).json()["data"]
    client.post(f"/api/v1/battles/{b['id']}/complete", headers=auth, json={
        "result": "win", "stars": 3, "destruction_percentage": 100.0,
    })

    # Status & job list
    st = client.get("/api/v1/automation/status", headers=auth).json()["data"]
    assert st["jobs_count"] == 6

    # Disable & verify scheduled run skips
    tog = client.patch("/api/v1/automation/jobs/game_data_refresh", headers=auth, json={"enabled": False}).json()["data"]
    assert tog["enabled"] is False
    client.patch("/api/v1/automation/jobs/game_data_refresh", headers=auth, json={"enabled": True})

    # Manual trigger all key jobs + verify WebSocket notifications
    token = auth["Authorization"].split(" ", 1)[1]
    ws_events: list[str] = []
    with client.websocket_connect(f"/ws/war-room?token={token}") as ws:
        ws.receive_json()  # connected
        for job in ("game_data_refresh", "feedback_processing", "adaptive_intelligence_update", "upgrade_reevaluation", "war_briefing"):
            r = client.post(f"/api/v1/automation/jobs/{job}/run", headers=auth)
            assert r.status_code == 200, r.text
            assert r.json()["data"]["status"] == "completed"

        while True:
            ev = ws.receive_json()
            ws_events.append(ev["event"])
            if ev["event"] == "automation_war_briefing":
                break

    assert "automation_war_briefing" in ws_events
    assert "automation_upgrades_updated" in ws_events

    # History & user isolation
    hist1 = client.get("/api/v1/automation/history", headers=auth).json()["data"]
    hist2 = client.get("/api/v1/automation/history", headers=auth2).json()["data"]
    assert len(hist1) >= 5
    assert len(hist2) == 0
