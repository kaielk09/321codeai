"""Reliable line-based chat mode for Android Termux and mobile keyboards."""
from __future__ import annotations

import getpass
import json
import os
from pathlib import Path

from api_catalog import (
    search_providers, get_provider, search_models, protocol_for_provider,
    refresh_live_catalog,
)
from api_client import api_chat, check_api

DATA_ROOT = Path(
    os.getenv("LOCALAPPDATA")
    or os.getenv("APPDATA")
    or os.getenv("XDG_DATA_HOME")
    or str(Path.home())
)
APP_DIR = DATA_ROOT / "321Code" / "data"
CONFIG_FILE = APP_DIR / "config.json"
HISTORY_FILE = APP_DIR / "chat_history.json"

SYSTEM_PROMPT = (
    "Jesteś 321 Code AI, asystentem programistycznym. Odpowiadaj po polsku, "
    "chyba że użytkownik poprosi inaczej. Podawaj kompletne, poprawne rozwiązania, "
    "wyjaśniaj ważne kroki i nie twierdź, że uruchomiłeś kod, jeśli tego nie zrobiłeś."
)


def _read_json(path: Path, fallback):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value
    except (OSError, json.JSONDecodeError):
        return fallback


def _write_json(path: Path, value) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _line():
    print("─" * 58)


def _refresh_catalog():
    print("\nPobieram aktualne listy dostawców i darmowych modeli...")
    try:
        providers, models = refresh_live_catalog()
        print(f"Gotowe: {providers} dostawców, {models:,} ofert modeli.")
    except Exception as exc:
        print(f"Nie udało się odświeżyć katalogu: {exc}")
        print("Używam zapisanej listy. Możesz ponowić odświeżanie później.")


def _choose_from_list(items, prompt, show=24):
    if not items:
        return None
    current = list(items)
    while True:
        print()
        for index, item in enumerate(current[:show], 1):
            label = item[0] if isinstance(item, tuple) else str(item)
            print(f"  {index:>2}. {label}")
        if len(current) > show:
            print(f"  ... {len(current) - show} kolejnych — wpisz fragment nazwy, aby wyszukać.")
        answer = input(prompt).strip()
        if answer.lower() in {"q", "quit", "exit", "wyjscie"}:
            return None
        if answer.lower() in {"r", "refresh", "odswiez"}:
            return "__REFRESH__"
        if answer.isdigit():
            index = int(answer) - 1
            if 0 <= index < min(len(current), show):
                return current[index]
            print("Nie ma takiego numeru.")
            continue
        if isinstance(current[0], tuple):
            needle = answer.casefold()
            matches = [item for item in current if needle in item[0].casefold() or needle in item[1].casefold()]
        else:
            needle = answer.casefold()
            matches = [item for item in current if needle in str(item).casefold()]
        if matches:
            current = matches
        else:
            print("Nie znaleziono. Spróbuj innego fragmentu nazwy.")


def _choose_provider():
    while True:
        providers = search_providers("", 2000)
        if not providers:
            print("Brak dostawców z potwierdzoną listą modeli. Odśwież katalog.")
            if input("Odświeżyć teraz? [T/n] ").strip().lower() not in {"n", "nie"}:
                _refresh_catalog()
                continue
            return None
        print("\nDOSTAWCY AI  •  FREE NA POCZĄTKU LISTY")
        print("Wybierz numer albo wpisz fragment nazwy. R = odśwież, Q = wyjdź.")
        selected = _choose_from_list(providers, "Dostawca › ")
        if selected == "__REFRESH__":
            _refresh_catalog()
            continue
        return selected


def _choose_model(slug: str):
    while True:
        models = search_models(slug, "", 1000)
        if not models:
            print("Ten dostawca nie ma teraz dostępnych modeli na liście. Wybierz innego.")
            return None
        print("\nMODELE DOSTAWCY")
        print("Wybierz numer albo wpisz fragment ID modelu. Q = wróć.")
        selected = _choose_from_list(models, "Model › ", show=30)
        if selected == "__REFRESH__":
            _refresh_catalog()
            continue
        return selected


