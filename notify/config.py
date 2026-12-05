"""Settings from environment variables (and .env in the repo root).

Values are read at call time so tests and scripts can override them.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

load_dotenv(ROOT / ".env")


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def db_path() -> Path:
    path = Path(env("NOTIFY_DB", "data/notify.db"))
    return path if path.is_absolute() else ROOT / path


def mock_risk_path() -> Path:
    return DATA_DIR / "mock_risk.json"


def public_url() -> str:
    return env("PUBLIC_URL", "http://localhost:8000").rstrip("/")
