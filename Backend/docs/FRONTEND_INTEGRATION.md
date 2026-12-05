# Frontend Integration Guide (React / Next.js)

## 1. Base URL & CORS
- REST base: `http://localhost:8000/api/v1`
- WebSocket: `ws://localhost:8000/ws/war-room?token=<JWT>`
- Configure `CORS_ORIGINS` in `.env` (comma-separated, e.g. `http://localhost:3000`).

## 2. Response Envelope
All REST endpoints return a consistent JSON envelope:
```json
{
  "success": true,
  "data": { ... },
  "meta": { "pagination": { "page": 1, "page_size": 20, "total": 42, "pages": 3 } }
}
```
Errors return:
```json
{
  "success": false,
  "error": { "code": "not_found", "message": "...", "details": {} }
}
```

## 3. Authentication
1. `POST /api/v1/auth/register` or `POST /api/v1/auth/login` returns `{ access_token, token_type: "bearer", user }`.
2. Send `Authorization: Bearer <access_token>` on all protected requests.

## 4. Annotated Attack Blueprints (Normalized Coordinates)
`GET /api/v1/blueprints/{id}/export` returns:
- `base_image_url`: fetch the original screenshot with `Authorization` header (e.g. `GET /api/v1/bases/{base_id}/image`).
- `annotations`: array of `{ id, type, label, explanation, points: [{x, y}], radius, step_number, style }`.
- Every `x`, `y`, and `radius` is normalized in `[0.0, 1.0]`. Multiply `x * imageWidth` and `y * imageHeight` when rendering onto an HTML5 `<canvas>` or SVG overlay.

## 5. Battle Companion Popups
- Poll `GET /api/v1/companion/notifications?battle_id={id}&unread_only=true` or subscribe via WebSocket.
- Mark read via `PATCH /api/v1/companion/notifications/{id}` with `{ "is_read": true }`.

## 6. WebSocket Events (`/ws/war-room?token=<JWT>`)
Server pushes JSON frames:
```json
{
  "event": "connected | agent_step | battle_progress | notification | pong",
  "timestamp": "2026-12-04T17:00:00+00:00",
  "data": { ... }
}
```
Client heartbeat: send `{ "type": "ping" }` -> receives `{ "event": "pong" }`.
