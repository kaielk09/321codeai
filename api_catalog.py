"""Searchable provider/model directory for 321 Code AI.

The bundled directory is supplemented by live catalogs. Free/keyless entries
are marked explicitly and should still be tested before activation.
"""
from __future__ import annotations

import json
import urllib.request
from functools import lru_cache
from pathlib import Path

CATALOG_FILE = Path(__file__).with_name("api_catalog.json")
LIVE_CATALOG_FILE = Path.home() / ".321code" / "api_catalog_live.json"
MODELS_DEV_URL = "https://models.dev/api.json?type=all"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
GREXLABS_MODELS_URL = "https://api.grexlabs.in/v1/models"
GREXLABS_BASE_URL = "https://api.grexlabs.in/v1"
KILO_MODELS_URL = "https://ai-gateway.kilo.ai/api/v1/models"
KILO_BASE_URL = "https://ai-gateway.kilo.ai/api/v1"
LLM7_MODELS_URL = "https://api.llm7.io/v1/models"
LLM7_BASE_URL = "https://api.llm7.io/v1"
GREXLABS_FREE_PROVIDER = {
    "id": "grexlabs-free",
    "slug": "grexlabs-free",
    "name": "🆓 FREE • GrexLabs (bez klucza API)",
    "category": "Free keyless AI",
    "website": "https://grexlabs.in/models",
    "api_base_url": GREXLABS_BASE_URL,
    "openai_compatible": True,
    "key_required": False,
    "notes": "Wyłącznie modele z końcówką :free i auto:free. Limit zależy od IP.",
}
GREXLABS_FREE_FALLBACK_MODELS = [
    "auto:free",
    "deepseek/deepseek-v4:free",
    "nvidia/nemotron-3.5-super-vl:free",
]
KILO_FREE_PROVIDER = {
    "id": "kilo-free", "slug": "kilo-free",
    "name": "🆓 FREE • Kilo AI Gateway (bez klucza)",
    "category": "Free keyless AI",
    "website": "https://kilo.ai/docs/gateway/models-and-providers",
    "api_base_url": KILO_BASE_URL,
    "openai_compatible": True, "key_required": False,
    "notes": "Kilo Auto Free i modele oznaczone :free; limity anonimowe zależą od IP.",
}
KILO_FREE_FALLBACK_MODELS = [
    "kilo-auto/free",
    "nvidia/nemotron-3.5-super-vl:free",
    "minimax/minimax-m2.1:free",
    "z-ai/glm-5:free",
]
LLM7_FREE_PROVIDER = {
    "id": "llm7-free", "slug": "llm7-free",
    "name": "🆓 FREE • LLM7.io (bez konta)",
    "category": "Free keyless AI",
    "website": "https://api.llm7.io/v1/models",
    "api_base_url": LLM7_BASE_URL,
    "openai_compatible": True, "key_required": False,
    "anonymous_api_key": "unused",
    "notes": "Anonimowy dostęp do wybranych modeli; techniczny placeholder 'unused', bez prawdziwego klucza.",
}
LLM7_FREE_FALLBACK_MODELS = [
    "gpt-oss:20b",
    "mistral-Nemo-Instruct-2407",
    "minimax-m2.7",
    "Qwen3.8-Flash",
    "codestral-latest",
    "gemma4:31b",
]


