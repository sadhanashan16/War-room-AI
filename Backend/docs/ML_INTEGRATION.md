# ML & AI Integration Guide

Every ML/AI subsystem sits behind a clean Python interface with a working mock or rule-based fallback.

## 1. Vision & Object Detection (`app/integrations/vision/`)
- **Interface:** `VisionAnalyzer.analyze(data: VisionInput) -> VisionOutput` (`app/integrations/vision/base.py`).
- **Input:** `image_path`, `image_width`, `image_height`, `town_hall_level`, `known_defenses`.
- **Output:** `analyzer`, `is_mock`, `structures` (`x, y, width, height` normalized `0..1`, `confidence`, `source="model"`), `image_metadata`.
- **Plugging in YOLO:** Set `VISION_PROVIDER=yolo` and `YOLO_WEIGHTS=/path/to/best.pt` (requires `ultralytics`). Ensure class names match `app.utils.game_knowledge.DEFENSES`.
- **Plugging in Vision LLM:** Instantiate `VisionLLMAnalyzer(client)` where `client.describe_base(image_path, th)` returns structure dicts.

## 2. Multi-Agent LLM Provider (`app/integrations/llm/provider.py`)
- **Interface:** `LLMProvider.complete_json(role: str, prompt: str, context: dict) -> dict`.
- **Default:** `MockLLMProvider` (`LLM_PROVIDER=mock`).
- **Plugging in an LLM:** Set `LLM_PROVIDER=openai_compatible`, `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` (works with OpenAI, Gemini OpenAI-compatible endpoint, or local Ollama).

## 3. Reinforcement Learning Policy (`app/intelligence/reinforcement_learning/interface.py`)
- **Interface:** `RLPolicy.select_action(state: RLState, candidates: list[RLAction]) -> tuple[RLAction, dict]`.
- **Default:** `RuleBasedFallbackPolicy` (`is_trained_rl = False`).
- **Experience Data:** Every recommendation feedback event stores `(state, action, reward, next_state, reward_breakdown)` in the `rl_experiences` table, accessible via `GET /api/v1/recommendations/rl-experiences`.
- **Plugging in a trained policy:** Subclass `RLPolicy`, set `is_trained_rl = True`, and load your trained weights/policy.

## 4. Semantic Memory (`app/memory/vector_memory.py`)
- Set `CHROMA_ENABLED=true` and install `chromadb` to enable vector similarity search alongside PostgreSQL keyword search.
