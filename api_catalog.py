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
GREXLABS_MODELS_URL = "https://www.grexlabs.in/api/v1/models"
GREXLABS_BASE_URL = "https://www.grexlabs.in/api/v1"
KILO_MODELS_URL = "https://ai-gateway.kilo.ai/api/v1/models"
KILO_BASE_URL = "https://ai-gateway.kilo.ai/api/v1"
BLOCKRUN_MODELS_URL = "https://blockrun.ai/api/v1/models"
BLOCKRUN_BASE_URL = "https://blockrun.ai/api/v1"
AI_HORDE_MODELS_URL = "https://oai.aihorde.net/v1/models"
AI_HORDE_BASE_URL = "https://oai.aihorde.net/v1"
BLOCKRUN_FREE_PROVIDER = {
    "id": "blockrun-free", "slug": "blockrun-free",
    "name": "BlockRun",
    "category": "Free keyless AI",
    "website": "https://blockrun.ai/free",
    "api_base_url": BLOCKRUN_BASE_URL,
    "openai_compatible": True, "key_required": False,
    "notes": "Wyłącznie modele z billing_mode=free. Bez klucza i portfela; limity IP 10/min i 100/h. Dostępność modeli zmienia się.",
}
AI_HORDE_FREE_PROVIDER = {
    "id": "ai-horde-free", "slug": "ai-horde-free",
    "name": "AI Horde (anonimowo, kolejka społecznościowa)",
    "category": "Free keyless AI",
    "website": "https://aihorde.net/",
    "api_base_url": AI_HORDE_BASE_URL,
    "openai_compatible": True, "key_required": False,
    "notes": "Bezpłatne modele społecznościowe. Bez konta i własnego klucza; odpowiedzi mogą czekać w kolejce. Wysyłany jest anonimowy identyfikator 0000000000.",
}
GREXLABS_FREE_PROVIDER = {
    "id": "grexlabs-free",
    "slug": "grexlabs-free",
    "name": "GrexLabs (bez klucza API)",
    "category": "Free keyless AI",
    "website": "https://grexlabs.in/models",
    "api_base_url": GREXLABS_BASE_URL,
    "openai_compatible": True,
    "key_required": False,
    "notes": "Wyłącznie modele z końcówką :free i auto:free. Limit zależy od IP.",
}
GREXLABS_FREE_FALLBACK_MODELS = [
    "auto:free",
]
KILO_FREE_PROVIDER = {
    "id": "kilo-free", "slug": "kilo-free",
    "name": "Kilo AI Gateway (bez klucza)",
    "category": "Free keyless AI",
    "website": "https://kilo.ai/docs/gateway/models-and-providers",
    "api_base_url": KILO_BASE_URL,
    "openai_compatible": True, "key_required": False,
    "notes": "Wyłącznie modele z końcówką :free. Anonimowy dostęp ma limity na adres IP.",
}
# Kilo model availability changes. Do not invent fallback IDs when its live
# public catalogue cannot be reached; the UI will ask the user to refresh it.
KILO_FREE_FALLBACK_MODELS: list[str] = []


def _read_json_url(url: str, timeout: int = 12) -> dict:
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

    # BlockRun publishes a live model catalogue with explicit billing_mode.
    # Keep only currently available chat models marked exactly as free.
    blockrun_models = []
    try:
        blockrun = _read_json_url(BLOCKRUN_MODELS_URL)
        rows = blockrun.get("data", [])
        blockrun_models = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
            and row.get("billing_mode") == "free"
            and row.get("available", True) is not False
            and ("chat" in row.get("categories", ["chat"]))
        }, key=str.casefold)
    except Exception:
        blockrun_models = []
    models_by_provider["blockrun-free"] = blockrun_models
    if blockrun_models:
        providers.append(dict(BLOCKRUN_FREE_PROVIDER))

    # AI Horde exposes an OpenAI-compatible chat front. Its live /models
    # endpoint lists only models currently served by online volunteer workers.
    horde_models = []
    try:
        horde = _read_json_url(AI_HORDE_MODELS_URL)
        rows = horde.get("data", [])
        horde_models = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
            and ":" not in str(row["id"])
            and int((row.get("x_horde") or {}).get("workers", 1) or 0) > 0
        }, key=str.casefold)
    except Exception:
        horde_models = []
    models_by_provider["ai-horde-free"] = horde_models
    if horde_models:
        providers.append(dict(AI_HORDE_FREE_PROVIDER))

    # Kilo documents anonymous access for model IDs tagged :free.
    kilo_models = []
    try:
        kilo = _read_json_url(KILO_MODELS_URL)
        rows = kilo.get("data", [])
        kilo_models = sorted({
            str(row.get("id")) for row in rows
            if isinstance(row, dict) and row.get("id")
            and (row.get("isFree") is True or str(row["id"]).endswith(":free"))
            and "text" in (row.get("architecture") or {}).get("input_modalities", ["text"])
            and "text" in (row.get("architecture") or {}).get("output_modalities", ["text"])
        }, key=str.casefold)
    except Exception:
        kilo_models = []
    if not kilo_models:
        kilo_models = list(KILO_FREE_FALLBACK_MODELS)
    models_by_provider["kilo-free"] = kilo_models
    if kilo_models:
        providers.append(dict(KILO_FREE_PROVIDER))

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
            "source": [MODELS_DEV_URL, OPENROUTER_MODELS_URL, GREXLABS_MODELS_URL, KILO_MODELS_URL, BLOCKRUN_MODELS_URL, AI_HORDE_MODELS_URL],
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
        for p in data.get("providers", [])
        if isinstance(p, dict) and str(p.get("slug", "")).casefold() not in {"chipotle", "llm7-free"}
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
        if not slug or slug in {"chipotle", "llm7-free"}:
            continue
        if slug in providers:
            providers[slug].update({k: v for k, v in item.items() if v not in ("", None, [])})
        else:
            providers[slug] = item
    for slug, values in (live.get("models_by_provider", {}) if isinstance(live, dict) else {}).items():
        if str(slug).casefold() in {"chipotle", "llm7-free"}:
            continue
        # Live model lists are authoritative. Replacing (not appending) prevents
        # withdrawn models from lingering in the picker after a refresh.
        model_map[str(slug).casefold()] = [
            str(x) for x in values if isinstance(x, (str, int, float))
        ]

    # Keyless provider lists are authoritative only when fetched from their
    # own live model endpoints. Ignore old bundled snapshots for these slugs.
    live_model_map = live.get("models_by_provider", {}) if isinstance(live, dict) else {}
    for slug, provider, fallback in (
        ("grexlabs-free", GREXLABS_FREE_PROVIDER, GREXLABS_FREE_FALLBACK_MODELS),
        ("blockrun-free", BLOCKRUN_FREE_PROVIDER, []),
        ("kilo-free", KILO_FREE_PROVIDER, []),
        ("ai-horde-free", AI_HORDE_FREE_PROVIDER, []),
    ):
        # Never show a FREE provider with an empty live model list. GrexLabs
        # alone has one documented stable fallback ID for first launch.
        cached_models = live_model_map.get(slug, [])
        if slug == "kilo-free":
            cached_models = [
                m for m in cached_models
                if str(m).endswith(":free") or str(m).endswith("-free") or str(m) == "kilo-auto/free"
            ]
        elif slug == "grexlabs-free":
            cached_models = [
                m for m in cached_models
                if str(m) == "auto:free" or str(m).endswith(":free")
            ]
        if not cached_models:
            cached_models = list(fallback)
        if not cached_models:
            providers.pop(slug, None)
            model_map.pop(slug, None)
            continue
        # Curated provider URLs and no-key metadata override stale local caches.
        providers[slug] = dict(provider)
        model_map[slug] = cached_models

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
    if not key or key == "chipotle":
        return None
    for item in all_providers():
        if str(item.get("slug", "")).casefold() == key:
            return item
        if key in [str(alias).casefold() for alias in item.get("aliases", [])]:
            return item
    return None


