def _setup_strategy(client, auth):
    base_id = client.post("/api/v1/bases", headers=auth, json={
        "name": "Target", "town_hall_level": 12,
        "known_defenses": [{"type": "Eagle Artillery", "x": 0.5, "y": 0.5}],
    }).json()["data"]["id"]
    client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id})
    res = client.post("/api/v1/agents/war-room/run", headers=auth, json={"enemy_base_id": base_id}).json()["data"]
    return base_id, res["strategy"]


def test_blueprints_and_export(client, auth, auth2, player):
    _, strat = _setup_strategy(client, auth)
    bp = client.post("/api/v1/blueprints", headers=auth, json={"strategy_id": strat["id"]}).json()["data"]
    assert bp["annotations"]
    for a in bp["annotations"]:
        for pt in a["points"]:
            assert 0 <= pt["x"] <= 1 and 0 <= pt["y"] <= 1

    ann = client.post(f"/api/v1/blueprints/{bp['id']}/annotations", headers=auth, json={
        "annotation_type": "label", "label": "Watch CC", "points": [{"x": 0.5, "y": 0.4}],
    }).json()["data"]
    exp = client.get(f"/api/v1/blueprints/{bp['id']}/export", headers=auth).json()["data"]
    assert exp["coordinate_system"] == "normalized_0_to_1"
    assert any(a["id"] == ann["id"] for a in exp["annotations"])
    assert client.get(f"/api/v1/blueprints/{bp['id']}", headers=auth2).status_code == 404


def test_battle_steps_companion_and_history(client, auth, auth2, player):
    base_id, strat = _setup_strategy(client, auth)
    battle = client.post("/api/v1/battles", headers=auth, json={
        "strategy_id": strat["id"], "enemy_base_id": base_id, "start_immediately": True,
    }).json()["data"]
    assert battle["status"] == "in_progress" and len(battle["progress"]) == len(strat["steps"])

    # Companion notification created for Step 1
    notifs = client.get(f"/api/v1/companion/notifications?battle_id={battle['id']}&unread_only=true",
                        headers=auth).json()["data"]
    assert len(notifs) >= 1

    # Complete step 1 and check next action + progress
    b2 = client.post(f"/api/v1/attack-steps/battles/{battle['id']}/steps/1/complete", headers=auth).json()["data"]
    assert b2["progress_percentage"] > 0 and b2["current_step"] == 2
    nxt = client.get(f"/api/v1/attack-steps/battles/{battle['id']}/next", headers=auth).json()["data"]
    assert nxt["current_step"] == 2 and nxt["next_step"]["step_number"] == 2

    # Report unexpected event -> generates warning notification
    client.post(f"/api/v1/progress/{battle['id']}/events", headers=auth, json={
        "event_type": "cc_troops_emerged", "description": "Electro Dragon came out of CC", "step_number": 2,
    })
    notifs2 = client.get(f"/api/v1/companion/notifications?battle_id={battle['id']}", headers=auth).json()["data"]
    assert any(n["category"] == "warning" for n in notifs2)

    # Complete battle -> recorded in attack_history
    done = client.post(f"/api/v1/battles/{battle['id']}/complete", headers=auth, json={
        "result": "win", "stars": 3, "destruction_percentage": 100.0,
        "player_feedback": "Clean funnel", "feedback_rating": 5, "mistakes": ["late_freeze"],
    }).json()["data"]
    assert done["status"] == "completed" and done["stars"] == 3

    hist = client.get("/api/v1/history?result=win", headers=auth).json()["data"]
    assert len(hist) == 1 and hist[0]["strategy_name"] == strat["name"]
    assert client.get(f"/api/v1/battles/{battle['id']}", headers=auth2).status_code == 404
