"""A one-line record of every run, so a quiet inbox and a broken workflow look different."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from .config import Config
from .ledger import now

STATUSES = ("reported", "no_new", "partial", "failed")


def add(cfg: Config, status: str, detail: str = "", counts: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}")
    entry: Dict[str, Any] = {"at": now(), "status": status}
    if detail:
        entry["detail"] = detail
    if counts:
        entry["counts"] = counts
    cfg.memory_dir.mkdir(parents=True, exist_ok=True)
    with cfg.runlog_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read(cfg: Config, last: int = 10) -> List[Dict[str, Any]]:
    if not cfg.runlog_path.exists():
        return []
    lines = [l for l in cfg.runlog_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for line in lines[-last:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"status": "unreadable", "detail": line[:200]})
    return out
