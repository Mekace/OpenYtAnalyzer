"""Vision-only LLM provider clients, live vision model discovery, rate-limit handling, and fail-fast quota errors."""

from __future__ import annotations

import http.client
import json
import re
import ssl
import time
import urllib.parse
from typing import Any

from . import APP_NAME
from .config import DEFAULT_OLLAMA_URL, LANG_NAMES, PROVIDERS, USER_AGENT, norm_lang
from .youtube import CancelToken, VideoRecord

THUMBNAIL_SCHEMA = {"title": "thumbnail"}
PLAYBOOK_SCHEMA = {"title": "playbook"}
PREPUBLISH_SCHEMA = {"title": "prepublish"}

VISION_KEYWORDS = (
    "vl", "vision", "llava", "minicpm", "pixtral", "moondream", "bakllava",
    "gemma3", "gemma-3", "gemma4", "gemma-4", "llama-4", "llama4", "qwen3.5",
    "qwen3.6", "qwen3.8", "muse-spark", "internvl", "cogvlm", "phi-4-multimodal",
)


class FatalProviderError(RuntimeError):
    """Raised on auth, billing, or hard quota exhaustion errors to abort batch jobs immediately."""


class TransientRateLimitError(RuntimeError):
    """Raised on temporary HTTP 429/503 responses."""


def _http_request(
    method: str,
    url: str,
    headers: dict[str, str],
    body: bytes | None = None,
    timeout: float = 120.0,
    cancel_token: CancelToken | None = None,
) -> tuple[int, dict[str, str], str]:
    """Performs an HTTP/HTTPS request whose socket is registered for instant cancellation."""
    if cancel_token and cancel_token.is_set():
        raise InterruptedError("Cancelled")

    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query

    if parsed.scheme == "https":
        ctx = ssl.create_default_context()
        conn: http.client.HTTPConnection = http.client.HTTPSConnection(host, port or 443, timeout=timeout, context=ctx)
    else:
        conn = http.client.HTTPConnection(host, port or 80, timeout=timeout)

    if cancel_token:
        cancel_token.register_conn(conn)
    try:
        conn.request(method, path, body=body, headers=headers)
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8", errors="ignore")
        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, resp_headers, raw
    except Exception as exc:
        if cancel_token and cancel_token.is_set():
            raise InterruptedError("Cancelled") from exc
        raise
    finally:
        if cancel_token:
            cancel_token.register_conn(None)
        try:
            conn.close()
        except Exception:
            pass


def _extract_json_object(text: str) -> dict[str, Any] | None:
    text = text.strip()
    if not text:
        return None
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE).strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE).strip()
    for candidate in (cleaned, text):
        if not candidate:
            continue
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
        match = re.search(r"\{.*\}", candidate, flags=re.DOTALL)
        if match:
            try:
                obj = json.loads(match.group(0))
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                pass
    return None


def normalize_vision_dict(data: dict[str, Any]) -> dict[str, Any]:
    defaults: dict[str, Any] = {
        "has_face": False,
        "face_closeup": False,
        "face_emotion": "none",
        "has_text": False,
        "extracted_text": "",
        "word_count": 0,
        "text_repeats_title": "no_text",
        "focal_point_count": 1,
        "layout_type": "single_focus",
        "has_brand_or_logo": False,
        "detected_brands": "",
        "has_number_or_metric": False,
        "has_object_or_product": False,
        "has_arrow_or_highlight": False,
        "is_dark_theme": False,
        "background_complexity": "medium",
        "contrast_level": "medium",
        "dominant_colors": [],
        "hook_type": "none",
        "one_line_summary": "",
    }
    aliases = {
        "has_brand_or_logo": "has_brand_or_ai_logo",
        "has_number_or_metric": "has_chart_or_metric",
        "has_object_or_product": "has_ui_or_hardware",
    }
    out = dict(defaults)
    for key, default_val in defaults.items():
        raw_val = data.get(key)
        if raw_val is None and key in aliases:
            raw_val = data.get(aliases[key])
        if raw_val is None:
            continue
        if isinstance(default_val, bool):
            out[key] = bool(raw_val) if not isinstance(raw_val, str) else raw_val.strip().lower() in ("true", "1", "yes")
        elif isinstance(default_val, int):
            try:
                out[key] = int(raw_val)
            except (TypeError, ValueError):
                out[key] = default_val
        elif isinstance(default_val, list):
            if isinstance(raw_val, list):
                out[key] = [str(x).strip() for x in raw_val if str(x).strip()]
            elif isinstance(raw_val, str):
                out[key] = [x.strip() for x in raw_val.split(",") if x.strip()]
        else:
            out[key] = str(raw_val).strip()
    if out["extracted_text"] and out["word_count"] == 0:
        out["word_count"] = len(out["extracted_text"].split())
    return out


