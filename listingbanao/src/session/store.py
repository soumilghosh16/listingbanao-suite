import json
from datetime import datetime
from pathlib import Path

from config.settings import SESSIONS_DIR
from src.schema.models import SessionData


def new_session_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_session(session: SessionData) -> Path:
    path = SESSIONS_DIR / f"{session.session_id}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(session.model_dump(mode="json"), f, ensure_ascii=False, indent=2, default=str)
    return path


def load_session(session_id: str) -> SessionData:
    path = SESSIONS_DIR / f"{session_id}.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return SessionData.model_validate(data)


def list_sessions() -> list[str]:
    return sorted(
        [p.stem for p in SESSIONS_DIR.glob("*.json")],
        reverse=True,
    )
