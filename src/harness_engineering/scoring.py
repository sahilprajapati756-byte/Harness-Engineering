"""Weighted totals and decision rules, computed exactly.

Decimal arithmetic is used so that a total of 3.8 is 3.8, not 3.7999999999,
which matters when a threshold sits right on the boundary.
"""

from __future__ import annotations

import operator
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, Mapping, Optional

from .config import Config

_OPS = {
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
    "==": operator.eq,
    "!=": operator.ne,
}


@dataclass
class Decision:
    total: Decimal
    label: str
    rule_index: Optional[int]  # None when the fallback applied

    def as_dict(self) -> Dict[str, Any]:
        return {"total": float(self.total), "decision": self.label, "rule": self.rule_index}


def weighted_total(cfg: Config, scores: Mapping[str, int]) -> Decimal:
    # Exact: weights are parsed from their decimal text, so no rounding happens here.
    total = sum((c.weight * Decimal(int(scores[c.id])) for c in cfg.criteria), Decimal("0"))
    return total


def evaluate(cond: Mapping[str, Any], values: Mapping[str, Decimal]) -> bool:
    if "all" in cond:
        return all(evaluate(c, values) for c in cond["all"])
    if "any" in cond:
        return any(evaluate(c, values) for c in cond["any"])
    left = values[cond["left"]]
    right = Decimal(str(cond["right"]))
    return _OPS[cond["op"]](left, right)


def decide(cfg: Config, scores: Mapping[str, int]) -> Decision:
    """Apply the ordered decision rules; the first rule that matches wins."""
    total = weighted_total(cfg, scores)
    values: Dict[str, Decimal] = {cid: Decimal(int(scores[cid])) for cid in cfg.criterion_ids}
    values["total"] = total
    for i, rule in enumerate(cfg.decisions):
        if evaluate(rule["when"], values):
            return Decision(total=total, label=rule["label"], rule_index=i)
    return Decision(total=total, label=cfg.fallback_decision, rule_index=None)


def describe_condition(cond: Mapping[str, Any]) -> str:
    """Human-readable form of a rule, used in reports and `harness-eng rules`."""
    if "all" in cond:
        return " and ".join(_wrap(describe_condition(c)) for c in cond["all"])
    if "any" in cond:
        return " or ".join(_wrap(describe_condition(c)) for c in cond["any"])
    return f"{cond['left']} {cond['op']} {cond['right']}"


def _wrap(text: str) -> str:
    return f"({text})" if (" and " in text or " or " in text) else text
