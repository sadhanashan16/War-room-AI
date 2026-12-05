"""Test fixtures: isolated in-memory SQLite DB and authenticated clients."""
import os
import tempfile

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp(prefix="warroom_uploads_")
os.environ["CHROMA_ENABLED"] = "false"
os.environ["COC_API_TOKEN"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import models as _models  # noqa: E402,F401
from app.database.session import Base, engine  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402


@pytest.fixture(autouse=True)
def _db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    from app.core.rate_limit import login_limiter

    login_limiter.clear_all()
    yield
    login_limiter.clear_all()


@pytest.fixture
def client():
    with TestClient(fastapi_app) as c:
        yield c


def _register(client, name: str) -> dict:
    r = client.post("/api/v1/auth/register", json={
        "email": f"{name}@example.com", "username": name, "password": "password123",
    })
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['data']['access_token']}"}


@pytest.fixture
def auth(client):
    return _register(client, "alice")


@pytest.fixture
def auth2(client):
    return _register(client, "bob")


@pytest.fixture
def player(client, auth):
    r = client.post("/api/v1/players/me", headers=auth, json={
        "player_name": "Alice", "town_hall_level": 12,
        "army_levels": {
            "troops": {"Hog Rider": 10, "Balloon": 8, "Lava Hound": 4, "Miner": 7, "Pekka": 8, "Wizard": 9},
            "spells": {"Rage": 6, "Heal": 7, "Freeze": 6, "Haste": 4},
            "heroes": {"Barbarian King": 60, "Archer Queen": 60, "Grand Warden": 35},
        },
    })
    assert r.status_code == 201, r.text
    client.put("/api/v1/players/me/preferences", headers=auth, json={
        "preferred_attack_styles": ["ground"], "preferred_troops": ["Hog Rider"],
    })
    return r.json()["data"]


def sample_png_bytes(w: int = 200, h: int = 160) -> bytes:
    import cv2
    import numpy as np

    img = np.zeros((h, w, 3), dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (160, 120), (0, 200, 0), -1)
    cv2.circle(img, (100, 80), 20, (0, 0, 255), -1)
    ok, buf = cv2.imencode(".png", img)
    assert ok
    return buf.tobytes()
