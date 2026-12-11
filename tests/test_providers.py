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
