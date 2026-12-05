from datetime import datetime, timedelta, timezone


def test_village_progression_and_upgrade_scheduler(client, auth, auth2):
    r = client.put("/api/v1/village", headers=auth, json={
        "town_hall_level": 12,
        "builders_total": 5,
        "builders_available": 5,
        "gold": 8_000_000,
        "elixir": 8_000_000,
        "dark_elixir": 200_000,
        "goals": ["war"],
        "buildings": [
            {"name": "Laboratory", "level": 9, "category": "army"},
            {"name": "Eagle Artillery", "level": 2, "category": "defense"},
            {"name": "Cannon", "level": 14, "category": "defense"},
        ],
        "heroes": [{"name": "Archer Queen", "level": 50, "max_level": 65}],
        "troops": [{"name": "Hog Rider", "level": 8, "max_level": 9}],
        "spells": [{"name": "Rage", "level": 5, "max_level": 6}],
    })
    assert r.status_code == 200, r.text
    v = r.json()["data"]
    assert v["town_hall_level"] == 12
    assert len(v["buildings"]) == 3

    # Start an upgrade -> reduces builders_available
    b_id = v["buildings"][1]["id"]
    up = client.post("/api/v1/village/upgrades/start", headers=auth, json={
        "kind": "building", "item_id": b_id, "duration_hours": 48,
    })
    assert up.status_code == 200 and up.json()["data"]["is_upgrading"] is True
    v2 = client.get("/api/v1/village", headers=auth).json()["data"]
    assert v2["builders_available"] == 4 and len(v2["active_upgrades"]) == 1

    # Generate upgrade priorities
    prios = client.post("/api/v1/upgrades/priorities/generate?limit=5", headers=auth).json()["data"]
    assert len(prios) >= 3
    assert prios[0]["priority"] == 1
    assert prios[0]["data_source"] == "rule_based_estimates"

    # Plan schedule
    sched = client.post("/api/v1/upgrades/schedule/plan", headers=auth, json={"max_items": 4}).json()["data"]
    assert len(sched) >= 3

    # Add overlapping schedule item on the same builder slot -> detects conflict
    b_item = next(s for s in sched if s["builder_slot"] >= 1)
    conflict_item = client.post("/api/v1/upgrades/schedule", headers=auth, json={
        "target_type": "building", "target_name": "Cannon", "builder_slot": b_item["builder_slot"],
        "start_at": b_item["start_at"], "duration_hours": 10, "resource_type": "gold", "resource_cost": 1000,
    }).json()["data"]
    assert conflict_item["conflicts"]

    # Isolation
    assert client.get("/api/v1/village", headers=auth2).status_code == 404
