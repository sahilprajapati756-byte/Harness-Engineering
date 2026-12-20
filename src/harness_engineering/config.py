"""Load and validate a project's harness.json."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

CONFIG_NAME = "harness.json"

DEFAULT_EXTENSIONS = [".pdf", ".docx", ".txt", ".md"]
OPERATORS = {"<", "<=", ">", ">=", "==", "!="}


class ConfigError(Exception):
    """harness.json is missing or does not describe a usable harness."""


@dataclass
class Criterion:
    id: str
    name: str
    weight: Decimal
    guidance: str = ""


@dataclass
class Config:
    root: Path
    name: str
    item_label: str
    inbox: Path
    extensions: List[str]
    allowed_scores: List[int]
    evidence_required_above: int
    criteria: List[Criterion]
    decisions: List[Dict[str, Any]]
    fallback_decision: str
    report: Dict[str, Any] = field(default_factory=dict)
    raw: Dict[str, Any] = field(default_factory=dict)

    # Fixed project layout. Kept here so every command agrees on it.
    @property
    def work_dir(self) -> Path:
        return self.root / "work"

    @property
    def text_dir(self) -> Path:
        return self.work_dir / "text"

    @property
    def scorecard_dir(self) -> Path:
        return self.work_dir / "scorecards"

    @property
    def reports_dir(self) -> Path:
        return self.root / "reports"

    @property
    def memory_dir(self) -> Path:
        return self.root / "memory"

    @property
    def ledger_path(self) -> Path:
        return self.memory_dir / "ledger.json"

    @property
    def runlog_path(self) -> Path:
        return self.memory_dir / "runs.jsonl"

    @property
    def criterion_ids(self) -> List[str]:
        return [c.id for c in self.criteria]

    @property
    def decision_labels(self) -> List[str]:
        return [d["label"] for d in self.decisions] + [self.fallback_decision]


def find_root(start: Optional[Path] = None) -> Path:
    """Walk up from ``start`` until a folder containing harness.json is found."""
    here = (start or Path.cwd()).resolve()
    for folder in [here, *here.parents]:
        if (folder / CONFIG_NAME).is_file():
            return folder
    raise ConfigError(
        f"No {CONFIG_NAME} found in {here} or any parent folder. "
        "Run this inside a harness project, or create one with `harness-eng new`."
    )


def _validate_condition(cond: Any, where: str, criterion_ids: List[str]) -> None:
    if not isinstance(cond, dict):
        raise ConfigError(f"{where}: a condition must be an object")
    if "all" in cond or "any" in cond:
        key = "all" if "all" in cond else "any"
        parts = cond[key]
        if not isinstance(parts, list) or not parts:
            raise ConfigError(f"{where}: '{key}' must be a non-empty list")
        for i, part in enumerate(parts):
            _validate_condition(part, f"{where}.{key}[{i}]", criterion_ids)
        return
    missing = {"left", "op", "right"} - set(cond)
    if missing:
        raise ConfigError(f"{where}: condition is missing {sorted(missing)}")
    if cond["op"] not in OPERATORS:
        raise ConfigError(f"{where}: unknown operator {cond['op']!r}; use one of {sorted(OPERATORS)}")
    if cond["left"] != "total" and cond["left"] not in criterion_ids:
        raise ConfigError(f"{where}: 'left' must be 'total' or a criterion id, got {cond['left']!r}")
    if isinstance(cond["right"], bool) or not isinstance(cond["right"], (int, float)):
        raise ConfigError(f"{where}: 'right' must be a number")


def parse(data: Dict[str, Any], root: Path) -> Config:
    try:
        criteria_raw = data["criteria"]
        decisions = data["decisions"]
    except KeyError as exc:
        raise ConfigError(f"{CONFIG_NAME} is missing required key {exc}") from None

    if not isinstance(criteria_raw, list) or not criteria_raw:
        raise ConfigError("'criteria' must be a non-empty list")

    criteria: List[Criterion] = []
    seen = set()
    for i, c in enumerate(criteria_raw):
        try:
            cid, name, weight = c["id"], c["name"], c["weight"]
        except (KeyError, TypeError):
            raise ConfigError(f"criteria[{i}] needs 'id', 'name' and 'weight'") from None
        if cid in seen:
            raise ConfigError(f"criterion id {cid!r} is used twice")
        if cid == "total":
            raise ConfigError("'total' is reserved and cannot be a criterion id")
        seen.add(cid)
        criteria.append(Criterion(id=str(cid), name=str(name), weight=Decimal(str(weight)), guidance=c.get("guidance", "")))

    weight_sum = sum((c.weight for c in criteria), Decimal("0"))
    if abs(weight_sum - Decimal("1")) > Decimal("0.0001"):
        raise ConfigError(f"criterion weights must add up to 1, they add up to {weight_sum}")

    scale = data.get("scale", {})
    allowed = scale.get("allowed", [1, 3, 5])
    if not allowed or not all(isinstance(s, int) and not isinstance(s, bool) for s in allowed):
        raise ConfigError("scale.allowed must be a list of whole numbers")
    evidence_above = scale.get("evidence_required_above", min(allowed))

    if not isinstance(decisions, list) or not decisions:
        raise ConfigError("'decisions' must be a non-empty list")
    ids = [c.id for c in criteria]
    for i, d in enumerate(decisions):
        if "label" not in d or "when" not in d:
            raise ConfigError(f"decisions[{i}] needs 'label' and 'when'")
        _validate_condition(d["when"], f"decisions[{i}].when", ids)

    extensions = [e.lower() if e.startswith(".") else "." + e.lower() for e in data.get("extensions", DEFAULT_EXTENSIONS)]

    return Config(
        root=root,
        name=data.get("name", root.name),
        item_label=data.get("item_label", "item"),
        inbox=(root / data.get("inbox", "inbox")).resolve(),
        extensions=extensions,
        allowed_scores=sorted(allowed),
        evidence_required_above=int(evidence_above),
        criteria=criteria,
        decisions=decisions,
        fallback_decision=data.get("fallback_decision", "Needs human review"),
        report=data.get("report", {}),
        raw=data,
    )


def load(root: Optional[Path] = None) -> Config:
    root = find_root(root)
    path = root / CONFIG_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{path} is not valid JSON: {exc}") from None
    return parse(data, root)
