"""Judge providers. Each call is an independent request with no chat history.

Keys are read from environment variables only:
  GEMINI_API_KEYS  comma separated list (several keys share the quota)
  GROQ_API_KEYS    comma separated list, one key per Groq account (limits are per organization)
  GROQ_API_KEY     a single key (also used when GROQ_API_KEYS is set)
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
    """Groq and Ollama both speak the OpenAI chat API.

    api_key may be one key or a list. With several keys (Groq, one per account because the free
    limits are per organization) a rate-limit error moves on to the next key at once; only when
    every key has been tried is there a pause, and after a few rounds of that the run stops.
    """

    def __init__(self, name: str, model: str, base_url: str, api_key, max_rate_retries: int = 5):
        from openai import OpenAI

        keys = [api_key] if isinstance(api_key, str) else list(api_key)
        if not keys:
            raise ValueError("no API key given")
        self.name = name
        self.model = model
        self._clients = [OpenAI(base_url=base_url, api_key=k, max_retries=0 if len(keys) > 1 else 2) for k in keys]
        self._idx = 0
        self._max_rate_retries = max_rate_retries

    def _extra_kwargs(self) -> dict:
        """Ollama: switch reasoning off. A reasoning model (qwen3) otherwise spends thousands
        of tokens per 10-item request and the JSON answer often does not arrive."""
        return {"extra_body": self.settings()} if self.settings() else {}

    def settings(self) -> dict:
        """Provider-specific request settings, stored in judge_meta.json.

        ollama: thinking off (see above). Ollama's OpenAI-compatible endpoint ignores
        "think": false (measured on 5 test items: 1,312 completion tokens with 3.5k characters of
        hidden reasoning); "reasoning_effort": "none" turns it off (230 tokens, no reasoning).
        groq + gpt-oss: reasoning_effort=low. With the default effort the model spends its whole
        completion budget on reasoning (finish_reason=length) and returns an empty answer.
        """
        if self.name == "ollama":
            return {"reasoning_effort": "none"}
        if self.name == "groq" and self.model.startswith("openai/gpt-oss"):
            return {"reasoning_effort": "low"}
        return {}

    def complete(self, system: str, user: str) -> str:
        from openai import RateLimitError

        n = len(self._clients)
        for attempt in range(1, self._max_rate_retries + 1):
            for _ in range(n):  # try every key once before pausing
                try:
                    resp = self._clients[self._idx].chat.completions.create(
                        model=self.model,
                        temperature=TEMPERATURE,
                        messages=[
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                        **self._extra_kwargs(),
                    )
                    return resp.choices[0].message.content or ""
                except RateLimitError:
                    self._idx = (self._idx + 1) % n
            if attempt == self._max_rate_retries:
                raise QuotaExhausted(f"{self.name} rate limit")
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
        keys = [k.strip() for k in (os.environ.get("GROQ_API_KEYS", "") + "," + os.environ.get("GROQ_API_KEY", "")).split(",")
                if k.strip()]
        keys = list(dict.fromkeys(keys))  # drop duplicates, keep order
        if not keys:
            raise SystemExit("Set GROQ_API_KEYS (comma separated, one per account) or GROQ_API_KEY")
        return OpenAICompatibleProvider("groq", model, GROQ_URL, keys)
    if judge == "ollama":
        url = os.environ.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
        return OpenAICompatibleProvider("ollama", model, url, "ollama")
    raise SystemExit(f"Unknown judge: {judge}")