def _supports_chat_completions(item: dict) -> bool:
    """Hide scraped web-app endpoints and providers with unsupported protocols."""
    slug = str(item.get("slug", "")).casefold()
    if slug in {"grexlabs-free", "kilo-free", "ai-horde-free", "blockrun-free"}:
        return True
    category = str(item.get("category", "")).casefold().strip()
    if category in {
        "no-auth", "web cookie", "web agent", "oauth", "search",
        "embeddings", "image / video", "audio",
    }:
        return False
    if not item.get("api_base_url"):
        return False
    if slug in {"anthropic", "claude", "google-ai-studio", "gemini", "google", "ollama", "ollama-cloud"}:
        return True
    return item.get("openai_compatible") is True


def search_providers(query: str = "", limit: int = 100) -> list[tuple[str, str]]:
    q = str(query or "").strip().casefold()
    rows = []
    catalog_models = load_catalog().get("models_by_provider", {})
    for item in all_providers():
        slug = str(item.get("slug", "")).casefold()
        if slug == "chipotle" or not _supports_chat_completions(item):
            continue
        # A provider is selectable only when at least one usable model exists.
        if not catalog_models.get(slug) and not item.get("popular_models"):
            continue
        notes = str(item.get("notes", "")).casefold()
        if "reverse-engineered sockjs" in notes or "amelia.chipotle.com" in str(item.get("api_base_url", "")).casefold():
            continue
        name = str(item.get("name", ""))
        slug = str(item.get("slug", ""))
        aliases = " ".join(str(x) for x in item.get("aliases", []))
        is_free = item.get("key_required") is False
        status_label = "FREE" if is_free else ""
        haystack = f"{name} {slug} {aliases} {item.get('category', '')} {status_label}".casefold()
        if not q or q in haystack:
            # Show FREE after the provider's name, not before it.
            display_name = f"{name} • FREE" if is_free else name
            rows.append((display_name, slug))
    priority = {
        "blockrun-free": 0,
        "grexlabs-free": 1,
        "kilo-free": 2,
        "ai-horde-free": 3,
    }
    rows.sort(key=lambda pair: (
        0 if pair[1] in priority else 1,
        priority.get(pair[1], 999),
        pair[0].casefold(),
    ))
    return rows[:max(1, int(limit))]


def search_models(provider_slug: str, query: str = "", limit: int = 100) -> list[tuple[str, str]]:
    key = str(provider_slug or "").strip().casefold()
    catalog = load_catalog()
    models = catalog.get("models_by_provider", {}).get(key, [])
    if not models:
        provider = next(
            (item for item in catalog.get("providers", [])
             if str(item.get("slug", "")).casefold() == key),
            None,
        )
        models = provider.get("popular_models", []) if isinstance(provider, dict) else []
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
    if slug == "ai-horde-free":
        return "aihorde"
    if slug in {"anthropic", "claude"}:
        return "anthropic"
    if slug in {"google-ai-studio", "gemini", "google"}:
        return "gemini"
    if slug in {"ollama", "ollama-cloud"}:
        return "ollama"
    return "openai-compatible"
