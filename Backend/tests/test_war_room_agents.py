from app.agents.workflow import build_war_room_graph
from app.integrations.llm.provider import MockLLMProvider


def test_war_room_full_workflow(client, auth, auth2, player):
    base_id = client.post("/api/v1/bases", headers=auth, json={
        "name": "Target TH12", "town_hall_level": 12,
        "known_defenses": [
            {"type": "Eagle Artillery", "level": 3, "x": 0.5, "y": 0.45},
            {"type": "Inferno Tower", "level": 6, "x": 0.4, "y": 0.55},
        ],
    }).json()["data"]["id"]
    analysis_id = client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id}).json()["data"]["id"]

    r = client.post("/api/v1/agents/war-room/run", headers=auth, json={
        "enemy_base_id": base_id, "analysis_id": analysis_id, "user_notes": "Prefer ground",
    })
    assert r.status_code == 201, r.text
    d = r.json()["data"]
    ex = d["execution"]
    strat = d["strategy"]

    assert ex["status"] == "completed"
    assert set(ex["agent_statuses"].keys()) == {
        "scout_agent", "strategist_agent", "critic_agent", "chief_reviewer_agent"
    }
    assert len(ex["messages"]) >= 4
    assert strat["is_final"] is True
    assert strat["confidence_is_estimated"] is True
    assert len(strat["steps"]) >= 4
    assert len(strat["alternatives"]) >= 1
    assert len(strat["explanations"]) == 4

    # Explanations API & isolation
    exps = client.get(f"/api/v1/explanations/strategy/{strat['id']}", headers=auth).json()["data"]
    assert len(exps) == 4
    assert any(e["scope"] == "final" for e in exps)
    assert client.get(f"/api/v1/agents/executions/{ex['id']}", headers=auth2).status_code == 404
    assert client.get(f"/api/v1/strategies/{strat['id']}", headers=auth2).status_code == 404


def test_langgraph_revision_loop_and_retries():
    # Player is TH7 so high-TH strategies trigger Critic revision, and MockLLM fails once to test retry
    llm = MockLLMProvider(fail_times=1)
    graph = build_war_room_graph(llm=llm, max_retries=2)
    out = graph.invoke({
        "enemy_base": {"town_hall_level": 12, "known_defenses": []},
        "analysis": {},
        "player": {"town_hall_level": 7, "army_levels": {"troops": {"Dragon": 2}}},
        "revision_count": 0,
        "max_revisions": 1,
        "agent_statuses": {},
        "messages": [],
        "errors": [],
    })
    assert out["errors"] == []
    assert out["messages"][0]["attempt"] == 2  # retried once after simulated failure
    assert out["chief_output"]["selected_strategy"] is not None
