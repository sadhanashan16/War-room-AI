# WARROOM AI – Five Specialist Agents & Shared Intelligence Engines

## 1. Five Specialist Agents

| Agent | Module | Role & Algorithms |
|---|---|---|
| **1. Scout Agent** | `app/agents/scout_agent.py` | Analyses base screenshots/manual structures via `VisionAnalyzer` (OpenCV + Mock/YOLO), groups nearby defences with `sklearn.cluster.DBSCAN`, computes weighted threat scores, and ranks perimeter entry points. |
| **2. Battle Tactician Agent** | `app/agents/strategist_agent.py` | Filters archetypes via `RulesEngine`, ranks valid strategies via MCDA (`0.35 base + 0.30 army + 0.20 preference + 0.15 history`), plans an approximate route using NetworkX A* search, and outputs top-3 alternatives + ordered deployment steps. |
| **3. Critic / Verification Agent** | `app/agents/critic_agent.py` | Independently audits proposals via `RulesEngine` (TH, troop/spell/hero/siege availability, army/spell capacity), challenges defensive counters and entry exposure, and blocks approval on hard-constraint violations. |
| **4. Upgrade & Economy Agent** | `app/agents/upgrade_agent.py` | Ranks village upgrades using MCDA (`0.35 war + 0.25 off/def + 0.20 gap + 0.12 afford + 0.08 time`), validates resources/builders/lab via `RulesEngine`, orders prerequisites via NetworkX DAG topological sort, and assigns greedy builder/lab schedules. |
| **5. Adaptive Intelligence Agent** | `app/agents/adaptive_agent.py` | Summarises player history with `StatisticalEngine` (mean, median, EMA, sample-size confidence) and runs a lightweight contextual LinUCB bandit (`reward = 0.5*(stars/3) + 0.5*(destruction/100)`), with explicit rule-based cold-start fallback (`< 3` battles). |

---

## 2. Five Shared Intelligence Engines

- **Engine A – Rules Engine (`app/intelligence/rules/engine.py`):** Classifies rules into `hard_constraint`, `game_constraint`, `player_constraint`, and `soft_preference`. Hard constraints cannot be overridden by an LLM.
- **Engine B – Statistical Engine (`app/intelligence/statistics/engine.py`):** Pandas/NumPy calculations over actual stored `AttackHistory` rows only.
- **Engine C – Optimisation Engine (`app/intelligence/optimization/engine.py`):** Reusable MCDA scoring, NetworkX A* grid approximation, priority-aware Kahn topological sorting, and greedy builder scheduling.
- **Engine D – Game Knowledge Engine (`app/intelligence/knowledge/engine.py`):** Structured metadata for troops, spells, heroes, sieges, defences, capacities, and upgrade estimates with explicit `source`, `data_version`, `last_verified_date`, and `reliability_status`.
- **Engine E – Explainability Engine (`app/intelligence/explainability/explainer.py`):** Produces unified `ExplanationRecord` and `AgentEnvelope` outputs distinguishing `model_confidence`, `rule_based_score`, `estimated_confidence`, and `statistical_confidence`.

---

## 3. Mock vs. Real Implementation & Configuration

- **Vision:** Set `VISION_PROVIDER=mock` (default), `manual`, or `yolo` (with `YOLO_WEIGHTS=/path/to/best.pt`). Mock structures are always marked `is_mock=true`.
- **LLM:** Set `LLM_PROVIDER=mock` (default) or `openai_compatible` (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`).
- **Testing:** Run `pytest -v` inside `clash_of_clans_ai_war_room/`. Independent agent/engine tests live in `tests/test_phase1_engines_and_agents.py`, and orchestration/automation tests live in `tests/test_orchestration_and_automation.py`.

---

## 4. Orchestration & Automation Layers

- **Orchestration (`app/orchestration/`):**
  - `state.py` (`WarRoomState`), `communication.py`, `debate.py` (`should_revise`), `conflict_resolution.py` (`resolve_conflicts`), and `workflow.py` (`build_war_room_graph`).
  - `app/agents/state.py` and `app/agents/workflow.py` re-export these symbols for full backward compatibility.
- **Automation (`app/automation/`):**
  - `jobs.py` (idempotent jobs delegating to `VillageService`, `IntelligenceService`, and `MemoryService`), `service.py` (`AutomationService`), and `scheduler.py` (`AutomationScheduler` wired into `app/main.py` lifespan when `AUTOMATION_ENABLED=true`).
