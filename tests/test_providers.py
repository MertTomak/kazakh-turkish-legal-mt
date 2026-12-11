import sys
import types

from src.judge import providers as pv


class _Completions:
    def __init__(self, calls):
        self.calls = calls

    def create(self, **kwargs):
        self.calls.append(kwargs)
        msg = types.SimpleNamespace(content="[]")
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])


def _fake_openai(calls):
    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = types.SimpleNamespace(completions=_Completions(calls))

    return types.SimpleNamespace(OpenAI=FakeOpenAI, RateLimitError=RuntimeError)


def test_ollama_turns_thinking_off_and_groq_does_not(monkeypatch):
    calls = []
    monkeypatch.setitem(sys.modules, "openai", _fake_openai(calls))
    pv.OpenAICompatibleProvider("ollama", "m", "http://x", "k").complete("s", "u")
    pv.OpenAICompatibleProvider("groq", "m", "http://x", "k").complete("s", "u")
    assert calls[0]["extra_body"] == {"think": False}
    assert "extra_body" not in calls[1]
    assert all(c["temperature"] == 0 for c in calls)
    assert [m["role"] for m in calls[0]["messages"]] == ["system", "user"]


def test_build_provider_needs_model_and_keys(monkeypatch):
    import pytest

    for var in ("GEMINI_MODEL", "GROQ_MODEL", "OLLAMA_MODEL", "GROQ_API_KEY", "GEMINI_API_KEYS"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(SystemExit):
        pv.build_provider("groq", None)
    monkeypatch.setenv("GROQ_MODEL", "some-model")
    with pytest.raises(SystemExit):
        pv.build_provider("groq", None)  # model set, key missing


class _Err(Exception):
    def __init__(self, code):
        super().__init__(f"{code} error")
        self.code = code


def _gemini_with(outcomes, monkeypatch):
    """GeminiProvider whose client plays back the given outcomes (exceptions or text)."""
    prov = pv.GeminiProvider.__new__(pv.GeminiProvider)
    prov.model, prov._keys, prov._idx = "m", ["k1", "k2"], 0
    outcomes = list(outcomes)

    class Models:
        def generate_content(self, **kwargs):
            out = outcomes.pop(0)
            if isinstance(out, Exception):
                raise out
            return types.SimpleNamespace(text=out)

    prov._client = lambda: types.SimpleNamespace(models=Models())
    monkeypatch.setattr(pv.time, "sleep", lambda s: None)
    return prov


def test_gemini_retries_server_errors_then_succeeds(monkeypatch):
    prov = _gemini_with([_Err(503), _Err(500), "[]"], monkeypatch)
    assert prov.complete("s", "u") == "[]"


def test_gemini_server_errors_stop_gracefully(monkeypatch):
    import pytest

    prov = _gemini_with([_Err(503)] * (pv.SERVER_ERROR_RETRIES + 1), monkeypatch)
    with pytest.raises(pv.QuotaExhausted):
        prov.complete("s", "u")


def test_gemini_rotates_key_on_rate_limit(monkeypatch):
    prov = _gemini_with([_Err(429), "[]"], monkeypatch)
    assert prov.complete("s", "u") == "[]"
    assert prov._idx == 1