def configure_connection():
    while True:
        selected_provider = _choose_provider()
        if not selected_provider:
            return None
        _, slug = selected_provider
        vendor = get_provider(slug)
        if not vendor:
            print("Nie udało się odczytać danych dostawcy.")
            continue

        selected_model = _choose_model(slug)
        if not selected_model:
            continue
        _, model = selected_model
        free = vendor.get("key_required") is False
        key = ""
        if not free:
            print("Klucz API wpisz prywatnie — nie wysyłaj go nikomu.")
            try:
                key = getpass.getpass("Klucz API (wpis nie będzie wyświetlany) › ").strip()
            except Exception:
                key = input("Klucz API › ").strip()

        base_url = str(vendor.get("api_base_url") or "").strip()
        protocol = protocol_for_provider(vendor)
        print(f"\nTestuję {vendor.get('name', slug)} / {model} ...")
        try:
            answer = check_api(base_url, model, key, protocol)
            config = {
                "source": "api",
                "connection_name": str(vendor.get("name", slug)),
                "api_vendor": slug,
                "base_url": base_url,
                "model": model,
                "api_key": key,
                "api_provider": protocol,
                "connection_ok": True,
                "model_path": "",
                "llama_server": "",
            }
            _write_json(CONFIG_FILE, config)
            print("Połączenie działa. Model odpowiedział.")
            if answer.strip():
                print("Test: " + answer.strip().replace("\n", " ")[:180])
            return config
        except Exception as exc:
            print("\nTest połączenia nie powiódł się:")
            print(str(exc)[:900])
            if input("Spróbować innego modelu/dostawcy? [T/n] ").strip().lower() in {"n", "nie"}:
                return None


def _load_history():
    value = _read_json(HISTORY_FILE, [])
    if not isinstance(value, list):
        return []
    return [
        {"role": item["role"], "content": str(item.get("content", ""))}
        for item in value[-40:]
        if isinstance(item, dict) and item.get("role") in {"user", "assistant"}
    ]


def _save_history(messages):
    clean = [
        {"role": item["role"], "content": str(item.get("content", ""))[:30000]}
        for item in messages[-40:]
        if item.get("role") in {"user", "assistant"}
    ]
    _write_json(HISTORY_FILE, clean)


def chat_loop(config):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(_load_history())
    print("\n321 CODE AI  •  CZAT")
    print(f"Dostawca: {config.get('connection_name', 'API')}")
    print(f"Model:    {config.get('model', '')}")
    _line()
    print("Pisz wiadomość i naciśnij Enter.")
    print("Komendy: /help  /clear  /provider  /exit")
    _line()

    while True:
        try:
            prompt = input("\nTy › ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nDo zobaczenia!")
            return
        if not prompt:
            continue
        command = prompt.casefold()
        if command in {"/exit", "/quit", "exit", "quit"}:
            print("Do zobaczenia!")
            return
        if command == "/help":
            print("/clear — nowa rozmowa\n/provider — zmień dostawcę lub model\n/exit — zamknij czat")
            continue
        if command == "/clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            _save_history([])
            print("Historia rozmowy wyczyszczona.")
            continue
        if command == "/provider":
            new_config = configure_connection()
            if new_config:
                config.update(new_config)
                messages = [{"role": "system", "content": SYSTEM_PROMPT}]
                print(f"Połączono: {config['connection_name']} / {config['model']}")
            continue

        messages.append({"role": "user", "content": prompt})
        print("\n321 Code AI › ", end="", flush=True)
        try:
            answer = api_chat(
                config["base_url"], config["model"], config.get("api_key", ""),
                messages[-24:], provider=config.get("api_provider", "openai-compatible"),
                timeout=180, retries=1,
            )
            print(answer)
            messages.append({"role": "assistant", "content": answer})
            _save_history([m for m in messages if m["role"] != "system"])
        except Exception as exc:
            print("\nBłąd API: " + str(exc))
            print("Wiadomość pozostała w historii bieżącej sesji; możesz spróbować ponownie.")


def run_plain_mode():
    APP_DIR.mkdir(parents=True, exist_ok=True)
    print("\n╭────────────────────────────────────────────────────────╮")
    print("│                 321 CODE AI  •  TERMUX                 │")
    print("│             Tryb mobilny — wpisywanie tekstu           │")
    print("╰────────────────────────────────────────────────────────╯")

    _refresh_catalog()
    config = _read_json(CONFIG_FILE, {})
    if isinstance(config, dict) and config.get("connection_ok") and config.get("base_url") and config.get("model"):
        answer = input(
            f"\nUżyć zapisanego połączenia {config.get('connection_name', 'API')} "
            f"({config.get('model')})? [T/n] "
        ).strip().lower()
        if answer not in {"n", "nie"}:
            try:
                check_api(
                    config["base_url"], config["model"], config.get("api_key", ""),
                    config.get("api_provider", "openai-compatible"),
                )
                print("Zapisane połączenie działa.")
                chat_loop(config)
                return
            except Exception as exc:
                print("Zapisane połączenie nie działa: " + str(exc)[:500])

    config = configure_connection()
    if config:
        chat_loop(config)
    else:
        print("Nie skonfigurowano połączenia. Uruchom ponownie poleceniem: 321 CODE")
