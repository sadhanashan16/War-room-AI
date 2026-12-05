"""Game-data integration service: official API, coc.py, manual, JSON import, screenshot upload.

Every response carries `source` + `reliability` so consumers know how trustworthy the data is.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import ValidationAppError
from app.database.session import utcnow
from app.integrations.clash_api import ClashOfClansAPI, CocPyClient, map_player_payload
from app.integrations.storage import get_storage, validate_image
from app.models import User
from app.schemas.user import PlayerProfileCreate, PlayerProfileUpdate
from app.services.user_service import PlayerService

RELIABILITY = {
    "official_api": "high - authoritative data from Supercell's official API (limited scope)",
    "coc_py": "high - official API accessed through coc.py",
    "json_import": "medium - player-supplied export, not verified against official API",
    "manual": "medium - manually entered by the player",
    "screenshot": "low - image stored; values require extraction/verification",
}

UNAVAILABLE_FROM_OFFICIAL_API = [
    "Enemy base layouts / screenshots",
    "Live attack frames or battle telemetry",
    "Complete building levels and active upgrade timers",
    "Builder availability and exact resource balances",
]


def source_info(source: str, notes: list[str] | None = None) -> dict:
    return {"source": source, "reliability": RELIABILITY.get(source, "unknown"),
            "fetched_at": utcnow(), "notes": notes or []}


class GameDataService:
    def __init__(self, db: Session, api: ClashOfClansAPI | None = None):
        self.db = db
        self.api = api or ClashOfClansAPI()

    def capabilities(self) -> dict:
        return {
            "official_api_configured": self.api.configured,
            "coc_py_installed": CocPyClient.available(),
            "supported_sources": list(RELIABILITY.keys()),
            "official_api_endpoints_used": ["/players/{tag}", "/clans/{tag}", "/clans/{tag}/currentwar",
                                            "/locations", "/leagues"],
            "not_available_from_official_api": UNAVAILABLE_FROM_OFFICIAL_API,
            "fallbacks": "Use manual input (/players, /village), JSON import (/game-data/import) or "
                         "screenshot upload (/bases, /game-data/screenshots).",
        }

    def lookup_player(self, tag: str) -> dict:
        raw = self.api.get_player(tag)
        return {"data": map_player_payload(raw), "raw": raw, "source_info": source_info("official_api")}

    def lookup_clan(self, tag: str) -> dict:
        raw = self.api.get_clan(tag)
        keep = {k: raw.get(k) for k in ("tag", "name", "clanLevel", "members", "warWins", "warLosses",
                                         "warWinStreak", "isWarLogPublic", "clanPoints", "description")}
        return {"data": keep, "source_info": source_info("official_api")}

    def current_war(self, clan_tag: str) -> dict:
        raw = self.api.get_current_war(clan_tag)
        return {"data": raw, "source_info": source_info(
            "official_api", ["War data contains member/attack summaries only; no base layouts."])}

    def sync_profile(self, user: User, tag: str) -> dict:
        mapped = self.lookup_player(tag)["data"]
        svc = PlayerService(self.db)
        profile = svc.get_optional(user.id)
        if profile is None:
            profile = svc.create(user, PlayerProfileCreate(**mapped), data_source="official_api")
        else:
            profile = svc.update(user, PlayerProfileUpdate(**mapped))
            profile.data_source = "official_api"
        return {"profile_id": profile.id, "applied": mapped, "source_info": source_info("official_api")}

    def import_json(self, user: User, payload: dict, apply_profile: bool = True, apply_village: bool = True) -> dict:
        if not isinstance(payload, dict) or not payload:
            raise ValidationAppError("JSON payload must be a non-empty object")
        # Accept either the official API shape (townHallLevel...) or our native shape.
        if "townHallLevel" in payload:
            mapped = map_player_payload(payload)
        else:
            mapped = {k: payload[k] for k in ("player_tag", "player_name", "town_hall_level", "experience_level",
                                              "trophies", "war_stars", "clan_tag", "army_levels") if k in payload}
        if "town_hall_level" not in mapped:
            raise ValidationAppError("Payload must include town_hall_level (or townHallLevel)")
        result: dict = {"source_info": source_info("json_import"), "applied_profile": None, "applied_village": None}
        if apply_profile:
            svc = PlayerService(self.db)
            profile = svc.get_optional(user.id)
            if profile is None:
                profile = svc.create(user, PlayerProfileCreate(**mapped), data_source="json_import")
            else:
                svc.update(user, PlayerProfileUpdate(**mapped))
                profile.data_source = "json_import"
            result["applied_profile"] = mapped
        if apply_village:
            from app.services.village_service import VillageService

            village_payload = {**payload, "town_hall_level": mapped["town_hall_level"],
                               "army_levels": mapped.get("army_levels", {})}
            v = VillageService(self.db).import_data(user, village_payload, source="json_import")
            result["applied_village"] = {"village_id": v.id, "buildings": len(v.buildings),
                                         "troops": len(v.troops), "heroes": len(v.heroes), "spells": len(v.spells)}
        return result

    def store_screenshot(self, user: User, data: bytes, content_type: str | None, purpose: str) -> dict:
        real_type = validate_image(data, content_type)
        ref = get_storage().save(data, user.id, real_type)
        return {
            "storage_ref": ref, "purpose": purpose, "content_type": real_type,
            "extraction_status": "not_extracted",
            "source_info": source_info("screenshot", [
                "Screenshot stored. Automatic value extraction requires a connected vision model; "
                "please confirm values manually or via JSON import."]),
        }
