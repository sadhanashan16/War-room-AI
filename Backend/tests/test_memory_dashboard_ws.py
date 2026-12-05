def test_memory_crud_search_and_isolation(client, auth, auth2):
    m = client.post("/api/v1/memory", headers=auth, json={
        "memory_type": "strategy",
        "content": "Queen Charge Lalo worked well against ring bases at TH12",
        "tags": ["lalo", "th12"],
        "importance": 0.9,
    }).json()["data"]
    assert m["id"] > 0

    res = client.get("/api/v1/memory/search?q=Lalo", headers=auth).json()["data"]
    assert res["chroma_enabled"] is False
    assert len(res["postgres_matches"]) == 1
    assert client.get(f"/api/v1/memory/{m['id']}", headers=auth2).status_code == 404
    assert client.get("/api/v1/memory/search?q=Lalo", headers=auth2).json()["data"]["postgres_matches"] == []


def test_dashboard_and_websocket(client, auth, player):
    # Create base, run war room, then fetch consolidated dashboard
    base_id = client.post("/api/v1/bases", headers=auth, json={"town_hall_level": 12}).json()["data"]["id"]
    client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id})
    client.post("/api/v1/agents/war-room/run", headers=auth, json={"enemy_base_id": base_id})

    dash = client.get("/api/v1/dashboard/war-room", headers=auth).json()["data"]
    assert dash["player_profile"]["town_hall_level"] == 12
    assert dash["latest_base_analysis"] is not None
    assert dash["agent_execution"]["status"] == "completed"
    assert dash["current_strategy"] is not None
    assert dash["performance_summary"]["total_attacks"] == 0

    token = auth["Authorization"].split(" ", 1)[1]
    with client.websocket_connect(f"/ws/war-room?token={token}") as ws:
        hello = ws.receive_json()
        assert hello["event"] == "connected"
        ws.send_json({"type": "ping"})
        pong = ws.receive_json()
        assert pong["event"] == "pong"
