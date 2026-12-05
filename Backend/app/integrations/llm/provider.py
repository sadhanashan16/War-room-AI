"""LLM provider interface + deterministic Mock provider.

Agents call `llm.complete_json(role, prompt, context)` and get a dict back. The mock provider
does NOT generate text with a model; it returns structured, deterministic reasoning templates
computed from the provided context so the workflow runs offline. Swap via LLM_PROVIDER.
"""
from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMError(RuntimeError):
    pass


class LLMProvider(ABC):
    name: str = "abstract"
    is_mock: bool = False

    @abstractmethod
    def complete_json(self, role: str, prompt: str, context: dict) -> dict:
        """Return a JSON-serialisable dict. Raise LLMError on failure (agents retry)."""


class MockLLMProvider(LLMProvider):
    """Returns a short narrative built from context. Agents' structured decisions are computed
    by their own deterministic logic; the mock only supplies narration text."""

    name = "mock_llm"
    is_mock = True

    def __init__(self, fail_times: int = 0):
        self._fail_remaining = fail_times  # used by tests to exercise retry logic

    def complete_json(self, role: str, prompt: str, context: dict) -> dict:
        if self._fail_remaining > 0:
            self._fail_remaining -= 1
            raise LLMError("Simulated mock LLM failure")
        keys = ", ".join(sorted(context.keys())[:6])
        return {
            "narrative": f"[MOCK {role}] {prompt.strip()[:160]}",
            "context_keys_used": keys,
            "provider": self.name,
        }


class OpenAICompatibleProvider(LLMProvider):  # pragma: no cover - requires network/API key
    """Generic adapter for any OpenAI-compatible chat endpoint (OpenAI, Gemini OpenAI-compat, Ollama).
    Env: LLM_PROVIDER=openai_compatible, LLM_BASE_URL, LLM_API_KEY, LLM_MODEL."""

    name = "openai_compatible"

    def __init__(self):
        import os

        self.base_url = os.getenv("LLM_BASE_URL", "")
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.model = os.getenv("LLM_MODEL", "")
        if not (self.base_url and self.model):
            raise LLMError("LLM_BASE_URL / LLM_MODEL not configured")

    def complete_json(self, role: str, prompt: str, context: dict) -> dict:
        import httpx

        body = {
            "model": self.model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": f"You are the {role} of a Clash of Clans war room. Reply in JSON."},
                {"role": "user", "content": prompt + "\nContext:\n" + json.dumps(context, default=str)[:12000]},
            ],
        }
        try:
            r = httpx.post(f"{self.base_url.rstrip('/')}/chat/completions", json=body, timeout=60,
                           headers={"Authorization": f"Bearer {self.api_key}"})
            r.raise_for_status()
            return json.loads(r.json()["choices"][0]["message"]["content"])
        except Exception as exc:
            raise LLMError(str(exc)) from exc


def get_llm_provider(name: str | None = None) -> LLMProvider:
    name = (name or settings.LLM_PROVIDER).lower()
    if name == "openai_compatible":
        try:
            return OpenAICompatibleProvider()
        except LLMError as exc:
            logger.warning("LLM provider unavailable (%s); using mock", exc)
    return MockLLMProvider()