def _read_json_url(url: str, timeout: int = 35) -> dict:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "321-Code-AI/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read(30 * 1024 * 1024)
    data = json.loads(payload.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Katalog zwrócił nieprawidłowy format JSON.")
    return data


def _provider_models(provider_data: dict) -> list[str]:
    models = provider_data.get("models", {})
    if isinstance(models, dict):
        rows = []
        for key, value in models.items():
            if isinstance(value, dict):
                model_id = value.get("id") or key
                api = value.get("api", {})
                if isinstance(api, dict) and api and not any(
                    name in api for name in ("chat-completions", "messages", "responses")
                ):
                    continue
                rows.append(str(model_id))
            elif isinstance(value, str):
                rows.append(str(value))
        return sorted(set(rows), key=str.casefold)
    if isinstance(models, list):
        rows = []
        for item in models:
            if isinstance(item, str):
                rows.append(item)
            elif isinstance(item, dict) and item.get("id"):
                rows.append(str(item["id"]))
        return sorted(set(rows), key=str.casefold)
    return []


def refresh_live_catalog() -> tuple[int, int]:
    """Refresh provider/model lists, including live no-key GrexLabs free models."""
    try:
        remote = _read_json_url(MODELS_DEV_URL)
        provider_map = remote.get("providers", remote)
        if not isinstance(provider_map, dict):
            provider_map = {}
    except Exception:
        # A failure of the general catalogue must not block keyless gateways.
        provider_map = {}

    providers = []
    models_by_provider = {}
    for slug, item in provider_map.items():
        if not isinstance(item, dict):
            continue
        models = _provider_models(item)
        if models:
            models_by_provider[str(slug).casefold()] = models
        env = item.get("env", [])
        if isinstance(env, list):
            env = ", ".join(str(x) for x in env)
        providers.append({
            "id": str(slug),
            "slug": str(slug),
            "name": str(item.get("name") or slug),
            "category": "AI model provider",
            "website": str(item.get("doc") or item.get("url") or ""),
            "api_base_url": str(item.get("baseURL") or item.get("base_url") or item.get("api_base_url") or ""),
            "env_variable": str(env or ""),
            "openai_compatible": bool(item.get("npm") and "openai" in str(item.get("npm")).casefold()),
        })

    try:
        openrouter = _read_json_url(OPENROUTER_MODELS_URL)
        rows = openrouter.get("data", [])
        ids = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
        })
        if ids:
            models_by_provider["openrouter"] = ids
    except Exception:
        pass

    # Kilo documents anonymous access for :free models and kilo-auto/free.
    kilo_models = []
    try:
        kilo = _read_json_url(KILO_MODELS_URL)
        rows = kilo.get("data", [])
        kilo_models = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
            and (str(row["id"]).endswith(":free") or str(row["id"]) == "kilo-auto/free")
        }, key=str.casefold)
    except Exception:
        kilo_models = []
    if not kilo_models:
        kilo_models = list(KILO_FREE_FALLBACK_MODELS)
    models_by_provider["kilo-free"] = kilo_models
    providers.append(dict(KILO_FREE_PROVIDER))

    # LLM7 publishes a keyless turbo pool. Its anonymous endpoint expects the
    # literal placeholder "unused", not a personal API credential.
    llm7_models = []
    try:
        llm7 = _read_json_url(LLM7_MODELS_URL)
        rows = llm7.get("data", [])
        live_ids = {
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
        }
        llm7_models = [model for model in LLM7_FREE_FALLBACK_MODELS if model in live_ids]
    except Exception:
        llm7_models = []
    if not llm7_models:
        llm7_models = list(LLM7_FREE_FALLBACK_MODELS)
    models_by_provider["llm7-free"] = llm7_models
    providers.append(dict(LLM7_FREE_PROVIDER))

    # GrexLabs documents 21 :free model IDs plus auto:free. Fetch the live
    # OpenAI-compatible /models list and keep only entries that are truly keyless.
    grex_models = []
    try:
        grex = _read_json_url(GREXLABS_MODELS_URL)
        rows = grex.get("data", [])
        grex_models = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict)
            and row.get("id")
            and (str(row["id"]) == "auto:free" or str(row["id"]).endswith(":free"))
        }, key=str.casefold)
    except Exception:
        grex_models = []
    if not grex_models:
        grex_models = list(GREXLABS_FREE_FALLBACK_MODELS)
    models_by_provider["grexlabs-free"] = grex_models
    providers.append(dict(GREXLABS_FREE_PROVIDER))

    LIVE_CATALOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LIVE_CATALOG_FILE.write_text(
        json.dumps({
            "providers": providers,
            "models_by_provider": models_by_provider,
            "refreshed_at": __import__("datetime").datetime.now().astimezone().isoformat(),
            "source": [MODELS_DEV_URL, OPENROUTER_MODELS_URL, GREXLABS_MODELS_URL, KILO_MODELS_URL, LLM7_MODELS_URL],
        }, ensure_ascii=False),
        encoding="utf-8",
    )
    load_catalog.cache_clear()
    return len(providers), sum(len(v) for v in models_by_provider.values())


@lru_cache(maxsize=1)
def load_catalog() -> dict:
    try:
        data = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("providers"), list):
            data = {"providers": [], "models_by_provider": {}, "counts": {}}
    except (OSError, json.JSONDecodeError):
        data = {"providers": [], "models_by_provider": {}, "counts": {}}

    providers = {
        str(p.get("slug", "")).casefold(): p
        for p in data.get("providers", []) if isinstance(p, dict)
    }
    model_map = {
        str(k).casefold(): list(v)
        for k, v in data.get("models_by_provider", {}).items() if isinstance(v, list)
    }

    try:
        live = json.loads(LIVE_CATALOG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        live = {}
    for item in live.get("providers", []) if isinstance(live, dict) else []:
        if not isinstance(item, dict):
            continue
        slug = str(item.get("slug", "")).casefold()
        if not slug:
            continue
        if slug in providers:
            providers[slug].update({k: v for k, v in item.items() if v not in ("", None, [])})
        else:
            providers[slug] = item
    for slug, values in (live.get("models_by_provider", {}) if isinstance(live, dict) else {}).items():
        existing = model_map.setdefault(str(slug).casefold(), [])
        seen = {str(x).casefold() for x in existing}
        existing.extend(x for x in values if str(x).casefold() not in seen)

    # Always show curated keyless providers before the first online refresh.
    for slug, provider, fallbacks in (
        ("grexlabs-free", GREXLABS_FREE_PROVIDER, GREXLABS_FREE_FALLBACK_MODELS),
        ("kilo-free", KILO_FREE_PROVIDER, KILO_FREE_FALLBACK_MODELS),
        ("llm7-free", LLM7_FREE_PROVIDER, LLM7_FREE_FALLBACK_MODELS),
    ):
        providers.setdefault(slug, dict(provider))
        fallback = model_map.setdefault(slug, [])
        seen = {str(x).casefold() for x in fallback}
        fallback.extend(model for model in fallbacks if model.casefold() not in seen)

    data["providers"] = list(providers.values())
    data["models_by_provider"] = model_map
    data["counts"] = {
        "providers": len(providers),
        "provider_model_offers": sum(len(v) for v in model_map.values()),
    }
    data["refreshed_at"] = live.get("refreshed_at") if isinstance(live, dict) else None
    return data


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
        "grexlabs-free", "kilo-free", "llm7-free", "openrouter", "openai", "anthropic",
        "google-ai-studio", "groq", "deepseek", "together", "fireworks", "cerebras"
    } else 1, pair[0].casefold()))
    return rows[:max(1, int(limit))]


def search_models(provider_slug: str, query: str = "", limit: int = 100) -> list[tuple[str, str]]:
    key = str(provider_slug or "").strip().casefold()
    models = load_catalog().get("models_by_provider", {}).get(key, [])
    q = str(query or "").strip().casefold()
    matches = [str(model) for model in models if not q or q in str(model).casefold()]
    return [(model, model) for model in matches[:max(1, int(limit))]]


def catalog_stats() -> tuple[int, int]:
    data = load_catalog()
    return len(data.get("providers", [])), sum(
        len(v) for v in data.get("models_by_provider", {}).values()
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
