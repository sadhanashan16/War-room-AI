"""Official Clash of Clans REST API adapter.

Only documented endpoints of https://developer.clashofclans.com are used:
  GET /players/{playerTag}
  GET /clans/{clanTag}
  GET /clans/{clanTag}/currentwar
  GET /locations
  GET /leagues
The official API does NOT expose enemy base layouts/screenshots, live attack frames or
full village upgrade state; those must come from manual input, JSON import or screenshots.
"""
from __future__ import annotations

import logging
import time
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceError, NotFoundError, RateLimitedError, ValidationAppError

logger = logging.getLogger(__name__)


class ClashApiNotConfigured(ValidationAppError):
    code = "clash_api_not_configured"
    status_code = 503


def normalize_tag(tag: str) -> str:
    tag = tag.strip().upper().replace("O", "0")
    if not tag.startswith("#"):
        tag = "#" + tag
    if len(tag) < 4 or not all(c in "#0289PYLQGRJCUV" for c in tag):
        raise ValidationAppError(f"Invalid Clash of Clans tag: {tag}")
    return tag


class ClashOfClansAPI:
    """Thin, testable REST client with retry + rate-limit handling."""

    source = "official_api"

    def __init__(self, token: str | None = None, base_url: str | None = None,
                 transport: httpx.BaseTransport | None = None, max_retries: int | None = None):
        self.token = token if token is not None else settings.COC_API_TOKEN
        self.base_url = (base_url or settings.COC_API_BASE_URL).rstrip("/")
        self.max_retries = settings.COC_API_MAX_RETRIES if max_retries is None else max_retries
        self._transport = transport

    @property
    def configured(self) -> bool:
        return bool(self.token)

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base_url, timeout=settings.COC_API_TIMEOUT, transport=self._transport,
            headers={"Authorization": f"Bearer {self.token}", "Accept": "application/json"},
        )

    def _get(self, path: str) -> dict[str, Any]:
        if not self.configured:
            raise ClashApiNotConfigured(
                "Official Clash of Clans API token is not configured. Use manual input or JSON import instead."
            )
        attempt = 0
        with self._client() as client:
            while True:
                attempt += 1
                try:
                    resp = client.get(path)
                except httpx.HTTPError as exc:
                    if attempt <= self.max_retries:
                        time.sleep(0.2 * attempt)
                        continue
                    raise ExternalServiceError("Clash of Clans API unreachable") from exc
                if resp.status_code == 200:
                    return resp.json()
                if resp.status_code == 404:
                    raise NotFoundError("Resource not found in official Clash of Clans API")
                if resp.status_code == 429:
                    if attempt <= self.max_retries:
                        retry_after = float(resp.headers.get("Retry-After", 0.5 * attempt))
                        time.sleep(min(retry_after, 2.0))
                        continue
                    raise RateLimitedError("Clash of Clans API rate limit reached; try again later")
                if resp.status_code == 403:
                    raise ExternalServiceError("Clash of Clans API rejected the token (check IP whitelist)")
                if resp.status_code >= 500 and attempt <= self.max_retries:
                    time.sleep(0.2 * attempt)
                    continue
                raise ExternalServiceError(f"Clash of Clans API error ({resp.status_code})")

    def get_player(self, tag: str) -> dict:
        return self._get(f"/players/{quote(normalize_tag(tag))}")

    def get_clan(self, tag: str) -> dict:
        return self._get(f"/clans/{quote(normalize_tag(tag))}")

    def get_current_war(self, clan_tag: str) -> dict:
        return self._get(f"/clans/{quote(normalize_tag(clan_tag))}/currentwar")

    def get_locations(self) -> dict:
        return self._get("/locations")

    def get_leagues(self) -> dict:
        return self._get("/leagues")


def map_player_payload(payload: dict) -> dict:
    """Map official /players response into our PlayerProfile + army level fields."""

    def levels(items):
        return {i["name"]: i.get("level", 1) for i in items or [] if i.get("village", "home") == "home"}

    troops = payload.get("troops", [])
    sieges = {t["name"]: t["level"] for t in troops if "Siege" in t.get("name", "") or t.get("name") in
              {"Wall Wrecker", "Battle Blimp", "Stone Slammer", "Log Launcher", "Flame Flinger", "Battle Drill"}}
    return {
        "player_tag": payload.get("tag"),
        "player_name": payload.get("name"),
        "town_hall_level": payload.get("townHallLevel", 1),
        "experience_level": payload.get("expLevel"),
        "trophies": payload.get("trophies"),
        "war_stars": payload.get("warStars"),
        "clan_tag": (payload.get("clan") or {}).get("tag"),
        "army_levels": {
            "troops": {k: v for k, v in levels(troops).items() if k not in sieges},
            "spells": levels(payload.get("spells")),
            "heroes": levels(payload.get("heroes")),
            "siege_machines": sieges,
        },
    }


class CocPyClient:
    """Optional adapter around the community `coc.py` library (async). Used only if installed."""

    source = "coc_py"

    @staticmethod
    def available() -> bool:
        try:
            import coc  # noqa: F401
            return True
        except ImportError:
            return False

    async def get_player(self, tag: str, email: str, password: str) -> dict:  # pragma: no cover - optional
        import coc

        client = coc.Client()
        await client.login(email, password)
        try:
            p = await client.get_player(normalize_tag(tag))
            return {"tag": p.tag, "name": p.name, "townHallLevel": p.town_hall, "expLevel": p.exp_level,
                    "trophies": p.trophies, "warStars": p.war_stars,
                    "troops": [{"name": t.name, "level": t.level} for t in p.home_troops],
                    "spells": [{"name": s.name, "level": s.level} for s in p.spells],
                    "heroes": [{"name": h.name, "level": h.level} for h in p.heroes]}
        finally:
            await client.close()
