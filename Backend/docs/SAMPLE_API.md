# Sample API Requests & Responses

## 1. Register
`POST /api/v1/auth/register`
```json
{
  "email": "chief@example.com",
  "username": "chief12",
  "password": "password123"
}
```
Response (`201 Created`):
```json
{
  "success": true,
  "data": {
    "access_token": "<jwt>",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": { "id": 1, "email": "chief@example.com", "username": "chief12", "is_active": true }
  }
}
```

## 2. Create Enemy Base & Run Analysis
`POST /api/v1/bases`
```json
{
  "name": "War Target #3",
  "town_hall_level": 12,
  "known_defenses": [
    { "type": "Eagle Artillery", "level": 3, "x": 0.5, "y": 0.45 }
  ]
}
```
`POST /api/v1/analysis`
```json
{ "enemy_base_id": 1 }
```
Response includes `is_mock: true`, `provenance_notice`, `structures` (normalized `0..1`), `entry_points`, `threat_zones`, `weaknesses`, `attack_routes`.

## 3. Run Multi-Agent War Room
`POST /api/v1/agents/war-room/run`
```json
{ "enemy_base_id": 1, "analysis_id": 1, "user_notes": "Prefer ground" }
```
Response (`201 Created`) returns both `execution` (with `agent_statuses` and `messages` from `scout_agent`, `strategist_agent`, `critic_agent`, `chief_reviewer_agent`) and `strategy` (with `steps`, `alternatives`, and `explanations`).

## 4. Complete Battle & View Performance Dashboard
`POST /api/v1/battles/1/complete`
```json
{
  "result": "win",
  "stars": 3,
  "destruction_percentage": 100.0,
  "player_feedback": "Clean funnel",
  "feedback_rating": 5,
  "mistakes": []
}
```
`GET /api/v1/performance/dashboard` returns computed `total_attacks`, `successful_attacks`, `attack_success_rate`, `average_destruction_percentage`, `performance_trends`, etc.
