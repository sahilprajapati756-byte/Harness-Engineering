"""Compare two sets of scorecards, e.g. before and after a calibration lesson.

A proposed rule is only safe if it changes the decisions the reviewer wanted
changed and nothing else. This shows every change, expected or not.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .config import Config
from .report import evaluate_cards, load_scorecards


def _index(cfg: Config, folder: Path) -> Dict[str, Dict[str, Any]]:
    rows = evaluate_cards(cfg, load_scorecards(folder))
    out = {}
    for r in rows:
        card = r["card"]
        key = card.get("item_id") or r["path"].stem
        scores = {cid: (card.get("scores", {}).get(cid) or {}).get("score") for cid in cfg.criterion_ids}
        out[key] = {
            "label": card.get("label") or key,
            "decision": r["decision"]["decision"] if r["decision"] else "Needs attention",
            "total": r["decision"]["total"] if r["decision"] else None,
            "scores": scores,
        }
    return out


def compare(cfg: Config, old: Path, new: Path) -> Dict[str, Any]:
    a, b = _index(cfg, old), _index(cfg, new)
    changes: List[Dict[str, Any]] = []
    unchanged = 0
    for key in sorted(set(a) | set(b)):
        before, after = a.get(key), b.get(key)
        if before is None or after is None:
            changes.append(
                {
                    "item_id": key,
                    "label": (before or after)["label"],
                    "kind": "only_in_new" if before is None else "only_in_old",
                }
            )
            continue
        score_changes = {
            cid: [before["scores"][cid], after["scores"][cid]]
            for cid in cfg.criterion_ids
            if before["scores"][cid] != after["scores"][cid]
        }
        if before["decision"] != after["decision"] or score_changes:
            changes.append(
                {
                    "item_id": key,
                    "label": after["label"],
                    "kind": "decision_changed" if before["decision"] != after["decision"] else "scores_changed",
                    "decision": [before["decision"], after["decision"]],
                    "total": [before["total"], after["total"]],
                    "scores": score_changes,
                }
            )
        else:
            unchanged += 1
    return {"changes": changes, "unchanged": unchanged, "old": str(old), "new": str(new)}