# ---------------------------------------------------------------------------
# Vision-only Model Discovery
# ---------------------------------------------------------------------------


def _is_ollama_vision_model(ollama_url: str, name: str) -> bool:
    low = name.lower()
    if any(k in low for k in VISION_KEYWORDS):
        return True
    try:
        status, _, raw = _http_request(
            "POST",
            ollama_url.rstrip("/") + "/api/show",
            {"Content-Type": "application/json"},
            json.dumps({"name": name}).encode("utf-8"),
            timeout=2.0,
        )
        if status == 200:
            info = json.loads(raw)
            caps = [str(c).lower() for c in (info.get("capabilities") or [])]
            if "vision" in caps:
                return True
            mi = info.get("model_info") or {}
            if any("vision" in str(k).lower() or "projector" in str(k).lower() for k in mi.keys()):
                return True
    except Exception:
        pass
    return False


def fetch_vision_models(
    provider: str,
    api_key: str = "",
    ollama_url: str = DEFAULT_OLLAMA_URL,
) -> dict[str, Any]:
    """Returns strictly vision-capable models separated into free and paid groups."""
    meta = PROVIDERS.get(provider)
    if not meta:
        return {"online": False, "free": [], "paid": [], "error": f"Unknown provider: {provider}"}

    if provider == "ollama":
        try:
            status, _, raw = _http_request("GET", ollama_url.rstrip("/") + "/api/tags", {}, timeout=3.0)
            if status != 200:
                return {"online": False, "free": [], "paid": [], "error": f"HTTP {status}"}
            data = json.loads(raw)
            models = [
                {"id": m["name"], "label": f"{m['name']} (Local Vision)"}
                for m in data.get("models", [])
                if m.get("name") and _is_ollama_vision_model(ollama_url, m["name"])
            ]
            return {"online": True, "free": models, "paid": [], "source": "live", "error": None}
        except Exception as exc:
            return {"online": False, "free": [], "paid": [], "source": "offline", "error": str(exc)}

    if provider == "openrouter":
        try:
            headers = {"User-Agent": USER_AGENT}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            status, _, raw = _http_request("GET", "https://openrouter.ai/api/v1/models", headers, timeout=8.0)
            if status == 200:
                data = json.loads(raw)
                free_list = [{"id": "openrouter/free", "label": "openrouter/free (Auto Free Vision)"}]
                paid_list = []
                for m in data.get("data", []):
                    mid = str(m.get("id") or "")
                    arch = m.get("architecture") or {}
                    modalities = arch.get("input_modalities") or []
                    mod_str = str(arch.get("modality") or "").lower()
                    if ("image" not in modalities) and ("image" not in mod_str):
                        continue
                    pricing = m.get("pricing") or {}
                    try:
                        p_in = float(pricing.get("prompt") or 0)
                        p_out = float(pricing.get("completion") or 0)
                    except (TypeError, ValueError):
                        p_in, p_out = 1.0, 1.0
                    is_free = mid.endswith(":free") or (p_in == 0.0 and p_out == 0.0)
                    entry = {"id": mid, "label": f"{m.get('name') or mid} ({mid})"}
                    (free_list if is_free else paid_list).append(entry)
                if len(free_list) > 1 or paid_list:
                    return {"online": True, "free": free_list[:60], "paid": paid_list[:80], "source": "live", "error": None}
        except Exception:
            pass

    if provider == "gemini" and api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models?key={urllib.parse.quote(api_key)}"
            status, _, raw = _http_request("GET", url, {"User-Agent": USER_AGENT}, timeout=8.0)
            if status == 200:
                data = json.loads(raw)
                free_list, paid_list = [], []
                skip_tokens = ("embedding", "aqa", "imagen", "veo", "tts", "audio", "robotics", "computer-use")
                for m in data.get("models", []):
                    if "generateContent" not in (m.get("supportedGenerationMethods") or []):
                        continue
                    mid = str(m.get("name") or "").replace("models/", "")
                    low = mid.lower()
                    if not (low.startswith("gemini-") or low.startswith("gemma-3") or low.startswith("gemma-4")):
                        continue
                    if any(tok in low for tok in skip_tokens):
                        continue
                    entry = {"id": mid, "label": f"{m.get('displayName') or mid} ({mid})"}
                    if "flash" in low or "gemma" in low:
                        free_list.append(entry)
                    else:
                        paid_list.append(entry)
                if free_list or paid_list:
                    return {"online": True, "free": free_list, "paid": paid_list, "source": "live", "error": None}
        except Exception:
            pass

    if provider == "openai" and api_key:
        try:
            headers = {"Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT}
            status, _, raw = _http_request("GET", "https://api.openai.com/v1/models", headers, timeout=8.0)
            if status == 200:
                data = json.loads(raw)
                vision_prefixes = ("gpt-4o", "gpt-4.1", "gpt-5", "o3", "o4-mini")
                exclude = ("audio", "realtime", "transcribe", "tts", "search", "instruct", "codex")
                paid_list = []
                for m in sorted(data.get("data", []), key=lambda x: x.get("id", "")):
                    mid = str(m.get("id") or "")
                    low = mid.lower()
                    if any(low.startswith(p) for p in vision_prefixes) and not any(ex in low for ex in exclude):
                        paid_list.append({"id": mid, "label": mid})
                if paid_list:
                    return {"online": True, "free": [], "paid": paid_list[:60], "source": "live", "error": None}
        except Exception:
            pass

    if provider == "anthropic" and api_key:
        try:
            headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "User-Agent": USER_AGENT}
            status, _, raw = _http_request("GET", "https://api.anthropic.com/v1/models", headers, timeout=8.0)
            if status == 200:
                data = json.loads(raw)
                paid_list = [
                    {"id": m["id"], "label": f"{m.get('display_name') or m['id']} ({m['id']})"}
                    for m in data.get("data", [])
                    if str(m.get("id") or "").startswith("claude-")
                ]
                if paid_list:
                    return {"online": True, "free": [], "paid": paid_list, "source": "live", "error": None}
        except Exception:
            pass

    if api_key and provider in ("groq", "sambanova"):
        try:
            headers = {"Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT}
            status, _, raw = _http_request("GET", meta["base_url"].rstrip("/") + "/models", headers, timeout=8.0)
            if status == 200:
                data = json.loads(raw)
                free_list, paid_list = [], []
                known_paid = {x["id"] for x in meta["paid"]}
                for m in sorted(data.get("data", []), key=lambda x: x.get("id", "")):
                    mid = str(m.get("id") or "")
                    low = mid.lower()
                    if not any(k in low for k in VISION_KEYWORDS):
                        continue
                    entry = {"id": mid, "label": mid}
                    (paid_list if mid in known_paid else free_list).append(entry)
                if free_list or paid_list:
                    return {"online": True, "free": free_list, "paid": paid_list, "source": "live", "error": None}
        except Exception:
            pass

    return {"online": bool(api_key), "free": meta["free"], "paid": meta["paid"], "source": "catalog", "error": None}


# ---------------------------------------------------------------------------
# Error Classification & Fail-Fast Quota Handling
# ---------------------------------------------------------------------------


def _classify_http_error(provider_label: str, status: int, headers: dict[str, str], body: str, attempt: int) -> tuple[bool, float, str]:
    """Returns (is_fatal, retry_wait_seconds, clean_message)."""
    low = body.lower()
    snippet = body.strip().replace("\n", " ")[:200]

    if status in (401, 402, 403):
        return True, 0.0, f"{provider_label} authentication/access error (HTTP {status}). Check your API key or billing. ({snippet})"

    hard_quota_markers = (
        "limit: 0",
        "insufficient_quota",
        "credit balance is too low",
        "quota exceeded for quota metric",
        "daily limit",
        "requests per day",
        "billing",
        "exceeded your current quota",
    )
    if status == 429 and any(m in low for m in hard_quota_markers):
        # Distinguish short RPM bursts ("retry in 5s") from hard daily/zero quota
        m_sec = re.search(r"retry in\s+([0-9]+(?:\.[0-9]+)?)s", low)
        if m_sec and "limit: 0" not in low and "billing" not in low and "daily" not in low:
            wait = min(30.0, max(2.0, float(m_sec.group(1)) + 1.0))
            if attempt < 2:
                return False, wait, f"{provider_label} RPM limit (429), waiting {int(wait)}s..."
        return True, 0.0, f"{provider_label} quota/limit exhausted (HTTP 429). Stopping job. ({snippet})"

    if status in (429, 503):
        if attempt >= 2:
            return True, 0.0, f"{provider_label} rate limit persisted after retries (HTTP {status}). Stopping job."
        ra = headers.get("retry-after")
        wait = 6.0 if attempt == 0 else 14.0
        if ra:
            try:
                wait = min(30.0, max(2.0, float(ra) + 1.0))
            except ValueError:
                pass
        return False, wait, f"{provider_label} rate limit ({status}), waiting {int(wait)}s..."

    return False, 0.0, f"{provider_label} HTTP {status}: {snippet}"


def _send_with_failfast(
    method: str,
    url: str,
    headers: dict[str, str],
    body: bytes,
    provider_label: str,
    timeout: float,
    cancel_token: CancelToken | None = None,
    on_wait=None,
) -> dict[str, Any]:
    for attempt in range(3):
        status, resp_headers, raw = _http_request(method, url, headers, body, timeout, cancel_token)
        if 200 <= status < 300:
            return json.loads(raw)
        is_fatal, wait_s, message = _classify_http_error(provider_label, status, resp_headers, raw, attempt)
        if is_fatal:
            raise FatalProviderError(message)
        if wait_s > 0:
            if on_wait:
                on_wait(message)
            if cancel_token:
                if cancel_token.wait(wait_s):
                    raise InterruptedError("Cancelled")
            else:
                time.sleep(wait_s)
            continue
        raise RuntimeError(message)
    raise FatalProviderError(f"{provider_label}: request failed after retries.")


# ---------------------------------------------------------------------------
# Provider Dispatchers
# ---------------------------------------------------------------------------


def call_ollama(
    ollama_url: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    images_b64: list[str] | None = None,
    disable_thinking: bool = True,
    cancel_token: CancelToken | None = None,
    timeout: float = 150.0,
) -> dict[str, Any]:
    url = ollama_url.rstrip("/") + "/api/chat"
    is_thinking_family = any(tok in model.lower() for tok in ("qwen3", "deepseek-r1", "qwq", "thinking"))

    def _build(num_predict: int, use_prefill: bool) -> dict[str, Any]:
        eff_prompt = f"/no_think\n{prompt}" if (disable_thinking and "qwen3" in model.lower()) else prompt
        user_msg: dict[str, Any] = {"role": "user", "content": eff_prompt}
        if images_b64:
            user_msg["images"] = images_b64
        messages: list[dict[str, Any]] = [user_msg]
        if use_prefill:
            messages.append({"role": "assistant", "content": "<think>\n</think>\n{"})
        body: dict[str, Any] = {
            "model": model,
            "stream": False,
            "think": not disable_thinking,
            "keep_alive": "10m",
            "options": {"temperature": 0.1, "num_ctx": 4096, "num_predict": num_predict},
            "messages": messages,
        }
        if not is_thinking_family:
            body["format"] = "json"
        return body

    attempts = [(1800, True), (3000, False)] if (is_thinking_family and disable_thinking) else [(2400, False)]
    last_reason, last_content = "unknown", ""

    for num_pred, use_prefill in attempts:
        payload = _build(num_pred, use_prefill)
        status, _, raw = _http_request("POST", url, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"), timeout, cancel_token)
        if status == 400 and "think" in payload:
            payload.pop("think", None)
            status, _, raw = _http_request("POST", url, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"), timeout, cancel_token)
        if status == 500 and "image input is not supported" in raw.lower():
            raise FatalProviderError(f"Ollama model '{model}' does not support vision/image input. Select a vision model (e.g. qwen3-vl:4b or gemma3:4b).")
        if not (200 <= status < 300):
            raise RuntimeError(f"Ollama HTTP {status}: {raw[:200]}")

        resp_data = json.loads(raw)
        msg_obj = resp_data.get("message") or {}
        content = (msg_obj.get("content") or "").strip()
        thinking = (msg_obj.get("thinking") or "").strip()
        last_reason = str(resp_data.get("done_reason") or "unknown")
        last_content = content

        if use_prefill and content and not content.lstrip().startswith("{"):
            content = "{" + content

        parsed = _extract_json_object(content) or (_extract_json_object(thinking) if thinking else None)
        if parsed is not None:
            return normalize_vision_dict(parsed) if schema is THUMBNAIL_SCHEMA else parsed

    raise RuntimeError(f"Local Ollama returned invalid/empty JSON (done_reason={last_reason}): {last_content[:140]}")


def call_anthropic(
    api_key: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    images_b64: list[str] | None = None,
    cancel_token: CancelToken | None = None,
    on_wait=None,
) -> dict[str, Any]:
    if not api_key:
        raise FatalProviderError("Anthropic API key is missing. Add it in Settings -> API.")
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "User-Agent": USER_AGENT,
    }
    content_blocks: list[dict[str, Any]] = [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}}
        for b64 in (images_b64 or [])
    ]
    content_blocks.append({"type": "text", "text": prompt})
    payload = {
        "model": model,
        "max_tokens": 1600,
        "temperature": 0.1,
        "messages": [{"role": "user", "content": content_blocks}],
    }
    resp_data = _send_with_failfast("POST", url, headers, json.dumps(payload).encode("utf-8"), "Anthropic Claude", 120.0, cancel_token, on_wait)
    text = "\n".join(b.get("text", "") for b in (resp_data.get("content") or []) if b.get("type") == "text")
    parsed = _extract_json_object(text)
    if parsed is None:
        raise RuntimeError(f"Anthropic returned invalid JSON: {text[:160]}")
    return normalize_vision_dict(parsed) if schema is THUMBNAIL_SCHEMA else parsed


