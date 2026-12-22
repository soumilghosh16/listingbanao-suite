import hashlib
import os
import subprocess
import sys


def machine_fingerprint() -> str:
    """Stable-ish hash for Windows license binding (not security-grade)."""
    parts: list[str] = [sys.platform]
    if sys.platform == "win32":
        try:
            out = subprocess.check_output(
                ["wmic", "csproduct", "get", "uuid"],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=5,
            )
            lines = [ln.strip() for ln in out.splitlines() if ln.strip() and ln.strip().lower() != "uuid"]
            if lines:
                parts.append(lines[0])
        except (subprocess.SubprocessError, FileNotFoundError):
            parts.append(os.environ.get("COMPUTERNAME", "unknown"))
    else:
        parts.append(os.environ.get("HOSTNAME", "unknown"))
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]
