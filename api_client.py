"""Multi-provider API client for 321 Code AI."""
from __future__ import annotations
import json
import urllib.error
import urllib.parse
import urllib.request
import time

def _post(url, payload, headers, timeout, retries=1):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": "321-Code-AI/1.1", "Connection": "close", **headers},
        method="POST",
    )
    attempts = max(1, int(retries) + 1)
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                raw = response.read().decode("utf-8", errors="replace")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise RuntimeError("API zwróciło nieprawidłowy JSON: " + raw[:500]) from exc
            if not isinstance(data, dict):
                raise RuntimeError("API zwróciło nieprawidłowy format odpowiedzi.")
            return data
        except urllib.error.HTTPError as exc:
            detail = exc.read(2000).decode("utf-8", errors="replace")
            message = f"HTTP {exc.code} przy POST {url}: {detail or exc.reason}"
            if exc.code == 429 or 500 <= exc.code < 600:
                if attempt + 1 < attempts:
                    time.sleep(min(2 ** attempt, 4))
                    continue
            raise RuntimeError(message) from exc
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if attempt + 1 >= attempts:
                reason = getattr(exc, "reason", exc)
                raise RuntimeError(f"Nie można połączyć z API ({url}): {reason}") from exc
            time.sleep(min(2 ** attempt, 4))
    raise RuntimeError("Nie udało się uzyskać odpowiedzi z API.")

def _text(value):
    if isinstance(value,str): return value
    if isinstance(value,list):
        out=[]
        for part in value:
            if isinstance(part,dict):
                if part.get("text"): out.append(str(part["text"]))
            elif part is not None: out.append(str(part))
        return "\n".join(out)
    return str(value or "")

def api_chat(base_url, model, api_key, messages, provider="openai-compatible", timeout=180, retries=2):
    provider=(provider or "openai-compatible").strip().lower().replace("_","-")
    base=base_url.strip().rstrip("/")
    if not base or not model: raise RuntimeError("Podaj Base URL i nazwę modelu.")
    msgs=[{"role":m.get("role","user"),"content":_text(m.get("content",""))}
          for m in messages if m.get("role") in ("system","user","assistant")]
    if provider in ("anthropic","claude"):
        url=base if base.endswith("/messages") else base+("/messages" if base.endswith("/v1") else "/v1/messages")
        system="\n\n".join(m["content"] for m in msgs if m["role"]=="system")
        payload={"model":model,"max_tokens":2048,"messages":[m for m in msgs if m["role"]!="system"]}
        if system: payload["system"]=system
        data=_post(url,payload,{"x-api-key":api_key,"anthropic-version":"2023-06-01"},timeout,retries)
        content=_text(data.get("content",[]))
    elif provider in ("gemini","google","google-gemini"):
        root=base if base.endswith(("/v1","/v1beta")) else base+"/v1beta"
        url=f"{root}/models/{urllib.parse.quote(model,safe=':/-')}:generateContent"
        if api_key: url+="?"+urllib.parse.urlencode({"key":api_key})
        sysmsg="\n\n".join(m["content"] for m in msgs if m["role"]=="system")
        contents=[{"role":"model" if m["role"]=="assistant" else "user","parts":[{"text":m["content"]}]}
                  for m in msgs if m["role"]!="system"]
        payload={"contents":contents,"generationConfig":{"temperature":0.4}}
        if sysmsg: payload["systemInstruction"]={"parts":[{"text":sysmsg}]}
        data=_post(url,payload,{},timeout,retries)
        candidates=data.get("candidates") or []
        content=_text(candidates[0].get("content",{}).get("parts",[])) if candidates else ""
    elif provider in ("ollama","ollama-native"):
        url=base if base.endswith("/api/chat") else base+"/api/chat"
        headers={"Authorization":"Bearer "+api_key} if api_key else {}
        data=_post(url,{"model":model,"messages":msgs,"stream":False,"options":{"temperature":0.4}},headers,timeout,retries)
        content=_text(data.get("message",{}).get("content",""))
    elif provider in ("aihorde", "ai-horde"):
        # AI Horde's OpenAI-compatible front accepts the shared anonymous key.
        # Anonymous requests are free but have the lowest queue priority.
        url=base if base.endswith("/chat/completions") else base+"/chat/completions"
        token=api_key.strip() if api_key and api_key.strip() else "0000000000"
        headers={"Authorization":"Bearer "+token,"X-Title":"321 Code AI"}
        data=_post(url,{"model":model,"messages":msgs,"temperature":0.4},headers,timeout,retries)
        choices=data.get("choices") or []
        content=_text(choices[0].get("message",{}).get("content","")) if choices else ""
    else:
        # OpenAI-compatible: OpenAI, OpenRouter, Groq, Together, DeepSeek,
        # Mistral, Fireworks, vLLM, llama.cpp and custom gateways.
        url=base if base.endswith("/chat/completions") else base+"/chat/completions"
        headers={"Authorization":"Bearer "+api_key} if api_key else {}
        data=_post(url,{"model":model,"messages":msgs,"temperature":0.4},headers,timeout,retries)
        choices=data.get("choices") or []
        content=_text(choices[0].get("message",{}).get("content","")) if choices else ""
    if not content.strip(): raise RuntimeError("API nie zwróciło tekstowej odpowiedzi. Sprawdź model i protokół.")
    return content

def check_api(base_url, model, api_key, provider="openai-compatible"):
    """Run a short real generation test without blocking a phone for 90 seconds."""
    return api_chat(
        base_url, model, api_key,
        [{"role": "user", "content": "Reply only: OK"}],
        provider=provider, timeout=40, retries=0
    )
