# ⚔️ WARROOM CLASH OF CLANS

### Your Personal AI War Strategist for Clash of Clans

WARROOM AI is an AI-powered strategy assistant designed to help Clash of Clans players make smarter battle decisions and optimize village progression. Using a multi-agent architecture, it analyzes enemy bases, generates personalized attack strategies, explains AI recommendations, and provides interactive battle guidance.

Beyond attacking, WARROOM AI helps players understand their performance, adapt their strategies, prioritize upgrades, and plan their village progression.

---

## 🚀 Key Features

### ⚔️ Battle Intelligence
- **Enemy Base Analysis:** Analyze enemy village layouts, identify defensive structures, evaluate threats, and discover potential attack opportunities.
- **Multi-Agent War Room:** Multiple specialized AI agents collaborate to analyze bases, develop strategies, evaluate risks, and produce final recommendations.
- **Personalized Attack Strategy:** Generate attack plans based on troop levels, army composition, player preferences, and historical performance.
- **Annotated Attack Blueprints:** Visualize deployment locations, funneling zones, attack paths, spell placements, and defensive threats.
- **Battle Companion:** An interactive popup that provides contextual attack instructions, actionable steps, and strategic warnings.
- **Step-by-Step Attack Guidance:** Break down attack strategies into clear deployment stages.
- **Attack Progress Tracking:** Monitor attack stages, completed actions, troop deployment, spells, and battle progress.

### 🧠 AI Intelligence & Explainability
- **Explainable AI Dashboard:** Understand why a particular strategy or recommendation was selected.
- **Agent Reasoning Breakdown:** Explore the contributions of individual agents and their strategic decisions.
- **Decision Comparison:** Compare alternative strategies and understand their advantages, disadvantages, and risks.
- **Behavior & Strategy Analysis:** Identify recurring attack patterns, strengths, weaknesses, and mistakes.
- **Adaptive Recommendations:** Evolve future recommendations based on previous attack outcomes and player performance.
- **Reinforcement Learning Concept:** Visualize the feedback loop between player actions, battle outcomes, performance evaluation, and strategy improvement.

### 📊 Player Intelligence
- **Player Performance Dashboard:** Track attack statistics, star ratings, destruction percentages, and strategy effectiveness.
- **Attack History:** Review previous attacks, army compositions, outcomes, AI recommendations, and improvement insights.

### 🏰 Village Progression
- **Village Progression Tracker:** Monitor Town Hall, troop, hero, building, and laboratory progression.
- **Upgrade Priority Advisor:** Identify upgrades based on player strategy, troop usage, performance, and war requirements.
- **Upgrade Schedule Planner:** Organize builder, laboratory, and hero upgrades while considering resources and upcoming wars.

### 🎮 War Room Control
- **Live War Room Control Dashboard:** Monitor agent statuses, strategy updates, warnings, pending approvals, and session activity.
- **Human-in-the-Loop Controls:** Pause, resume, approve, or override recommendations.

---

## ⭐ Unique Selling Propositions (USPs)

### 1. Explainable AI
WARROOM AI goes beyond simply recommending an attack. It presents the reasoning and supporting factors behind its decisions, helping players understand why a strategy is recommended.

### 2. Interactive Battle Companion
A contextual popup delivers annotated instructions, deployment steps, spell reminders, and actionable warnings during the attack workflow.

### 3. Personalized Attack Strategies
A combination of rule-based decision logic and statistical insights considers player-specific troop levels, preferences, constraints, and historical performance to generate tailored strategies.

### 4. Adaptive Recommendations
A reinforcement-learning-inspired feedback loop uses previous attack outcomes and performance insights to demonstrate how future recommendations can improve over time.

---

## 🤖 Multi-Agent Architecture

WARROOM AI uses four specialized agents working together:

| Agent | Responsibility |
|---|---|
| 🔍 Scout Agent | Analyzes enemy bases, identifies structures, and detects defensive threats. |
| ⚔️ Battle Tactician | Develops attack strategies, army compositions, deployment sequences, and spell timing. |
| 🛡️ Critic Agent | Reviews strategies, identifies risks, and suggests improvements. |
| 🏗️ Upgrade & Economy Agent | Evaluates troop levels, resources, upgrades, and village progression. |

**Workflow:**

`Scout → Battle Tactician → Critic → Upgrade & Economy → Chief Reviewer → Final Strategy`

The collaborative approach aims to make recommendations more personalized, understandable, and strategically reliable.

---

## 🔄 Adaptive Intelligence Workflow

The adaptive recommendation concept follows this feedback loop:

