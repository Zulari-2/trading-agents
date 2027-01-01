"""Shared helpers. All paths are repo-relative so code works locally and in Actions."""
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_json(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_json(path, obj) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_yaml(path) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def age_minutes(iso: str) -> float:
    return (datetime.now(timezone.utc) - parse_iso(iso)).total_seconds() / 60.0


def today_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")
