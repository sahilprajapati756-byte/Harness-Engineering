"""Deterministic checks on one scorecard.

These are the checks that ordinary code does better than a model:
is every criterion scored, is each score on the allowed scale, does every
score above the minimum cite evidence, does each quote exist in the source,
and what do the weights and decision rules actually produce.

Whether a real quote *supports* the score it is attached to is a judgement
call, and is left to the verifier agent.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .config import Config
from .evidence import check_quotes
from .scoring import decide

ERROR = "error"
WARNING = "warning"


@dataclass
class Issue:
    severity: str
    code: str
    message: str
    criterion: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        d = {"severity": self.severity, "code": self.code, "message": self.message}
        if self.criterion:
            d["criterion"] = self.criterion
        return d


@dataclass
class CheckResult:
    issues: List[Issue] = field(default_factory=list)
    computed: Optional[Dict[str, Any]] = None
    source_sha256: Optional[str] = None

    @property
    def status(self) -> str:
        return "fail" if any(i.severity == ERROR for i in self.issues) else "pass"

    def as_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "issues": [i.as_dict() for i in self.issues],
            "computed": self.computed,
            "source_sha256": self.source_sha256,
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }


def _evidence_list(entry: Dict[str, Any]) -> List[str]:
    ev = entry.get("evidence", [])
    if isinstance(ev, str):
        return [ev] if ev.strip() else []
    if isinstance(ev, list):
        return [e for e in ev if isinstance(e, str) and e.strip()]
    return []


def check_scorecard(cfg: Config, card: Dict[str, Any], source_text: Optional[str]) -> CheckResult:
    result = CheckResult()
    add = result.issues.append

    if source_text is not None:
        result.source_sha256 = hashlib.sha256(source_text.encode("utf-8")).hexdigest()

    if not card.get("item_id"):
        add(Issue(ERROR, "missing_item_id", "scorecard has no 'item_id'"))

    scores = card.get("scores")
    if not isinstance(scores, dict):
        add(Issue(ERROR, "missing_scores", "scorecard has no 'scores' object"))
        return result

    for unknown in sorted(set(scores) - set(cfg.criterion_ids)):
        add(Issue(ERROR, "unknown_criterion", f"'{unknown}' is not a criterion in harness.json", unknown))

    numeric: Dict[str, int] = {}
    for c in cfg.criteria:
        entry = scores.get(c.id)
        if not isinstance(entry, dict) or "score" not in entry:
            add(Issue(ERROR, "missing_score", f"{c.id} ({c.name}) has no score", c.id))
            continue
        score = entry["score"]
        if isinstance(score, bool) or not isinstance(score, int) or score not in cfg.allowed_scores:
            add(Issue(ERROR, "invalid_score", f"{c.id} score {score!r} is not one of {cfg.allowed_scores}", c.id))
            continue
        numeric[c.id] = score

        quotes = _evidence_list(entry)
        if score > cfg.evidence_required_above and not quotes:
            add(
                Issue(
                    ERROR,
                    "missing_evidence",
                    f"{c.id} scored {score} with no quoted evidence. Quote the passage, or use "
                    f"{min(cfg.allowed_scores)} if the evidence is absent.",
                    c.id,
                )
            )
        if not str(entry.get("reason", "")).strip():
            add(Issue(WARNING, "missing_reason", f"{c.id} has no reason", c.id))

        if quotes:
            if source_text is None:
                add(Issue(WARNING, "quotes_unchecked", f"{c.id}: no source text given, quotes not checked", c.id))
            else:
                for q in check_quotes(quotes, source_text):
                    if not q.found:
                        add(Issue(ERROR, "quote_not_found", f"{c.id}: {q.reason}", c.id))

    if len(numeric) == len(cfg.criteria):
        decision = decide(cfg, numeric)
        result.computed = decision.as_dict()
        claimed_total = card.get("total")
        if claimed_total is not None:
            try:
                if abs(float(claimed_total) - float(decision.total)) > 0.005:
                    add(
                        Issue(
                            WARNING,
                            "total_mismatch",
                            f"scorecard says total {claimed_total}, the weights give {float(decision.total):.2f}. "
                            "The computed value is used.",
                        )
                    )
            except (TypeError, ValueError):
                add(Issue(WARNING, "total_mismatch", f"scorecard total {claimed_total!r} is not a number"))
        claimed = card.get("recommendation")
        if claimed and claimed != decision.label:
            add(
                Issue(
                    WARNING,
                    "decision_mismatch",
                    f"scorecard says {claimed!r}, the decision rules give {decision.label!r}. "
                    "The computed decision is used.",
                )
            )
    return result
