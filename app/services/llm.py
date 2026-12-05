"""Optional Google Gemini client (the LLM named in the base paper).

All AI features call this module first. When no GEMINI_API_KEY is configured,
or the request fails, callers fall back to the deterministic built-in analyzers,
so the application is fully functional offline. Uses only the standard library.
"""
import json
import logging
import re
import urllib.error
import urllib.request

from flask import current_app

log = logging.getLogger(__name__)

BUILTIN_ENGINE = "Built-in analyzer"
_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def is_enabled() -> bool:
    return bool(current_app.config.get("GEMINI_API_KEY"))


def engine_label() -> str:
    return f"Gemini ({current_app.config['GEMINI_MODEL']})" if is_enabled() else BUILTIN_ENGINE


def chat(messages: list[dict], system: str | None = None, json_mode: bool = False) -> str | None:
    """Send a conversation ([{role: user|assistant, content}]) and return the reply text, or None."""
    if not is_enabled():
        return None
    body = {
        "contents": [
            {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
            for m in messages
        ],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 2048},
    }
    if system:
        body["system_instruction"] = {"parts": [{"text": system}]}
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"

    request = urllib.request.Request(
        _ENDPOINT.format(model=current_app.config["GEMINI_MODEL"]),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": current_app.config["GEMINI_API_KEY"]},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=current_app.config["LLM_TIMEOUT_SECONDS"]) as response:
            payload = json.loads(response.read().decode("utf-8"))
        parts = payload["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except urllib.error.HTTPError as exc:
        log.warning("Gemini request failed with HTTP %s; using the built-in analyzer.", exc.code)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as exc:
        log.warning("Gemini request failed (%s); using the built-in analyzer.", type(exc).__name__)
    return None


def generate(prompt: str, system: str | None = None) -> str | None:
    return chat([{"role": "user", "content": prompt}], system=system)


def generate_json(prompt: str, system: str | None = None) -> dict | None:
    """Ask for a JSON object; returns None when the model is unavailable or replies with invalid JSON."""
    text = chat([{"role": "user", "content": prompt}], system=system, json_mode=True)
    if not text:
        return None
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        log.warning("Gemini returned invalid JSON; using the built-in analyzer.")
        return None
    return data if isinstance(data, dict) else None
