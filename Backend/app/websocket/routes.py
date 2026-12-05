"""WebSocket endpoint for real-time War Room events."""
from __future__ import annotations

import jwt
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.core.security import decode_access_token
from app.database.session import utcnow
from app.websocket.manager import ws_manager

ws_router = APIRouter()


@ws_router.websocket("/ws/war-room")
async def war_room_ws(websocket: WebSocket, token: str = Query(...)):
    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        await websocket.close(code=4001)
        return

    await ws_manager.connect(user_id, websocket)
    await ws_manager.send_event(user_id, "connected", {"user_id": user_id})
    try:
        while True:
            msg = await websocket.receive_json()
            if msg.get("type") == "ping":
                await websocket.send_json({"event": "pong", "timestamp": utcnow().isoformat(), "data": {}})
            else:
                await ws_manager.send_event(user_id, "echo", {"received": msg})
    except WebSocketDisconnect:
        ws_manager.disconnect(user_id, websocket)