def call_gemini(
    api_key: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    images_b64: list[str] | None = None,
    disable_thinking: bool = True,
    cancel_token: CancelToken | None = None,
    on_wait=None,
) -> dict[str, Any]:
    if not api_key:
        raise FatalProviderError("Gemini API key is missing. Add it in Settings -> API.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    parts: list[dict[str, Any]] = [{"inline_data": {"mime_type": "image/jpeg", "data": b64}} for b64 in (images_b64 or [])]
    parts.append({"text": prompt})
    gen_config: dict[str, Any] = {"temperature": 0.1, "responseMimeType": "application/json"}
    if disable_thinking and ("2.5" in model or "3." in model or "thinking" in model.lower()):
        gen_config["thinkingConfig"] = {"thinkingBudget": 0}
    payload = {"contents": [{"role": "user", "parts": parts}], "generationConfig": gen_config}
    headers = {"Content-Type": "application/json", "User-Agent": USER_AGENT}
    try:
        resp_data = _send_with_failfast("POST", url, headers, json.dumps(payload).encode("utf-8"), "Gemini API", 120.0, cancel_token, on_wait)
    except RuntimeError as exc:
        if "HTTP 400" in str(exc) and "thinkingConfig" in gen_config:
            gen_config.pop("thinkingConfig", None)
            resp_data = _send_with_failfast("POST", url, headers, json.dumps(payload).encode("utf-8"), "Gemini API", 120.0, cancel_token, on_wait)
        else:
            raise
    candidates = resp_data.get("candidates") or []
    text = "\n".join(p.get("text", "") for p in ((candidates[0].get("content") or {}).get("parts") or []) if isinstance(p, dict)) if candidates else ""
    parsed = _extract_json_object(text)
    if parsed is None:
        raise RuntimeError(f"Gemini returned invalid JSON: {text[:160]}")
    return normalize_vision_dict(parsed) if schema is THUMBNAIL_SCHEMA else parsed


def call_openai_compatible(
    provider: str,
    api_key: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    images_b64: list[str] | None = None,
    disable_thinking: bool = True,
    cancel_token: CancelToken | None = None,
    on_wait=None,
) -> dict[str, Any]:
    meta = PROVIDERS[provider]
    if not api_key:
        raise FatalProviderError(f"{meta['name']} API key is missing. Add it in Settings -> API.")
    url = meta["base_url"].rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT}
    if provider == "openrouter":
        headers["HTTP-Referer"] = "http://localhost:8765"
        headers["X-Title"] = APP_NAME

    user_content: Any = (
        [{"type": "text", "text": prompt}] + [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}} for b64 in images_b64]
        if images_b64
        else prompt
    )
    payload: dict[str, Any] = {
        "model": model,
        "temperature": 0.1,
        "max_tokens": 1600,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": user_content}],
    }
    if disable_thinking:
        if provider == "openrouter":
            payload["reasoning"] = {"effort": "none", "exclude": True}
        elif provider == "groq" and "qwen" in model.lower():
            payload["reasoning_effort"] = "none"

    try:
        resp_data = _send_with_failfast("POST", url, headers, json.dumps(payload).encode("utf-8"), meta["name"], 120.0, cancel_token, on_wait)
    except RuntimeError as exc:
        if "HTTP 400" in str(exc):
            payload.pop("response_format", None)
            payload.pop("reasoning", None)
            payload.pop("reasoning_effort", None)
            resp_data = _send_with_failfast("POST", url, headers, json.dumps(payload).encode("utf-8"), meta["name"], 120.0, cancel_token, on_wait)
        else:
            raise

    choices = resp_data.get("choices") or []
    msg_obj = (choices[0].get("message") or {}) if choices else {}
    content = str(msg_obj.get("content") or "").strip()
    reasoning = str(msg_obj.get("reasoning") or msg_obj.get("reasoning_content") or "").strip()
    parsed = _extract_json_object(content) or (_extract_json_object(reasoning) if reasoning else None)
    if parsed is None:
        raise RuntimeError(f"{meta['name']} returned invalid JSON: {content[:160]}")
    return normalize_vision_dict(parsed) if schema is THUMBNAIL_SCHEMA else parsed


