import json
from pathlib import Path
from typing import Set

SEEN_PATH = Path("seen_ids.json")

def load_seen_ids() -> Set[str]:
    if SEEN_PATH.exists():
        try:
            data = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
            return set(data if isinstance(data, list) else [])
        except Exception:
            return set()
    return set()

def save_seen_ids(ids: Set[str]) -> None:
    SEEN_PATH.write_text(json.dumps(sorted(list(ids)), indent=2), encoding="utf-8")
