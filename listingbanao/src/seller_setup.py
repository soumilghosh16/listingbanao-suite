"""License check and the seller's Gemini key, stored on this PC."""

import json
import os
import sys
from pathlib import Path

def seller_data_dir() -> Path:
    override = os.environ.get("LISTINGBANAO_DATA_DIR", "").strip()
    if override:
        return Path(override)
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    # Same folder the desktop launcher uses for license.json.
    return base / "ListingBanao" / "ListingBanao"


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def license_is_active() -> bool:
    data = _read_json(seller_data_dir() / "license.json")
    return bool(data.get("activation_token") and data.get("license_key"))


def load_gemini_key() -> str:
    data = _read_json(seller_data_dir() / "gemini.json")
    return str(data.get("api_key", "")).strip()


def _write_gemini(payload: dict) -> None:
    directory = seller_data_dir()
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "gemini.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )


def save_gemini_key(api_key: str) -> None:
    key = api_key.strip()
    if not key:
        raise ValueError("Gemini API key is empty.")
    existing = _read_json(seller_data_dir() / "gemini.json")
    _write_gemini({"api_key": key, "model": str(existing.get("model", "")).strip()})


def load_selected_model() -> str:
    data = _read_json(seller_data_dir() / "gemini.json")
    return str(data.get("model", "")).strip()


def save_selected_model(model: str) -> None:
    chosen = model.strip()
    if not chosen:
        raise ValueError("Gemini model is empty.")
    data = _read_json(seller_data_dir() / "gemini.json")
    data["model"] = chosen
    _write_gemini(data)


def clear_gemini_key() -> None:
    path = seller_data_dir() / "gemini.json"
    if path.is_file():
        path.unlink()
