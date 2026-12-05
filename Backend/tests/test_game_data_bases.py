import httpx
import pytest

from app.core.exceptions import ExternalServiceError, NotFoundError, RateLimitedError
from app.integrations.clash_api import ClashApiNotConfigured, ClashOfClansAPI, map_player_payload, normalize_tag
from tests.conftest import sample_png_bytes

PLAYER = {
    "tag": "#2PP", "name": "Chief", "townHallLevel": 13, "expLevel": 200, "trophies": 4000, "warStars": 900,
    "troops": [{"name": "Hog Rider", "level": 11, "village": "home"}, {"name": "Wall Wrecker", "level": 4, "village": "home"},
               {"name": "Raged Barbarian", "level": 10, "village": "builderBase"}],
    "spells": [{"name": "Rage Spell", "level": 6, "village": "home"}],
    "heroes": [{"name": "Archer Queen", "level": 70, "village": "home"}],
}


def _api(handler, retries=1):
    return ClashOfClansAPI(token="t", base_url="https://api.test/v1", transport=httpx.MockTransport(handler),
                           max_retries=retries)


def test_normalize_tag():
    assert normalize_tag("2pp") == "#2PP"
    with pytest.raises(Exception):
        normalize_tag("#abc!")


def test_api_success_and_mapping():
    api = _api(lambda req: httpx.Response(200, json=PLAYER))
    mapped = map_player_payload(api.get_player("#2PP"))
    assert mapped["town_hall_level"] == 13
    assert mapped["army_levels"]["troops"] == {"Hog Rider": 11}
    assert mapped["army_levels"]["siege_machines"] == {"Wall Wrecker": 4}


def test_api_errors():
    with pytest.raises(NotFoundError):
        _api(lambda r: httpx.Response(404)).get_player("#2PP")
    with pytest.raises(RateLimitedError):
        _api(lambda r: httpx.Response(429, headers={"Retry-After": "0"})).get_player("#2PP")
    with pytest.raises(ExternalServiceError):
        _api(lambda r: httpx.Response(403)).get_player("#2PP")
    with pytest.raises(ClashApiNotConfigured):
        ClashOfClansAPI(token="").get_player("#2PP")


def test_api_retry_then_success():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        return httpx.Response(503) if calls["n"] == 1 else httpx.Response(200, json=PLAYER)

    assert _api(handler, retries=2).get_player("#2PP")["name"] == "Chief"
    assert calls["n"] == 2


def test_game_data_endpoints_without_token(client, auth):
    r = client.get("/api/v1/game-data/capabilities", headers=auth)
    assert r.json()["data"]["official_api_configured"] is False
    r = client.get("/api/v1/game-data/players/2PP", headers=auth)
    assert r.status_code == 503 and r.json()["error"]["code"] == "clash_api_not_configured"


def test_json_import(client, auth):
    r = client.post("/api/v1/game-data/import", headers=auth, json={"payload": PLAYER})
    assert r.status_code == 200, r.text
    d = r.json()["data"]
    assert d["source_info"]["source"] == "json_import"
    assert d["applied_village"]["heroes"] == 1
    assert client.get("/api/v1/players/me", headers=auth).json()["data"]["data_source"] == "json_import"


def test_screenshot_upload_validation(client, auth):
    r = client.post("/api/v1/game-data/screenshots", headers=auth,
                    files={"file": ("x.png", sample_png_bytes(), "image/png")})
    assert r.status_code == 201 and r.json()["data"]["extraction_status"] == "not_extracted"
    r = client.post("/api/v1/game-data/screenshots", headers=auth, files={"file": ("x.png", b"not an image", "image/png")})
    assert r.status_code == 422


def test_base_upload_and_mock_analysis(client, auth, auth2):
    r = client.post("/api/v1/bases", headers=auth, json={
        "name": "War #1", "town_hall_level": 12,
        "known_defenses": [{"type": "Eagle Artillery", "level": 4, "x": 0.5, "y": 0.45}],
    })
    assert r.status_code == 201
    base_id = r.json()["data"]["id"]
    r = client.post(f"/api/v1/bases/{base_id}/image", headers=auth,
                    files={"file": ("b.png", sample_png_bytes(), "image/png")})
    assert r.status_code == 200 and r.json()["data"]["image_width"] == 200
    assert client.get(f"/api/v1/bases/{base_id}/image", headers=auth).status_code == 200
    assert client.get(f"/api/v1/bases/{base_id}/image", headers=auth2).status_code == 404

    r = client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id})
    assert r.status_code == 201, r.text
    a = r.json()["data"]
    assert a["status"] == "completed" and a["is_mock"] is True
    assert "MOCK" in a["provenance_notice"]
    assert a["entry_points"] and a["attack_routes"]
    assert a["image_metadata"]["processor"] == "opencv"
    for s in a["structures"]:
        assert 0 <= s["x"] <= 1 and 0 <= s["y"] <= 1
        assert s["source"] in ("mock", "manual")
        assert s["confidence"] is None  # no fabricated confidences
    assert any(s["source"] == "manual" and s["structure_type"] == "Eagle Artillery" for s in a["structures"])
    assert client.get(f"/api/v1/analysis/{a['id']}", headers=auth2).status_code == 404


def test_manual_analysis_provider(client, auth):
    base_id = client.post("/api/v1/bases", headers=auth, json={
        "town_hall_level": 9, "known_defenses": [{"type": "Air Defense", "x": 0.4, "y": 0.4}]}).json()["data"]["id"]
    a = client.post("/api/v1/analysis", headers=auth, json={"enemy_base_id": base_id, "provider": "manual"}).json()["data"]
    assert a["is_mock"] is False and len(a["structures"]) == 1


def test_coordinate_validation(client, auth):
    r = client.post("/api/v1/bases", headers=auth, json={"town_hall_level": 9,
                    "known_defenses": [{"type": "Cannon", "x": 1.5, "y": 0.2}]})
    assert r.status_code == 422
