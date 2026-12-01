"""Configuration storage, vision-only provider catalog, and per-provider rate limits."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_PROVIDER = "ollama"
DEFAULT_MODEL = "qwen3-vl:4b"
DEFAULT_OLLAMA_URL = "http://localhost:11434"
SUPPORTED_LANGS = ("en", "tr", "es")
LANG_NAMES = {"en": "English", "tr": "Turkish", "es": "Spanish"}
CLOUD_PROVIDERS = ("openai", "anthropic", "gemini", "openrouter", "groq", "sambanova")

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Minimum seconds between consecutive requests per provider tier.
# Elapsed request duration is subtracted automatically so fast responses wait less.
PROVIDER_MIN_INTERVAL_SEC: dict[str, dict[str, float]] = {
    "ollama": {"free": 0.0, "paid": 0.0},
    "openai": {"free": 0.3, "paid": 0.3},
    "anthropic": {"free": 1.2, "paid": 1.2},
    "gemini": {"free": 4.2, "paid": 0.5},
    "openrouter": {"free": 3.2, "paid": 0.5},
    "groq": {"free": 2.2, "paid": 0.6},
    "sambanova": {"free": 3.2, "paid": 1.1},
}

# Vision-capable providers and curated fallback catalogs (free vs paid).
PROVIDERS: dict[str, dict[str, Any]] = {
    "ollama": {
        "name": "Ollama (Local)",
        "needs_key": False,
        "base_url": DEFAULT_OLLAMA_URL,
        "free": [
            {"id": "qwen3-vl:4b", "label": "qwen3-vl:4b (Local)"},
            {"id": "qwen3-vl:4b-instruct", "label": "qwen3-vl:4b-instruct (Local)"},
            {"id": "gemma3:4b", "label": "gemma3:4b (Local)"},
            {"id": "qwen2.5vl:3b", "label": "qwen2.5vl:3b (Local)"},
        ],
        "paid": [],
    },
    "openai": {
        "name": "OpenAI",
        "needs_key": True,
        "base_url": "https://api.openai.com/v1",
        "free": [],
        "paid": [
            {"id": "gpt-4.1-mini", "label": "GPT-4.1 Mini (Vision)"},
            {"id": "gpt-4.1", "label": "GPT-4.1 (Vision)"},
            {"id": "gpt-4o-mini", "label": "GPT-4o Mini (Vision)"},
            {"id": "gpt-4o", "label": "GPT-4o (Vision)"},
            {"id": "o4-mini", "label": "o4-mini (Vision)"},
        ],
    },
    "anthropic": {
        "name": "Anthropic Claude",
        "needs_key": True,
        "base_url": "https://api.anthropic.com/v1",
        "free": [],
        "paid": [
            {"id": "claude-sonnet-4-5", "label": "Claude Sonnet 4.5 (Vision)"},
            {"id": "claude-3-7-sonnet-latest", "label": "Claude 3.7 Sonnet (Vision)"},
            {"id": "claude-3-5-haiku-latest", "label": "Claude 3.5 Haiku (Vision)"},
            {"id": "claude-opus-4-1", "label": "Claude Opus 4.1 (Vision)"},
        ],
    },
    "gemini": {
        "name": "Gemini API",
        "needs_key": True,
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "free": [
            {"id": "gemini-3.5-flash-lite", "label": "Gemini 3.5 Flash-Lite (Free Tier)"},
            {"id": "gemini-3.8-flash", "label": "Gemini 3.8 Flash (Free Tier)"},
            {"id": "gemini-2.5-flash-lite", "label": "Gemini 2.5 Flash-Lite (Free Tier)"},
            {"id": "gemini-2.5-flash", "label": "Gemini 2.5 Flash (Free Tier)"},
        ],
        "paid": [
            {"id": "gemini-2.5-pro", "label": "Gemini 2.5 Pro (Paid)"},
            {"id": "gemini-3.1-pro-preview", "label": "Gemini 3.1 Pro Preview (Paid)"},
        ],
    },
    "openrouter": {
        "name": "OpenRouter",
        "needs_key": True,
        "base_url": "https://openrouter.ai/api/v1",
        "free": [
            {"id": "openrouter/free", "label": "openrouter/free (Auto Free Vision)"},
            {"id": "google/gemma-3-27b-it:free", "label": "Gemma 3 27B Vision (:free)"},
            {"id": "qwen/qwen2.5-vl-32b-instruct:free", "label": "Qwen 2.5 VL 32B (:free)"},
            {"id": "meta-llama/llama-4-scout:free", "label": "Llama 4 Scout Vision (:free)"},
        ],
        "paid": [
            {"id": "google/gemini-2.5-flash", "label": "Gemini 2.5 Flash"},
            {"id": "openai/gpt-4.1-mini", "label": "GPT-4.1 Mini"},
            {"id": "anthropic/claude-sonnet-4", "label": "Claude Sonnet 4"},
            {"id": "qwen/qwen3-vl-32b-instruct", "label": "Qwen 3 VL 32B Instruct"},
        ],
    },
    "groq": {
        "name": "Groq",
        "needs_key": True,
        "base_url": "https://api.groq.com/openai/v1",
        "free": [
            {"id": "qwen/qwen3.8-27b", "label": "Qwen 3.8 27B Vision (Free 30 RPM)"},
            {"id": "meta-llama/llama-4-scout-17b-16e-instruct", "label": "Llama 4 Scout 17B Vision (Free 30 RPM)"},
        ],
        "paid": [
            {"id": "meta-llama/llama-4-maverick-17b-128e-instruct", "label": "Llama 4 Maverick 17B Vision"},
        ],
    },
    "sambanova": {
        "name": "SambaNova Cloud",
        "needs_key": True,
        "base_url": "https://api.sambanova.ai/v1",
        "free": [
            {"id": "Llama-4-Maverick-17B-128E-Instruct", "label": "Llama 4 Maverick 17B Vision (Free 20 RPM)"},
            {"id": "Llama-3.2-11B-Vision-Instruct", "label": "Llama 3.2 11B Vision (Free 20 RPM)"},
            {"id": "Llama-3.2-90B-Vision-Instruct", "label": "Llama 3.2 90B Vision (Free 20 RPM)"},
        ],
        "paid": [],
    },
}


def norm_lang(lang: str | None) -> str:
    code = (lang or "en").lower()
    return code if code in SUPPORTED_LANGS else "en"


def get_min_interval(provider: str, model: str) -> float:
    tiers = PROVIDER_MIN_INTERVAL_SEC.get(provider, {"free": 2.0, "paid": 0.5})
    if provider == "openrouter":
        return tiers["free"] if (":free" in model or model == "openrouter/free") else tiers["paid"]
    if provider == "gemini":
        return tiers["free"] if ("flash" in model.lower() or "gemma" in model.lower()) else tiers["paid"]
    return tiers["free"]


def default_config() -> dict[str, Any]:
    return {
        "language": "en",
        "provider": DEFAULT_PROVIDER,
        "model": DEFAULT_MODEL,
        "disable_thinking": True,
        "ollama_url": DEFAULT_OLLAMA_URL,
        "api_keys": {p: "" for p in CLOUD_PROVIDERS},
    }


def load_config(workspace: Path) -> dict[str, Any]:
    cfg = default_config()
    path = workspace / "config.json"
    if not path.exists():
        return cfg
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            cfg["language"] = norm_lang(raw.get("language"))
            prov = str(raw.get("provider") or cfg["provider"])
            cfg["provider"] = prov if prov in PROVIDERS else DEFAULT_PROVIDER
            cfg["model"] = str(raw.get("model") or cfg["model"])
            cfg["disable_thinking"] = bool(raw.get("disable_thinking", True))
            cfg["ollama_url"] = str(raw.get("ollama_url") or cfg["ollama_url"]).strip()
            keys = raw.get("api_keys") or {}
            if isinstance(keys, dict):
                for p in CLOUD_PROVIDERS:
                    cfg["api_keys"][p] = str(keys.get(p) or "").strip()
    except Exception:
        pass
    return cfg


def save_config(workspace: Path, cfg: dict[str, Any]) -> None:
    workspace.mkdir(parents=True, exist_ok=True)
    path = workspace / "config.json"
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