def call_llm(
    provider: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    image_b64: str | None = None,
    images_b64: list[str] | None = None,
    api_key: str = "",
    ollama_url: str = DEFAULT_OLLAMA_URL,
    disable_thinking: bool = True,
    cancel_token: CancelToken | None = None,
    on_wait=None,
) -> dict[str, Any]:
    imgs = images_b64 if images_b64 is not None else ([image_b64] if image_b64 else None)
    if provider == "ollama":
        return call_ollama(ollama_url, model, prompt, schema, imgs, disable_thinking, cancel_token)
    if provider == "anthropic":
        return call_anthropic(api_key, model, prompt, schema, imgs, cancel_token, on_wait)
    if provider == "gemini":
        return call_gemini(api_key, model, prompt, schema, imgs, disable_thinking, cancel_token, on_wait)
    if provider in ("openai", "openrouter", "groq", "sambanova"):
        return call_openai_compatible(provider, api_key, model, prompt, schema, imgs, disable_thinking, cancel_token, on_wait)
    raise FatalProviderError(f"Unsupported provider: {provider}")


# ---------------------------------------------------------------------------
# Prompts & Pre-Publish Evaluation (1-by-1 reliable local path)
# ---------------------------------------------------------------------------


def build_vision_prompt(video: VideoRecord, lang: str = "en") -> str:
    target_lang = LANG_NAMES[norm_lang(lang)]
    return (
        "Analyze this YouTube thumbnail and title objectively for any niche. "
        "Output ONLY one valid JSON object with these exact keys:\n"
        "{\n"
        '  "has_face": true/false,\n'
        '  "face_closeup": true/false,\n'
        '  "face_emotion": "none|shocked|excited|happy|serious|confused|skeptical|neutral",\n'
        '  "has_text": true/false,\n'
        '  "extracted_text": "exact visible text or empty string",\n'
        '  "word_count": 0,\n'
        '  "text_repeats_title": "no_text|repeats_title|complements_title|contradicts_or_teases",\n'
        '  "focal_point_count": 1,\n'
        '  "layout_type": "single_focus|split_comparison|face_plus_object|before_after|action_scene|text_heavy|collage_cluttered",\n'
        '  "has_brand_or_logo": true/false,\n'
        '  "detected_brands": "comma-separated visible brands/logos or empty string",\n'
        '  "has_number_or_metric": true/false,\n'
        '  "has_object_or_product": true/false,\n'
        '  "has_arrow_or_highlight": true/false,\n'
        '  "is_dark_theme": true/false,\n'
        '  "background_complexity": "clean|medium|cluttered",\n'
        '  "contrast_level": "high|medium|low",\n'
        f'  "dominant_colors": ["2-3 colors in {target_lang}"],\n'
        '  "hook_type": "curiosity_gap|proof_or_result|comparison_vs|warning_or_shock|challenge_or_story|tutorial_or_guide|news_or_reaction|list_or_ranking|none",\n'
        f'  "one_line_summary": "one concise sentence in {target_lang}"\n'
        "}\n\n"
        f"Channel: {video.channel_name}\nTitle: {video.title}\n"
    )


