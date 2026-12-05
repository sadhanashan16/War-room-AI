def test_performance_behavior_and_adaptive_recommendations(client, auth, auth2, player):
    # Create a strategy and complete two battles so analytics & behaviour have real data
    strat = client.post("/api/v1/strategies", headers=auth, json={
        "name": "Pekka Smash", "attack_style": "ground",
        "troop_composition": {"Pekka": 4, "Wizard": 8}, "spells": {"Rage": 3},
    }).json()["data"]

    for _idx, (res, stars, dest, mistakes) in enumerate([
        ("win", 3, 100.0, []),
        ("loss", 1, 58.0, ["late_freeze"]),
    ], start=1):
        b = client.post("/api/v1/battles", headers=auth, json={"strategy_id": strat["id"]}).json()["data"]
        client.post(f"/api/v1/battles/{b['id']}/complete", headers=auth, json={
            "result": res, "stars": stars, "destruction_percentage": dest, "mistakes": mistakes,
        })

    perf = client.get("/api/v1/performance/dashboard?save_snapshot=true", headers=auth).json()["data"]
    assert perf["total_attacks"] == 2
    assert perf["successful_attacks"] == 1
    assert perf["attack_success_rate"] == 50.0
    assert perf["average_destruction_percentage"] == 79.0

    # Other user sees zero attacks
    perf2 = client.get("/api/v1/performance/dashboard", headers=auth2).json()["data"]
    assert perf2["total_attacks"] == 0

    beh = client.post("/api/v1/behavior/analyze", headers=auth).json()["data"]
    assert beh["attacks_analyzed"] == 2
    assert beh["repeated_mistakes"][0]["mistake"] == "late_freeze"

    # Generate personalized recommendations & submit feedback -> updates learned_weights + stores RL experience
    recs = client.post("/api/v1/recommendations/generate", headers=auth, json={"enemy_town_hall": 12, "limit": 3}).json()["data"]
    assert len(recs) >= 1 and recs[0]["confidence_is_estimated"] is True
    rec_id = recs[0]["id"]

    fb = client.post(f"/api/v1/recommendations/{rec_id}/feedback", headers=auth, json={
        "accepted": True, "outcome": "success", "rating": 5, "comment": "Worked well",
    }).json()["data"]
    assert fb["recommendation"]["status"] == "accepted"
    assert fb["rl_experience"]["policy_name"] == "rule_based_fallback"
    assert fb["rl_experience"]["reward"] > 0

    prefs = client.get("/api/v1/players/me/preferences", headers=auth).json()["data"]
    assert prefs["learned_weights"]
