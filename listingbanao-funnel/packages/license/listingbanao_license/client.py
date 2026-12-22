import json
import os
from pathlib import Path

import httpx
from platformdirs import user_data_dir

from listingbanao_license.machine import machine_fingerprint

DATA_DIR = Path(user_data_dir("ListingBanao", "ListingBanao"))
LICENSE_FILE = DATA_DIR / "license.json"


def _api_base() -> str:
    return os.environ.get("LISTINGBANAO_API_URL", "http://localhost:8080").rstrip("/")


def load_cached_license() -> dict | None:
    if not LICENSE_FILE.exists():
        return None
    return json.loads(LICENSE_FILE.read_text(encoding="utf-8"))


def save_license(data: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LICENSE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def activate(email: str, license_key: str) -> dict:
    machine_hash = machine_fingerprint()
    res = httpx.post(
        f"{_api_base()}/api/license/activate",
        json={"email": email, "license_key": license_key, "machine_hash": machine_hash},
        timeout=30,
    )
    res.raise_for_status()
    payload = res.json()
    payload["machine_hash"] = machine_hash
    payload["license_key"] = license_key
    payload["email"] = email.lower().strip()
    save_license(payload)
    return payload


def ensure_activated() -> dict:
    cached = load_cached_license()
    if cached and cached.get("activation_token"):
        return cached
    raise RuntimeError("License not activated. Run listingbanao_desktop first.")


def record_listing_usage(count: int = 1) -> None:
    cached = load_cached_license()
    if not cached or not cached.get("license_key"):
        return
    httpx.post(
        f"{_api_base()}/api/license/usage",
        json={
            "license_key": cached.get("license_key", ""),
            "machine_hash": cached["machine_hash"],
            "count": count,
        },
        timeout=15,
    ).raise_for_status()