def evaluate_prepublish_candidates(
    title: str,
    candidates: list[dict[str, str]],
    provider: str,
    model: str,
    api_key: str = "",
    ollama_url: str = DEFAULT_OLLAMA_URL,
    disable_thinking: bool = True,
    lang: str = "en",
    playbook_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Scores 2-4 candidate thumbnails. Local Ollama evaluates 1 image per call for 100% reliability on 6GB VRAM."""
    target_lang = LANG_NAMES[norm_lang(lang)]
    context_str = ""
    if playbook_context and playbook_context.get("do_rules"):
        context_str = f"\nChannel Playbook:\n- Do: {playbook_context.get('do_rules', [])[:3]}\n- Avoid: {playbook_context.get('dont_rules', [])[:2]}\n"

    def _score_individually() -> dict[str, Any]:
        scored: list[dict[str, Any]] = []
        for idx, cand in enumerate(candidates):
            single_prompt = (
                f'Evaluate this single YouTube thumbnail candidate ("{cand["name"]}") for the video title: "{title}".\n'
                f"{context_str}"
                f"Write all feedback strictly in {target_lang}. Return ONLY one valid JSON object:\n"
                "{\n"
                '  "overall_score": 0-100,\n'
                '  "clarity": 0-100,\n'
                '  "contrast": 0-100,\n'
                '  "curiosity": 0-100,\n'
                '  "title_synergy": 0-100,\n'
                '  "mobile_readability": 0-100,\n'
                f'  "strengths": ["2 short points in {target_lang}"],\n'
                f'  "improvements": ["2 specific tweaks in {target_lang}"]\n'
                "}\n"
            )
            res = call_llm(
                provider=provider, model=model, prompt=single_prompt, schema=PREPUBLISH_SCHEMA,
                image_b64=cand["b64"], api_key=api_key, ollama_url=ollama_url, disable_thinking=disable_thinking,
            )
            scored.append({
                "index": idx,
                "name": cand["name"],
                "overall_score": int(res.get("overall_score") or 70),
                "clarity": int(res.get("clarity") or 70),
                "contrast": int(res.get("contrast") or 70),
                "curiosity": int(res.get("curiosity") or 70),
                "title_synergy": int(res.get("title_synergy") or 70),
                "mobile_readability": int(res.get("mobile_readability") or 70),
                "strengths": res.get("strengths") or [],
                "improvements": res.get("improvements") or [],
            })
        best = max(scored, key=lambda x: x["overall_score"])
        synth_prompt = (
            f'Video title: "{title}".\nScored candidates:\n{json.dumps(scored, ensure_ascii=False)}\n'
            f'Write a 2-sentence explanation in {target_lang} for why candidate #{best["index"] + 1} ("{best["name"]}") wins. '
            'Return ONLY JSON: {"winner_reason": "..."}'
        )
        try:
            synth = call_llm(provider=provider, model=model, prompt=synth_prompt, schema=PREPUBLISH_SCHEMA, api_key=api_key, ollama_url=ollama_url, disable_thinking=disable_thinking)
            reason = str(synth.get("winner_reason") or "")
        except Exception:
            reason = f"#{best['index'] + 1} ({best['name']}) achieved the highest overall score ({best['overall_score']}/100)."
        return {"winner_index": best["index"], "winner_reason": reason, "candidates": scored}

    # Always use reliable 1-by-1 evaluation for local Ollama; cloud models try multi-image first with 1-by-1 fallback.
    if provider == "ollama":
        return _score_individually()

    multi_prompt = (
        f'Compare these {len(candidates)} candidate YouTube thumbnails (index 0 to {len(candidates) - 1}) for video title: "{title}".\n'
        f"{context_str}"
        f"Write ALL text strictly in {target_lang}. Return ONLY one valid JSON object:\n"
        '{"winner_index": 0, "winner_reason": "...", "candidates": [{"index": 0, "overall_score": 85, "clarity": 85, '
        '"contrast": 85, "curiosity": 85, "title_synergy": 85, "mobile_readability": 85, "strengths": ["..."], "improvements": ["..."]}]}'
    )
    try:
        return call_llm(
            provider=provider, model=model, prompt=multi_prompt, schema=PREPUBLISH_SCHEMA,
            images_b64=[c["b64"] for c in candidates], api_key=api_key, ollama_url=ollama_url, disable_thinking=disable_thinking,
        )
    except FatalProviderError:
        raise
    except Exception:
        return _score_individually()
