# Clash of Clans AI War Room – Backend

Modular, integration-ready FastAPI backend for the **Clash of Clans AI War Room** hackathon project.

> **Honesty & Provenance Policy:** Every AI-adjacent response carries explicit provenance (`source` and `is_mock` / `confidence_is_estimated` flags). Default providers are deterministic `mock` / `rule_based` / `statistical` implementations so the backend runs locally without paid AI APIs or an official Clash of Clans API key.

---

## Architecture

```mermaid
flowchart TD
    FE["React / Next.js Frontend (Future)"] -->|REST /api/v1| API["FastAPI API Layer"]
    FE -->|WebSocket /ws/war-room| WS["WebSocket Manager"]
    API --> SVC["Business Logic / Service Layer"]
    SVC --> REPO["Repository Layer (User-Scoped)"] --> DB[("PostgreSQL (Primary) / SQLite (Dev)")]
    SVC --> AG["LangGraph Multi-Agent War Room"]
    AG --> LLM["LLMProvider Interface (Mock / OpenAI-Compatible)"]
    SVC --> GD["Game Data Layer: Official API / coc.py / Manual / JSON / Screenshot"]
    SVC --> VIS["Vision Layer: OpenCV + YOLO / Vision-LLM Interfaces (Mock Default)"]
    SVC --> INT["Intelligence: Personalization, Explainability, Adaptation, RL Interface"]
    SVC --> MEM["Memory: PostgreSQL + Optional ChromaDB"]
```

---

## Quickstart

```bash
cd clash_of_clans_ai_war_room
cp .env.example .env
pip install -r requirements.txt

# Run database migrations (for PostgreSQL or SQLite)
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `GET /health`

---

## Running Tests

```bash
pytest -v
```

Tests run against an isolated in-memory SQLite database with mocked external services (`COC_API_TOKEN=""`, `CHROMA_ENABLED=false`).

---

## API Endpoint Groups (`/api/v1`)

| Prefix | Purpose |
|---|---|
| `/auth` | Registration, login, token refresh, current user |
| `/users` | Account profile, password change, account deletion |
| `/players` | Player profile (TH level, army levels, preferences) |
| `/game-data` | Official CoC API adapter, capabilities, JSON import, screenshots |
| `/bases` | Enemy base CRUD & validated image upload/retrieval |
| `/analysis` | Vision + spatial base analysis pipeline |
| `/agents` | LangGraph War Room execution & agent message logs |
| `/strategies` | Attack strategy CRUD & selection |
| `/explanations` | Structured Explainable AI records |
| `/blueprints` | Normalized (0–1) annotated attack blueprints & JSON export |
| `/companion` | Battle Companion Popup notifications |
| `/attack-steps` | Ordered step-by-step guidance & unexpected event reporting |
| `/battles` | Battle lifecycle & completion |
| `/progress` | Step progress updates & battle events |
| `/performance` | Computed player performance analytics |
| `/behavior` | Historical player behaviour & mistake analysis |
| `/recommendations` | Personalized & adaptive recommendations + RL experience logs |
| `/village` | Village progression, active upgrades, resources |
| `/upgrades` | Rule-based upgrade priority advisor & builder schedule planner |
| `/history` | Filterable attack history |
| `/memory` | PostgreSQL memory + optional ChromaDB semantic search |
| `/dashboard` | Consolidated Live War Room Control Dashboard |
| `/automation` | Background scheduler status, job history, manual trigger & toggles |
| `/ws/war-room` | WebSocket real-time event stream |

---

## Documentation

- [Frontend Integration Guide](docs/FRONTEND_INTEGRATION.md)
- [ML & AI Integration Guide](docs/ML_INTEGRATION.md)
- [Agent & Intelligence Engine Architecture](docs/AGENT_ARCHITECTURE.md)
- [3-Minute Hackathon Demo Script & Backup Plan](docs/DEMO_SCRIPT.md)
- [Sample API Requests & Responses](docs/SAMPLE_API.md)
