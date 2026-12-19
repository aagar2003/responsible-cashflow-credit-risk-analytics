"""Deterministic artifact serialization utility supporting frozen re-scoring (e.g., SYN-APP-08419)."""
import json
from pathlib import Path

def save_audit_record(record: dict, path: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
