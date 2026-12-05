def test_health(client):
    assert client.get("/health").json()["data"]["status"] == "ok"


def test_cors_allows_vite_frontend_origin(client):
    r = client.options(
        "/api/v1/auth/login",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_register_login_me(client):
    r = client.post("/api/v1/auth/register", json={"email": "a@x.com", "username": "aa1", "password": "password123"})
    assert r.status_code == 201
    assert "hashed_password" not in r.text
    r = client.post("/api/v1/auth/login", json={"username": "aa1", "password": "password123"})
    assert r.status_code == 200
    token = r.json()["data"]["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["data"]["username"] == "aa1"


def test_duplicate_and_bad_login(client, auth):
    r = client.post("/api/v1/auth/register", json={"email": "alice@example.com", "username": "x2x", "password": "password123"})
    assert r.status_code == 409
    r = client.post("/api/v1/auth/login", json={"username": "alice", "password": "wrongpass1"})
    assert r.status_code == 401
    assert r.json()["success"] is False


def test_weak_password_rejected(client):
    r = client.post("/api/v1/auth/register", json={"email": "w@x.com", "username": "weak", "password": "aaaaaaaa"})
    assert r.status_code == 422


def test_protected_requires_token(client):
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.get("/api/v1/users/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_user_update_and_password(client, auth):
    r = client.patch("/api/v1/users/me", headers=auth, json={"full_name": "Alice A"})
    assert r.json()["data"]["full_name"] == "Alice A"
    r = client.put("/api/v1/users/me/password", headers=auth, json={"current_password": "password123", "new_password": "newpass456"})
    assert r.status_code == 200
    assert client.post("/api/v1/auth/login", json={"username": "alice", "password": "newpass456"}).status_code == 200


def test_player_profile_crud(client, auth, player):
    assert player["town_hall_level"] == 12
    r = client.patch("/api/v1/players/me", headers=auth, json={"town_hall_level": 13})
    assert r.json()["data"]["town_hall_level"] == 13
    r = client.get("/api/v1/players/me/preferences", headers=auth)
    assert r.json()["data"]["preferred_attack_styles"] == ["ground"]
    r = client.post("/api/v1/players/me", headers=auth, json={"town_hall_level": 5})
    assert r.status_code == 409
    r = client.put("/api/v1/players/me/army", headers=auth, json={"troops": {"Barbarian": 5}})
    assert r.json()["data"]["army_levels"]["troops"] == {"Barbarian": 5}


def test_player_isolation(client, auth, auth2, player):
    assert client.get("/api/v1/players/me", headers=auth2).status_code == 404
