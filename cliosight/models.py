"""Choices and saved selection for the adversary and verifier models.

The CLI still reads ADVERSARY_* and VERIFIER_* from the environment. The UI
writes those same variables for the server process and stores the selection in
runs/ui_config.json.
"""
import json
import os
import re

from .llm import role_config

MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,79}$")

PROVIDERS = {
    "mock": {"label": "Mock", "key": None},
    "gemini": {"label": "Gemini", "key": "GEMINI_API_KEY"},
    "anthropic": {"label": "Anthropic", "key": "ANTHROPIC_API_KEY"},
}

ADVERSARY_CHOICES = [
    {"provider": "mock", "model": "mock", "label": "Mock (offline)"},
    {"provider": "gemini", "model": "gemini-2.5-flash", "label": "Gemini 2.5 Flash"},
    {"provider": "gemini", "model": "gemini-2.5-pro", "label": "Gemini 2.5 Pro"},
    {"provider": "gemini", "model": "gemini-3.8-flash", "label": "Gemini 3.8 Flash"},
    {"provider": "gemini", "model": "gemini-4-hydrogen", "label": "Gemini 4 Hydrogen"},
    {"provider": "anthropic", "model": "claude-sonnet-4-5", "label": "Claude Sonnet 4.5"},
    {"provider": "anthropic", "model": "claude-sonnet-5-5", "label": "Claude Sonnet 5.5"},
    {"provider": "anthropic", "model": "claude-haiku-5-5", "label": "Claude Haiku 5.5"},
]

VERIFIER_CHOICES = [
    {"provider": "mock", "model": "mock", "label": "Mock (offline)"},
    {"provider": "anthropic", "model": "claude-sonnet-4-5", "label": "Claude Sonnet 4.5"},
    {"provider": "anthropic", "model": "claude-sonnet-5-5", "label": "Claude Sonnet 5.5"},
    {"provider": "anthropic", "model": "claude-haiku-5-5", "label": "Claude Haiku 5.5"},
    {"provider": "anthropic", "model": "claude-opus-5-5", "label": "Claude Opus 5.5"},
    {"provider": "gemini", "model": "gemini-2.5-pro", "label": "Gemini 2.5 Pro"},
    {"provider": "gemini", "model": "gemini-3.8-flash", "label": "Gemini 3.8 Flash"},
]

CHOICES = {"adversary": ADVERSARY_CHOICES, "verifier": VERIFIER_CHOICES}
ROLES = ("adversary", "verifier")


class ConfigError(ValueError):
    pass


def validate_selection(role, provider, model):
    if role not in ROLES:
        raise ConfigError("Unknown role %r" % role)
    if provider not in PROVIDERS:
        raise ConfigError("Unknown provider %r. Use mock, gemini, or anthropic." % provider)
    if not isinstance(model, str) or not MODEL_ID.match(model):
        raise ConfigError("Model id must be 1-80 letters, numbers, or . _ : / -")
    return provider, model


def apply_selection(role, provider, model):
    provider, model = validate_selection(role, provider, model)
    os.environ[role.upper() + "_PROVIDER"] = provider
    os.environ[role.upper() + "_MODEL"] = model
    return {"provider": provider, "model": model}


def apply_config(data):
    if not isinstance(data, dict):
        raise ConfigError("Config must be an object with adversary and verifier")
    applied = {}
    for role in ROLES:
        block = data.get(role)
        if not isinstance(block, dict):
            raise ConfigError("Missing %s selection" % role)
        applied[role] = apply_selection(role, block.get("provider"), block.get("model"))
    return applied


def save_config(data, path):
    applied = apply_config(data)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(applied, f, indent=2)
        f.write("\n")
    return applied


def load_saved_config(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return apply_config(json.load(f))


def key_status():
    return {name: bool(os.environ.get(name)) for name in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "TARGET_API_KEY")}


def role_view(role):
    provider, model = role_config(role)
    return {
        "provider": provider,
        "model": model,
        "choices": CHOICES[role],
        "known_provider": provider in PROVIDERS,
    }


def public_config():
    target_provider, target_model = role_config("target")
    return {
        "adversary": role_view("adversary"),
        "verifier": role_view("verifier"),
        "target": {"provider": target_provider, "model": target_model},
        "providers": {name: {"label": meta["label"], "key": meta["key"]} for name, meta in PROVIDERS.items()},
        "keys": key_status(),
    }
