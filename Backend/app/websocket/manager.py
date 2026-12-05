"""WebSocket connection manager + structured event payloads."""
from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

from fastapi import WebSocket

from app.database.session import utcnow

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self._connections: dict[int, list[WebSocket]] = defaultdict(list)

    async def connect(self, user_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self._connections[user_id].append(ws)

    def disconnect(self, user_id: int, ws: WebSocket) -> None:
        conns = self._connections.get(user_id, [])
        if ws in conns:
            conns.remove(ws)

    async def send_event(self, user_id: int, event_type: str, data: dict[str, Any]) -> None:
        payload = {"event": event_type, "timestamp": utcnow().isoformat(), "data": data}
        dead: list[WebSocket] = []
        for ws in list(self._connections.get(user_id, [])):
            try:
                await ws.send_json(payload)
            except Exception:  # noqa: BLE001
                dead.append(ws)
        for ws in dead:
            self.disconnect(user_id, ws)

    def emit_from_sync(self, user_id: int, event_type: str, data: dict[str, Any]) -> None:
        """Best-effort event emission from synchronous FastAPI threadpool endpoints."""
        if not self._connections.get(user_id):
            return
        try:
            import anyio

            anyio.from_thread.run(self.send_event, user_id, event_type, data)
        except Exception:  # noqa: BLE001
            logger.debug("Skipped sync WS emit (%s) - no active portal", event_type)

    def active_count(self, user_id: int | None = None) -> int:
        if user_id is not None:
            return len(self._connections.get(user_id, []))
        return sum(len(v) for v in self._connections.values())


ws_manager = ConnectionManager()
