# WARROOM AI — 3-Minute Hackathon Demonstration Script

> **Honesty Note:** In default local mode (`VISION_PROVIDER=mock`, `LLM_PROVIDER=mock`), the LangGraph orchestration, Rules Engine, Statistical Engine, Optimisation Engine (NetworkX A* & DAG), LinUCB bandit, DB persistence, and WebSockets are **100% real**; only the Vision structure detector and LLM prose narration use deterministic mock/template providers unless `YOLO_WEIGHTS` / `LLM_API_KEY` are configured.

---

## 3-Minute Live Demo Flow

- **0:00 – 0:30 | Kingdom Dashboard & Architecture**
  - Open `http://localhost:5173`. Point out the **`Live Backend • WS connected`** badge in `Dashboard.jsx`.
  - Explain the 5 specialist agents (`Scout`, `Battle Tactician`, `Critic`, `Upgrade & Economy`, `Adaptive Intelligence`) and 5 shared engines (`Rules`, `Statistics`, `Optimisation`, `Game Knowledge`, `Explainability`).
- **0:30 – 1:10 | Enemy Base Analysis (`/battle/base-analysis`)**
  - Upload a Clash of Clans base screenshot (or use the TH15 target) and click **Analyze Base**.
  - Show `POST /api/v1/bases` → `POST /api/v1/bases/{id}/image` → `POST /api/v1/analysis` returning normalized `[0, 1]` coordinates, DBSCAN defensive clusters, and ranked entry points (explicitly noting `Mock Vision` vs `YOLO`).
- **1:10 – 2:00 | Live Multi-Agent War Room Debate & Explainable AI (`/war-room/live`, `/war-room/explainable`)**
  - Click **Start Session** to trigger `POST /api/v1/agents/war-room/run`.
  - Show real-time WebSocket events streaming into the Live Feed (`agent_started`, `analysis_completed`, `strategy_proposed`, `critic_objection_raised`, `strategy_revised`, `verification_completed`, `final_recommendation_generated`).
  - Open **Explainable AI** to show Critic's deterministic rule checks, why alternatives were rejected, and click **Approve Recommendation** (user-approval gate).
- **2:00 – 2:35 | Blueprint & Battle Companion (`/battle/blueprint`, `/battle/companion`)**
  - Show the normalized blueprint overlay + step-by-step Battle Companion checklist updating `/api/v1/attack-steps/battles/{id}/steps/{n}/complete`.
- **2:35 – 3:00 | Adaptive Intelligence & Upgrade Planner (`/intelligence/adaptive`, `/village/advisor`)**
  - Show how recorded battle outcomes feed `StatisticalEngine` + contextual LinUCB recommendations, and how **Upgrade Advisor** uses MCDA + NetworkX DAG topological sorting to schedule builders.

---

## Backup Demonstration Plan (If Live Server / WS / External APIs Fail)

1. **If External LLM or CoC API Fails:** Ensure `LLM_PROVIDER=mock` and `COC_API_TOKEN=` in `Backend/.env` — the entire backend runs offline with deterministic rules and `MockLLMProvider`.
2. **If WebSocket Connection Drops:** `WarRoomWSClient` auto-reconnects with exponential backoff; REST polling via **Refresh** / `GET /api/v1/dashboard/war-room` still loads all persisted `AgentExecution` and `AttackStrategy` records.
3. **If Backend Server Is Unreachable:** `Frontend` automatically detects `backendStatus === "offline"` and switches to clearly watermarked `Offline Demo` mode using `src/data/mock*.js` so the UI walkthrough can continue uninterrupted.
4. **If Frontend Build Has Issues:** Run `http://127.0.0.1:8000/docs` (Swagger UI) to demonstrate every live API endpoint directly.
