"""Remember which source files have already been processed.

Records are keyed by a SHA-256 hash of the file's bytes, not its name:
two different people can both upload ``resume.pdf``, and a revised résumé
can keep its old name. Files that failed stay eligible for the next run.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import Config

DONE_STATUSES = {"done", "skipped"}
VALID_STATUSES = {"done", "failed", "skipped"}


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def short_id(sha: str) -> str:
    return sha[:12]


def write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Ledger:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.path = cfg.ledger_path
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.data = {"version": 1, "items": {}}
        self.items: Dict[str, Dict[str, Any]] = self.data.setdefault("items", {})

    def save(self) -> None:
        write_json_atomic(self.path, self.data)

    def rel(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.cfg.root).as_posix()
        except ValueError:
            return str(path.resolve())

    def source_files(self) -> List[Path]:
        inbox = self.cfg.inbox
        if not inbox.is_dir():
            return []
        files = []
        for p in sorted(inbox.rglob("*")):
            if not p.is_file():
                continue
            if p.name.startswith((".", "~$")):
                continue
            if p.suffix.lower() not in self.cfg.extensions:
                continue
            files.append(p)
        return files

    def scan(self) -> List[Dict[str, Any]]:
        """Every source file with its state: new, revised, retry or done."""
        by_path = {rec.get("path"): sha for sha, rec in self.items.items()}
        out = []
        seen_hashes = set()
        for p in self.source_files():
            sha = file_sha256(p)
            rel = self.rel(p)
            rec = self.items.get(sha)
            if sha in seen_hashes:
                state = "duplicate"
            elif rec and rec.get("status") in DONE_STATUSES:
                state = "done"
            elif rec and rec.get("status") == "failed":
                state = "retry"
            elif rel in by_path and by_path[rel] != sha:
                state = "revised"
            else:
                state = "new"
            seen_hashes.add(sha)
            out.append({"id": short_id(sha), "sha256": sha, "path": rel, "state": state})
        return out

    def pending(self) -> List[Dict[str, Any]]:
        return [f for f in self.scan() if f["state"] in ("new", "revised", "retry")]

    def find(self, key: str) -> Optional[str]:
        """Resolve a full hash, a short id or a path to a full hash."""
        if key in self.items:
            return key
        matches = [sha for sha in self.items if sha.startswith(key)]
        if len(matches) == 1:
            return matches[0]
        return None

    def record(
        self,
        sha: str,
        path: str,
        status: str,
        report: Optional[str] = None,
        note: Optional[str] = None,
    ) -> Dict[str, Any]:
        if status not in VALID_STATUSES:
            raise ValueError(f"status must be one of {sorted(VALID_STATUSES)}")
        rec = self.items.get(sha, {"first_seen": now(), "attempts": 0})
        rec.update({"path": path, "status": status, "updated": now()})
        rec["attempts"] = int(rec.get("attempts", 0)) + 1
        if report:
            rec["report"] = report
        if note:
            rec["note"] = note
        self.items[sha] = rec
        return rec