1. **Player Action:** The player follows an attack strategy.
2. **Battle Outcome:** The attack result is recorded.
3. **Performance Evaluation:** Outcomes and strategic decisions are analyzed.
4. **Strategy Adjustment:** Weaknesses and improvement opportunities are identified.
5. **Updated Recommendation:** Future strategies are adjusted based on previous results.

This creates a continuous improvement cycle centered on the player's gameplay patterns.

---

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- JavaScript
- Tailwind CSS
- React Router
- Lucide React
- Framer Motion
- Recharts

### Future Integration
- Multi-agent orchestration.
- Computer vision for enemy base analysis.
- Rule-based and statistical strategy engines.
- Reinforcement learning for adaptive recommendations.
- Persistent player and attack history.

---

## 📁 Project Structure

```text
WARROOM-AI/
│
├── public/
│
├── src/
│   ├── assets/
│   │   ├── backgrounds/
│   │   ├── buildings/
│   │   ├── troops/
│   │   ├── heroes/
│   │   └── icons/
│   │
│   ├── components/
│   │   ├── common/
│   │   ├── layout/
│   │   ├── game-ui/
│   │   ├── agents/
│   │   ├── battlefield/
│   │   ├── analytics/
│   │   └── companion/
│   │
│   ├── pages/
│   ├── layouts/
│   ├── data/
│   ├── hooks/
│   ├── services/
│   ├── utils/
│   │
│   ├── App.jsx
│   └── main.jsx
│
├── package.json
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites
- Node.js (LTS recommended)
- npm
- Git

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
```

**2. Navigate to the project directory**

```bash
cd YOUR-REPOSITORY
```

**3. Install dependencies**

```bash
npm install
```

**4. Start the development server**

```bash
npm run dev
```

**5. Open the application**

Visit the local URL displayed in your terminal, usually:

```text
http://localhost:5173
```

---

## 🎨 UI & Design Philosophy

WARROOM AI combines the familiar visual aesthetic of Clash of Clans with a structured AI command-center experience.

The interface uses:
- Game-inspired fantasy environments.
- Grass-green backgrounds.
- Wooden panels and stone borders.
- Gold-accented buttons.
- Elixir-themed colors.
- Interactive battlefield visualizations.
- Animated agent activity and strategic indicators.

The design prioritizes clarity, usability, and immersive gameplay-inspired interactions without overcrowding the main dashboard.

---

## 📌 Current Development Status

**Frontend Prototype**

The current development focuses on building the frontend experience, including navigation, page layouts, interactive components, visualizations, and simulated workflows.

- AI agent responses are represented using demo data.
- Base analysis uses simulated results unless connected to a real analysis service.
- Attack progress is manually updated or simulated.
- Adaptive recommendations demonstrate the proposed learning workflow.
- Backend, database, AI model, and live game integrations are future development work.

---

## 🔮 Future Enhancements

- Integrate actual multi-agent AI orchestration.
- Implement computer vision-based base detection.
- Develop personalized strategy generation.
- Integrate statistical performance analysis.
- Implement reinforcement learning for adaptive recommendations.
- Add persistent player profiles and battle history.
- Explore supported Clash of Clans data integrations.
- Develop real-time battle assistance where technically and platform-permitted.

---

## 🎯 Project Goal

To transform how Clash of Clans players approach strategy by combining multi-agent intelligence, explainable AI, personalized decision-making, and adaptive learning into one unified platform.

**WARROOM AI — Analyze. Strategize. Adapt. Dominate.**

---

*Disclaimer: WARROOM AI is an independent fan-made project inspired by Clash of Clans. It is not affiliated with, endorsed by, or officially connected to Supercell. Clash of Clans and its associated assets are trademarks of Supercell.*


---

## 🧪 Testing & Quality

```bash
# Backend (pytest + coverage gate of 80%, ruff lint)
cd Backend && pip install -r requirements-dev.txt
ruff check app tests && pytest

# Frontend (Vitest + Testing Library, oxlint, production build)
cd Frontend && npm ci
npm run lint && npm test && npm run build
```

Continuous integration (`.github/workflows/ci.yml`) runs all of the above plus `pip-audit` / `npm audit` on every push and pull request.

## 🔐 Security

Passwords are bcrypt-hashed, JWTs carry issuer/type/expiry claims, login is protected against brute force, uploads are validated by magic bytes, security headers are set on every response and the app refuses to start in production with a weak secret. See [SECURITY.md](SECURITY.md) for the full list and a production checklist.

## ♿ Accessibility

Skip-to-content link, landmark regions, labelled forms and dialogs, `aria-live` notifications, accessible progress bars, visible keyboard focus and `prefers-reduced-motion` support.

## 🐳 Docker

```bash
cd Backend && docker build -t warroom-api .
docker run -p 8000:8000 -e JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(48))") warroom-api
```
