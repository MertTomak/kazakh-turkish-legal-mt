"""Judge providers. Each call is an independent request with no chat history.

Keys are read from environment variables only:
  GEMINI_API_KEYS  comma separated list (several keys share the quota)
  GROQ_API_KEY
Ollama needs no key (local OpenAI-compatible server).
"""

from __future__ import annotations

import os
import time

TEMPERATURE = 0
SERVER_ERROR_RETRIES = 4
DEFAULT_OLLAMA_URL = "http://localhost:11434/v1"
GROQ_URL = "https://api.groq.com/openai/v1"

JUDGE_CODES = {"gemini": "J1", "groq": "J2", "ollama": "J3"}
DEFAULT_VENDORS = {"gemini": "Google"}


class QuotaExhausted(RuntimeError):
    """All keys or retries are used up. Progress is saved, rerun later to resume."""


class Provider:
    name = ""
    model = ""

    def complete(self, system: str, user: str) -> str:  # pragma: no cover - interface
        raise NotImplementedError


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self, model: str, keys: list[str]):
        if not keys:
            raise ValueError("GEMINI_API_KEYS is empty")
        from google import genai  # imported lazily so tests need no network client

        self._genai = genai
        self.model = model
        self._keys = keys
        self._idx = 0
        self._clients: dict[int, object] = {}

    def _client(self):
        if self._idx not in self._clients:
            self._clients[self._idx] = self._genai.Client(api_key=self._keys[self._idx])
        return self._clients[self._idx]

    @staticmethod
    def _is_rate_limit(exc: Exception) -> bool:
        text = str(exc)
        return getattr(exc, "code", None) == 429 or "RESOURCE_EXHAUSTED" in text or "429" in text

    @staticmethod
    def _is_server_error(exc: Exception) -> bool:
        """Temporary overload on Google's side (500, 503, 504): wait and ask again."""
        return getattr(exc, "code", None) in (500, 503, 504)

    def complete(self, system: str, user: str) -> str:
        failures = 0
        server_errors = 0
        while True:
            try:
                resp = self._client().models.generate_content(
                    model=self.model,
                    contents=user,
                    config={
                        "system_instruction": system,
                        "temperature": TEMPERATURE,
                        "response_mime_type": "application/json",
                    },
                )
                return resp.text or ""
            except Exception as exc:  # noqa: BLE001 - SDK raises several error types
                if self._is_server_error(exc):
                    server_errors += 1
                    if server_errors > SERVER_ERROR_RETRIES:
                        raise QuotaExhausted("Gemini is overloaded (5xx), run again later") from exc
                    time.sleep(15 * server_errors)
                    continue
                if not self._is_rate_limit(exc):
                    raise
                failures += 1
                if failures >= len(self._keys):
                    raise QuotaExhausted("all Gemini keys hit their rate limit") from exc
                self._idx = (self._idx + 1) % len(self._keys)


class OpenAICompatibleProvider(Provider):
    """Groq and Ollama both speak the OpenAI chat API."""

    def __init__(self, name: str, model: str, base_url: str, api_key: str, max_rate_retries: int = 5):
        from openai import OpenAI

        self.name = name
        self.model = model
        self._client = OpenAI(base_url=base_url, api_key=api_key)
        self._max_rate_retries = max_rate_retries

    def _extra_kwargs(self) -> dict:
        """Ollama: switch reasoning off. A reasoning model (qwen3) otherwise spends thousands
        of tokens per 10-item request and the JSON answer often does not arrive."""
        return {"extra_body": {"think": False}} if self.name == "ollama" else {}

    def complete(self, system: str, user: str) -> str:
        from openai import RateLimitError

        for attempt in range(1, self._max_rate_retries + 1):
            try:
                resp = self._client.chat.completions.create(
                    model=self.model,
                    temperature=TEMPERATURE,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    **self._extra_kwargs(),
                )
                return resp.choices[0].message.content or ""
            except RateLimitError as exc:
                if attempt == self._max_rate_retries:
                    raise QuotaExhausted(f"{self.name} rate limit") from exc
                time.sleep(20 * attempt)
        raise QuotaExhausted(f"{self.name} rate limit")  # pragma: no cover


def build_provider(judge: str, model: str | None) -> Provider:
    """Create the provider. The model name comes from --model or an env variable."""
    env_model = {"gemini": "GEMINI_MODEL", "groq": "GROQ_MODEL", "ollama": "OLLAMA_MODEL"}[judge]
    model = model or os.environ.get(env_model)
    if not model:
        raise SystemExit(f"No model given: pass --model or set {env_model}")
    if judge == "gemini":
        keys = [k.strip() for k in os.environ.get("GEMINI_API_KEYS", "").split(",") if k.strip()]
        if not keys:
            raise SystemExit("Set GEMINI_API_KEYS (comma separated) in the environment")
        return GeminiProvider(model, keys)
    if judge == "groq":
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise SystemExit("Set GROQ_API_KEY in the environment")
        return OpenAICompatibleProvider("groq", model, GROQ_URL, key)
    if judge == "ollama":
        url = os.environ.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
        return OpenAICompatibleProvider("ollama", model, url, "ollama")
    raise SystemExit(f"Unknown judge: {judge}")
