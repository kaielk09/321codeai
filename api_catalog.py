"""Searchable provider/model directory for 321 Code AI.

The bundled catalog contains third-party directory metadata. Provider entries are
not endorsements; endpoints and model availability must be verified by testing.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

CATALOG_FILE = Path(__file__).with_name("api_catalog.json")


@lru_cache(maxsize=1)
def load_catalog() -> dict:
    try:
        data = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("providers"), list):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"providers": [], "models_by_provider": {}, "counts": {}}


def all_providers() -> list[dict]:
    return load_catalog().get("providers", [])


def get_provider(slug: str) -> dict | None:
    key = str(slug or "").strip().casefold()
    if not key:
        return None
    for item in all_providers():
        if str(item.get("slug", "")).casefold() == key:
            return item
        if key in [str(alias).casefold() for alias in item.get("aliases", [])]:
            return item
    return None


def search_providers(query: str = "", limit: int = 100) -> list[tuple[str, str]]:
    q = str(query or "").strip().casefold()
    rows = []
    for item in all_providers():
        name = str(item.get("name", ""))
        slug = str(item.get("slug", ""))
        aliases = " ".join(str(x) for x in item.get("aliases", []))
        haystack = f"{name} {slug} {aliases} {item.get('category', '')}".casefold()
        if not q or q in haystack:
            rows.append((name, slug))
    rows.sort(key=lambda pair: (0 if pair[1] in {
        "openrouter", "openai", "anthropic", "google-ai-studio", "groq",
        "deepseek", "together", "fireworks", "cerebras"
    } else 1, pair[0].casefold()))
    return rows[:max(1, int(limit))]


def search_models(provider_slug: str, query: str = "", limit: int = 100) -> list[tuple[str, str]]:
    key = str(provider_slug or "").strip().casefold()
    models = load_catalog().get("models_by_provider", {}).get(key, [])
    q = str(query or "").strip().casefold()
    matches = [str(model) for model in models if not q or q in str(model).casefold()]
    return [(model, model) for model in matches[:max(1, int(limit))]]


def catalog_stats() -> tuple[int, int]:
    counts = load_catalog().get("counts", {})
    return (
        int(counts.get("providers", len(all_providers()))),
        int(counts.get("provider_model_offers", sum(
            len(v) for v in load_catalog().get("models_by_provider", {}).values()
        ))),
    )


def protocol_for_provider(provider: dict | None) -> str:
    if not provider:
        return "openai-compatible"
    slug = str(provider.get("slug", "")).casefold()
    if slug in {"anthropic", "claude"}:
        return "anthropic"
    if slug in {"google-ai-studio", "gemini", "google"}:
        return "gemini"
    if slug in {"ollama", "ollama-cloud"}:
        return "ollama"
    return "openai-compatible"
