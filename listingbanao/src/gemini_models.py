"""Gemini models Google currently exposes for generateContent."""

import re

from google import genai

_BLOCKED_NAME_PARTS = (
    "embedding",
    "embed",
    "imagen",
    "veo",
    "aqa",
    "tts",
    "live",
    "robotics",
    "gemma",
)


def model_id(name: str) -> str:
    cleaned = (name or "").strip()
    if cleaned.startswith("models/"):
        cleaned = cleaned.split("/", 1)[1]
    return cleaned


def is_listing_model(name: str, actions: list[str] | None) -> bool:
    """True for Gemini models that can generate listing text."""
    mid = model_id(name).lower()
    if not mid.startswith("gemini"):
        return False
    if any(part in mid for part in _BLOCKED_NAME_PARTS):
        return False
    normalized = {str(action).lower().replace("_", "") for action in (actions or [])}
    return "generatecontent" in normalized


def sort_models_newest_first(model_ids: list[str]) -> list[str]:
    def sort_key(mid: str) -> tuple:
        numbers = tuple(int(n) for n in re.findall(r"\d+", mid)[:4])
        return (numbers, mid)

    return sorted(set(model_ids), key=sort_key, reverse=True)


def fetch_supported_models(api_key: str) -> list[str]:
    """Ask Google which Gemini models this key can use right now."""
    client = genai.Client(api_key=api_key)
    found: list[str] = []
    for model in client.models.list():
        name = getattr(model, "name", "") or ""
        actions = list(getattr(model, "supported_actions", None) or [])
        if is_listing_model(name, actions):
            found.append(model_id(name))
    return sort_models_newest_first(found)
