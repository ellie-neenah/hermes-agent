"""Regression: per-model wire guard is symmetric and GPT-6.x is treated as Responses-only.

The Copilot profile ships as a user plugin (not in this repo), so the per-model routing is
reproduced with a stub profile that mirrors its offline rule: GPT-5+/GPT-6+ -> Responses.
"""

from __future__ import annotations

import pytest

from agent.provider_route_hooks import model_forces_max_completion_tokens
from hermes_cli.runtime_provider import _profile_runtime_api_mode
from providers.base import ProviderProfile
from run_agent import AIAgent

GPT6_MODEL = "gpt-6.1-terra"
CHAT_MODEL = "claude-sonnet-5.5"


class _PerModelProfile(ProviderProfile):
    def api_mode_for_model(self, model, *, api_key=None):
        return "codex_responses" if model.lower().startswith(("gpt-5", "gpt-6")) else "chat_completions"


@pytest.fixture(autouse=True)
def _stub_copilot_profile(monkeypatch):
    profile = _PerModelProfile(name="copilot")
    monkeypatch.setattr("providers.get_provider_profile", lambda name: profile if name == "copilot" else None)


def test_stale_chat_completions_overridden_for_gpt6():
    cfg = {"provider": "copilot", "default": CHAT_MODEL, "api_mode": "chat_completions"}
    assert _profile_runtime_api_mode("copilot", cfg, "", target_model=GPT6_MODEL) == "codex_responses"


def test_stale_codex_responses_overridden_for_chat_model():
    cfg = {"provider": "copilot", "default": GPT6_MODEL, "api_mode": "codex_responses"}
    assert _profile_runtime_api_mode("copilot", cfg, "", target_model=CHAT_MODEL) == "chat_completions"


def test_matching_configured_mode_is_kept():
    cfg = {"provider": "copilot", "default": GPT6_MODEL, "api_mode": "codex_responses"}
    assert _profile_runtime_api_mode("copilot", cfg, "", target_model=GPT6_MODEL) == "codex_responses"


def test_model_requires_responses_api_gpt6():
    assert AIAgent._model_requires_responses_api(GPT6_MODEL) is True
    assert AIAgent._model_requires_responses_api("openai/gpt-6.2-sol") is True


def test_gpt6_forces_max_completion_tokens():
    assert model_forces_max_completion_tokens(GPT6_MODEL) is True
