"""Phase 2 tests: multi-agent debate, structured communication, conflict resolution, WS events, failure handling."""
from unittest.mock import patch

from app.integrations.llm.provider import MockLLMProvider
from app.orchestration.debate import should_revise
from app.orchestration.workflow import build_war_room_graph
from app.schemas.strategy import WarRoomRunIn
from app.services.war_room_service import WarRoomService


def test_complete_debate_structured_messages_and_persistence(client, auth, player):
    base_id = client.post("/api/v1/bases", headers=auth, json={
        "name": "Phase2 Target", "town_hall_level": 12,
        "known_defenses": [{"type": "Eagle Artillery", "x": 0.5, "y": 0.5}],
    }).json()["data"]["id"]
    client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id})

    r = client.post("/api/v1/agents/war-room/run", headers=auth, json={"enemy_base_id": base_id})
    assert r.status_code == 201, r.text
    ex = r.json()["data"]["execution"]
    strat = r.json()["data"]["strategy"]

    assert ex["final_state"]["user_approval_status"] == "pending_user_approval"
    assert strat["status"] == "proposed"  # never auto-accepted without user approval
    assert ex["final_state"]["alternatives_rejected"]

    # Every persisted AgentMessage has StructuredAgentMessage metadata
    for m in ex["messages"]:
        st = m["payload"].get("structured")
        assert st is not None
        assert st["session_id"] == ex["id"]
        assert st["sender_agent"] == m["agent_name"]
        assert "supporting_evidence" in st and "identified_risks" in st and "response_required" in st


def test_max_two_revision_rounds_and_user_review_flag():
    assert should_revise({"needs_revision": True, "revision_count": 1, "max_revisions": 5}) == "revise"
    assert should_revise({"needs_revision": True, "revision_count": 2, "max_revisions": 5}) == "revise"
    assert should_revise({"needs_revision": True, "revision_count": 3, "max_revisions": 5}) == "approve"

    # TH4 player cannot satisfy TH7+ archetypes -> Critic flags hard violation, max 2 revisions enforced, requires_user_review=True
    graph = build_war_room_graph(llm=MockLLMProvider(), max_retries=1)
    out = graph.invoke({
        "execution_id": 99,
        "enemy_base": {"town_hall_level": 12, "known_defenses": []},
        "analysis": {},
        "player": {"town_hall_level": 4, "army_levels": {}},
        "revision_count": 0,
        "max_revisions": 2,
        "agent_statuses": {},
        "messages": [],
        "errors": [],
    })
    assert out["revision_count"] <= 2
    assert out["conflict_resolution"]["hard_constraints_passed"] is False
    assert out["chief_output"]["requires_user_review"] is True


def test_websocket_live_events_during_war_room(client, auth, player):
    base_id = client.post("/api/v1/bases", headers=auth, json={"town_hall_level": 12}).json()["data"]["id"]
    token = auth["Authorization"].split(" ", 1)[1]
    events: list[str] = []

    with client.websocket_connect(f"/ws/war-room?token={token}") as ws:
        hello = ws.receive_json()
        assert hello["event"] == "connected"

        r = client.post("/api/v1/agents/war-room/run", headers=auth, json={"enemy_base_id": base_id})
        assert r.status_code == 201

        while True:
            msg = ws.receive_json()
            events.append(msg["event"])
            if msg["event"] == "final_recommendation_generated":
                break

    assert "agent_started" in events
    assert "analysis_completed" in events
    assert "strategy_proposed" in events
    assert "verification_completed" in events
    assert "final_recommendation_generated" in events


def test_websocket_emits_strategy_revised_on_revision_cycle(client, auth):
    # TH4 player triggers Critic hard-constraint revision -> Strategist runs multiple times -> emits strategy_revised
    client.post("/api/v1/players/me", headers=auth, json={"player_name": "LowTH", "town_hall_level": 4})
    base_id = client.post("/api/v1/bases", headers=auth, json={"town_hall_level": 12}).json()["data"]["id"]
    token = auth["Authorization"].split(" ", 1)[1]
    events: list[tuple[str, dict]] = []

    with client.websocket_connect(f"/ws/war-room?token={token}") as ws:
        ws.receive_json()  # connected
        r = client.post("/api/v1/agents/war-room/run", headers=auth, json={"enemy_base_id": base_id, "max_revisions": 1})
        assert r.status_code == 201

        while True:
            msg = ws.receive_json()
            events.append((msg["event"], msg["data"]))
            if msg["event"] == "final_recommendation_generated":
                break

    names = [e[0] for e in events]
    assert "strategy_proposed" in names
    assert "strategy_revised" in names
    revised_payload = next(d for ev, d in events if ev == "strategy_revised")
    assert revised_payload["revision_round"] == 1


def test_agent_unavailable_failure_handling():
    with patch("app.orchestration.workflow.run_critic", side_effect=RuntimeError("Critic service offline")):
        graph = build_war_room_graph(llm=MockLLMProvider(), max_retries=0)
        out = graph.invoke({
            "execution_id": 100,
            "enemy_base": {"town_hall_level": 12, "known_defenses": []},
            "analysis": {},
            "player": {"town_hall_level": 12, "army_levels": {}},
            "revision_count": 0,
            "max_revisions": 2,
            "agent_statuses": {},
            "messages": [],
            "errors": [],
        })
    assert out["agent_statuses"]["critic_agent"] == "failed"
    assert any("Critic service offline" in e for e in out["errors"])
    assert out["chief_output"]["selected_strategy"] is not None
