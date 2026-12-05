"""Security hardening: JWT validation, brute-force lockout, headers, config guards, safe model loading."""
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings, settings
from app.core.exceptions import TooManyRequestsError, ValidationAppError
from app.core.rate_limit import LoginRateLimiter
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.integrations.storage.local import LocalStorage, sniff_image_type, validate_image

STRONG_SECRET = "x" * 48


# ---- JWT -----------------------------------------------------------------
def test_token_roundtrip_has_standard_claims():
    payload = decode_access_token(create_access_token(7))
    assert payload["sub"] == "7"
    assert payload["iss"] == settings.JWT_ISSUER
    assert payload["type"] == "access"
    assert payload["jti"]


def test_tokens_are_unique():
    assert create_access_token(1) != create_access_token(1)


def test_token_with_wrong_issuer_rejected():
    bad = jwt.encode(
        {"sub": "1", "iss": "evil", "type": "access", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM,
    )
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(bad)


def test_token_with_wrong_type_rejected():
    bad = jwt.encode(
        {"sub": "1", "iss": settings.JWT_ISSUER, "type": "refresh",
         "exp": datetime.now(UTC) + timedelta(minutes=5)},
        settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM,
    )
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(bad)


def test_expired_and_tampered_tokens_rejected():
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(create_access_token(1, expires_minutes=-5))
    token = create_access_token(1)
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(token[:-2] + ("aa" if not token.endswith("aa") else "bb"))


def test_unsigned_alg_none_token_rejected():
    forged = jwt.encode({"sub": "1", "iss": settings.JWT_ISSUER, "type": "access"}, key=None, algorithm="none")
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(forged)


def test_protected_route_rejects_bad_tokens(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer nonsense"}).status_code == 401


# ---- passwords -----------------------------------------------------------
def test_password_hash_is_salted_and_verifies():
    h1, h2 = hash_password("password123"), hash_password("password123")
    assert h1 != h2 and "password123" not in h1
    assert verify_password("password123", h1)
    assert not verify_password("wrong-pass1", h1)
    assert not verify_password("password123", "not-a-hash")


@pytest.mark.parametrize("pw", ["short1", "allletters", "12345678"])
def test_weak_passwords_rejected(client, pw):
    r = client.post("/api/v1/auth/register", json={"email": "w@example.com", "username": "weakling", "password": pw})
    assert r.status_code == 422


def test_register_never_returns_password_hash(client):
    r = client.post("/api/v1/auth/register", json={"email": "a@example.com", "username": "alice", "password": "password123"})
    assert r.status_code == 201
    assert "hashed_password" not in r.text and "password123" not in r.text


# ---- brute-force protection ---------------------------------------------
def test_login_lockout_after_repeated_failures(client):
    client.post("/api/v1/auth/register", json={"email": "b@example.com", "username": "bob", "password": "password123"})
    for _ in range(settings.LOGIN_MAX_ATTEMPTS):
        assert client.post("/api/v1/auth/login", json={"username": "bob", "password": "badpass123"}).status_code == 401
    locked = client.post("/api/v1/auth/login", json={"username": "bob", "password": "password123"})
    assert locked.status_code == 429


def test_successful_login_resets_failure_counter(client):
    client.post("/api/v1/auth/register", json={"email": "c@example.com", "username": "carol", "password": "password123"})
    for _ in range(settings.LOGIN_MAX_ATTEMPTS - 1):
        client.post("/api/v1/auth/login", json={"username": "carol", "password": "badpass123"})
    assert client.post("/api/v1/auth/login", json={"username": "carol", "password": "password123"}).status_code == 200
    assert client.post("/api/v1/auth/login", json={"username": "carol", "password": "badpass123"}).status_code == 401


def test_unknown_user_and_wrong_password_look_identical(client):
    client.post("/api/v1/auth/register", json={"email": "d@example.com", "username": "dave", "password": "password123"})
    a = client.post("/api/v1/auth/login", json={"username": "dave", "password": "badpass123"})
    b = client.post("/api/v1/auth/login", json={"username": "ghost", "password": "badpass123"})
    assert a.status_code == b.status_code == 401
    assert a.json()["error"]["message"] == b.json()["error"]["message"]


def test_rate_limiter_unit_window_and_lockout(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr("app.core.rate_limit.time.monotonic", lambda: now[0])
    rl = LoginRateLimiter(max_attempts=2, window_seconds=60, lockout_seconds=30)
    rl.record_failure("k")
    rl.check("k")  # one failure: still allowed
    rl.record_failure("k")
    with pytest.raises(TooManyRequestsError) as exc:
        rl.check("k")
    assert exc.value.details["retry_after_seconds"] >= 1
    now[0] += 31
    rl.check("k")  # lockout expired
    rl.record_failure("other")
    now[0] += 61
    rl.record_failure("other")  # old failure fell out of the window
    rl.check("other")


# ---- headers / CORS ------------------------------------------------------
def test_security_headers_present(client):
    r = client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert r.headers["referrer-policy"]


def test_docs_not_blocked_by_csp(client):
    assert "content-security-policy" not in client.get("/docs").headers


def test_cors_rejects_unknown_origin(client):
    r = client.options(
        "/api/v1/auth/login",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in r.headers


# ---- config guards -------------------------------------------------------
def test_production_rejects_default_secret():
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production")


def test_production_rejects_short_secret_and_debug():
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY="short")
    with pytest.raises(ValidationError):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY=STRONG_SECRET, DEBUG=True)


def test_production_accepts_strong_secret():
    s = Settings(ENVIRONMENT="production", JWT_SECRET_KEY=STRONG_SECRET)
    assert s.is_production


# ---- uploads / storage ---------------------------------------------------
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def test_image_validation_checks_magic_bytes_and_size(monkeypatch):
    assert validate_image(PNG, "image/png") == "image/png"
    with pytest.raises(ValidationAppError):
        validate_image(b"<script>alert(1)</script>", "image/png")
    with pytest.raises(ValidationAppError):
        validate_image(b"", "image/png")
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 0)
    with pytest.raises(ValidationAppError):
        validate_image(PNG, "image/png")


def test_sniff_rejects_fake_webp():
    assert sniff_image_type(b"RIFF\x00\x00\x00\x00AVI ") is None
    assert sniff_image_type(b"RIFF\x00\x00\x00\x00WEBP") == "image/webp"


def test_storage_blocks_path_traversal(tmp_path):
    store = LocalStorage(str(tmp_path))
    for ref in ("../secret.txt", "user_1/../../etc/passwd", "/etc/passwd"):
        with pytest.raises(ValidationAppError):
            store.load(ref)
    ref = store.save(PNG, 3, "image/png")
    assert store.load(ref) == PNG
    store.delete(ref)
    assert store.local_path(ref) is None


# ---- model integrity -----------------------------------------------------
def test_tampered_model_is_not_unpickled(tmp_path, caplog):
    from app.integrations.vision import ocr_trainer

    model = tmp_path / "m.pkl"
    model.write_bytes(b"not a real pickle")
    ocr_trainer._checksum_path(model).write_text("0" * 64)
    assert ocr_trainer._load_verified_model(model) is None
    assert ocr_trainer._load_verified_model(tmp_path / "missing.pkl") is None


def test_shipped_model_matches_checksum():
    from app.integrations.vision import ocr_trainer

    assert ocr_trainer._load_verified_model(ocr_trainer.MODEL_PATH) is not None


# ---- websocket auth ------------------------------------------------------
def test_websocket_rejects_invalid_token(client):
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws/war-room?token=garbage"):
            pass
    assert exc.value.code == 4001


def test_websocket_accepts_valid_token_and_pongs(client):
    with client.websocket_connect(f"/ws/war-room?token={create_access_token(1)}") as ws:
        assert ws.receive_json()["event"] == "connected"
        ws.send_json({"type": "ping"})
        assert ws.receive_json()["event"] == "pong"


# ---- automation: unknown job is a clean 404, not an AssertionError ---------
def test_unknown_automation_job_returns_404(client, auth):
    r = client.patch("/api/v1/automation/jobs/not_a_job", headers=auth, json={"enabled": True})
    assert r.status_code == 404
