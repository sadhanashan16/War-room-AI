"""Village progression tracker (manual input + JSON import; screenshot-ready)."""
from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationAppError
from app.database.session import utcnow
from app.models import Building, Hero, Spell, Troop, User, VillageProfile
from app.schemas.village import ResourcesIn, StartUpgradeIn, VillageIn, VillageItemIn

KIND_MODEL = {"building": Building, "troop": Troop, "hero": Hero, "spell": Spell}
KIND_ATTR = {"building": "buildings", "troop": "troops", "hero": "heroes", "spell": "spells"}


def _aware(dt):
    from datetime import timezone

    return dt if dt is None or dt.tzinfo else dt.replace(tzinfo=timezone.utc)


class VillageService:
    def __init__(self, db: Session):
        self.db = db

    def get_optional(self, user_id: int) -> VillageProfile | None:
        return self.db.scalar(select(VillageProfile).where(VillageProfile.user_id == user_id))

    def get(self, user: User) -> VillageProfile:
        v = self.get_optional(user.id)
        if not v:
            raise NotFoundError("Village profile not found; create one via PUT /village or JSON import")
        self.refresh_upgrades(v)
        return v

    def _snapshot(self, v: VillageProfile, reason: str) -> None:
        snap = {
            "at": utcnow().isoformat(), "reason": reason, "town_hall_level": v.town_hall_level,
            "buildings": {b.name: b.level for b in v.buildings},
            "heroes": {h.name: h.level for h in v.heroes},
            "troops": {t.name: t.level for t in v.troops},
            "spells": {s.name: s.level for s in v.spells},
        }
        v.history = [*(v.history or []), snap][-100:]

    def _make_item(self, kind: str, item: VillageItemIn, source: str):
        data = item.model_dump(exclude_none=True)
        if kind != "building":
            data.pop("category", None)
            data.pop("count", None)
        return KIND_MODEL[kind](data_source=source, **data)

    def upsert(self, user: User, data: VillageIn, source: str = "manual") -> VillageProfile:
        v = self.get_optional(user.id)
        if v is None:
            v = VillageProfile(user_id=user.id)
            self.db.add(v)
        v.town_hall_level = data.town_hall_level
        v.builders_total = data.builders_total
        v.builders_available = data.builders_total if data.builders_available is None else data.builders_available
        if v.builders_available > v.builders_total:
            raise ValidationAppError("builders_available cannot exceed builders_total")
        v.gold, v.elixir, v.dark_elixir, v.gems = data.gold, data.elixir, data.dark_elixir, data.gems
        v.goals = data.goals
        v.data_source = source
        for kind, attr in KIND_ATTR.items():
            setattr(v, attr, [self._make_item(kind, i, source) for i in getattr(data, attr + "")])
        self.db.flush()
        self._snapshot(v, f"{source}_update")
        self.db.flush()
        return v

    def import_data(self, user: User, payload: dict, source: str = "json_import") -> VillageProfile:
        """Accept native VillageIn-like JSON, official API shape, or army_levels dict."""
        existing = self.get_optional(user.id)

        def items(key, levels_key=None):
            if isinstance(payload.get(key), list):
                return [VillageItemIn(name=i["name"], level=i.get("level", 1), max_level=i.get("maxLevel") or i.get("max_level"),
                                      category=i.get("category"), count=i.get("count"))
                        for i in payload[key] if i.get("village", "home") == "home"]
            lv = (payload.get("army_levels") or {}).get(levels_key or key, {})
            return [VillageItemIn(name=n, level=l) for n, l in lv.items()]

        data = VillageIn(
            town_hall_level=payload.get("town_hall_level") or payload.get("townHallLevel") or 1,
            builders_total=payload.get("builders_total", existing.builders_total if existing else 5),
            builders_available=payload.get("builders_available"),
            gold=payload.get("gold", existing.gold if existing else 0),
            elixir=payload.get("elixir", existing.elixir if existing else 0),
            dark_elixir=payload.get("dark_elixir", existing.dark_elixir if existing else 0),
            goals=payload.get("goals", existing.goals if existing else []),
            buildings=items("buildings"),
            troops=items("troops"), heroes=items("heroes"), spells=items("spells"),
        )
        return self.upsert(user, data, source=source)

    def update_resources(self, user: User, data: ResourcesIn) -> VillageProfile:
        v = self.get(user)
        for k, val in data.model_dump(exclude_unset=True).items():
            setattr(v, k, val)
        if v.builders_available > v.builders_total:
            raise ValidationAppError("builders_available cannot exceed builders_total")
        self.db.flush()
        return v

    def add_item(self, user: User, kind: str, item: VillageItemIn) -> object:
        v = self.get(user)
        obj = self._make_item(kind, item, "manual")
        getattr(v, KIND_ATTR[kind]).append(obj)
        self.db.flush()
        self._snapshot(v, f"add_{kind}")
        return obj

    def _owned_item(self, user: User, kind: str, item_id: int):
        v = self.get(user)
        obj = self.db.get(KIND_MODEL[kind], item_id)
        if not obj or obj.village_id != v.id:
            raise NotFoundError(f"{kind} {item_id} not found")
        return v, obj

    def update_item(self, user: User, kind: str, item_id: int, item: VillageItemIn):
        v, obj = self._owned_item(user, kind, item_id)
        for k, val in item.model_dump(exclude_none=True).items():
            if hasattr(obj, k):
                setattr(obj, k, val)
        self.db.flush()
        self._snapshot(v, f"update_{kind}")
        return obj

    def delete_item(self, user: User, kind: str, item_id: int) -> None:
        _, obj = self._owned_item(user, kind, item_id)
        self.db.delete(obj)
        self.db.flush()

    def start_upgrade(self, user: User, data: StartUpgradeIn):
        v, obj = self._owned_item(user, data.kind, data.item_id)
        if obj.is_upgrading:
            raise ValidationAppError("Item is already upgrading")
        if data.kind in ("building", "hero") and v.builders_available <= 0:
            raise ValidationAppError("No builders available")
        start = _aware(data.started_at) or utcnow()
        obj.is_upgrading = True
        obj.upgrade_started_at = start
        obj.upgrade_completes_at = start + timedelta(hours=data.duration_hours)
        if data.kind in ("building", "hero"):
            v.builders_available -= 1
        self.db.flush()
        return obj

    def refresh_upgrades(self, v: VillageProfile) -> list[str]:
        """Complete upgrades whose estimated completion time passed."""
        now = utcnow()
        done = []
        for kind, attr in KIND_ATTR.items():
            for obj in getattr(v, attr):
                if obj.is_upgrading and obj.upgrade_completes_at and _aware(obj.upgrade_completes_at) <= now:
                    obj.is_upgrading = False
                    obj.level += 1
                    obj.upgrade_started_at = obj.upgrade_completes_at = None
                    if kind in ("building", "hero"):
                        v.builders_available = min(v.builders_total, v.builders_available + 1)
                    done.append(f"{obj.name} -> {obj.level}")
        if done:
            self._snapshot(v, "upgrades_completed")
            self.db.flush()
        return done

    @staticmethod
    def active_upgrades(v: VillageProfile) -> list[dict]:
        out = []
        now = utcnow()
        for kind, attr in KIND_ATTR.items():
            for obj in getattr(v, attr):
                if obj.is_upgrading:
                    end = _aware(obj.upgrade_completes_at)
                    out.append({"kind": kind, "id": obj.id, "name": obj.name, "from_level": obj.level,
                                "to_level": obj.level + 1, "completes_at": end,
                                "remaining_hours": round(max((end - now).total_seconds(), 0) / 3600, 2) if end else None,
                                "estimate_source": obj.data_source})
        return sorted(out, key=lambda u: u["completes_at"] or now)

    def history(self, user: User) -> list[dict]:
        return self.get(user).history or []
