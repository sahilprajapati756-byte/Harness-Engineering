#!/usr/bin/env python3
"""harness_kit: the exact checks of a harness, in one dependency-free file.

The model reads, judges and writes. This file does what should never depend on a
model: arithmetic and decision thresholds, checking that a quoted passage really
exists in the source, remembering which items were already processed, logging how
each run ended, and filling the same output template every time.

Copied into a project as harness/checks/harness_kit.py by the /harness plugin.
Python 3.8+, standard library only. Reading PDFs needs `pip install pypdf`.

Usage: python harness/checks/harness_kit.py <command> [--json]   (see --help)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import operator
import os
import re
import sys
import unicodedata
import zipfile
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from xml.etree import ElementTree

__version__ = "0.3.0"

DEFAULT_EXTENSIONS = [".pdf", ".docx", ".txt", ".md", ".eml"]
DATA_PLACEHOLDER = "/*HARNESS_DATA*/"
MIN_QUOTE_CHARS = 10


class KitError(Exception):
    """A problem the person can fix; printed without a traceback."""


# ---------------------------------------------------------------------------
# Project layout
# ---------------------------------------------------------------------------


class Project:
    def __init__(self, root: Path):
        self.root = root
        self.h = root / "harness"
        state_path = self.h / "state.json"
        self.state: Dict[str, Any] = {}
        if state_path.exists():
            try:
                self.state = json.loads(state_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                raise KitError(f"{state_path} is not valid JSON: {exc}") from None
        self._scoring: Optional["Scoring"] = None

    @classmethod
    def find(cls, start: Optional[Path] = None) -> "Project":
        here = (start or Path.cwd()).resolve()
        for folder in [here, *here.parents]:
            if (folder / "harness" / "state.json").exists() or (folder / "harness" / "checks").is_dir():
                return cls(folder)
        raise KitError(
            f"No harness found in {here} or its parents (looked for harness/state.json). "
            "Run this inside a project set up with /harness."
        )

    # paths
    @property
    def inbox(self) -> Path:
        return (self.root / self.state.get("inbox_path", "inbox")).resolve()

    @property
    def extensions(self) -> List[str]:
        exts = self.state.get("extensions", DEFAULT_EXTENSIONS)
        return [e.lower() if e.startswith(".") else "." + e.lower() for e in exts]

    text_dir = property(lambda self: self.h / "work" / "text")
    runs_dir = property(lambda self: self.h / "runs")
    reports_dir = property(lambda self: self.h / "reports")
    worklog_path = property(lambda self: self.h / "memory" / "work-log.json")
    runlog_path = property(lambda self: self.h / "memory" / "runs.jsonl")
    scoring_path = property(lambda self: self.h / "checks" / "scoring.json")

    @property
    def item_label(self) -> str:
        if self.scoring_path.exists():
            return self.scoring.item_label
        return self.state.get("item_label", "item")

    @property
    def scoring(self) -> "Scoring":
        if self._scoring is None:
            if not self.scoring_path.exists():
                raise KitError(f"{self.rel(self.scoring_path)} does not exist; this project has no scoring rules")
            try:
                data = json.loads(self.scoring_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                raise KitError(f"{self.scoring_path} is not valid JSON: {exc}") from None
            self._scoring = Scoring(data)
        return self._scoring

    def has_scoring(self) -> bool:
        return self.scoring_path.exists()

    def rel(self, p: Path) -> str:
        try:
            return p.resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return str(p.resolve())


def write_text_lf(path: Path, text: str) -> None:
    # Path.write_text only accepts newline= from Python 3.10
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    write_text_lf(tmp, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Scoring: criteria, weights and decision rules from harness/checks/scoring.json
# ---------------------------------------------------------------------------

_OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}


class Scoring:
    def __init__(self, data: Dict[str, Any]):
        try:
            raw_criteria = data["criteria"]
            self.decisions: List[Dict[str, Any]] = data["decisions"]
        except KeyError as exc:
            raise KitError(f"scoring.json is missing {exc}") from None
        if not isinstance(raw_criteria, list) or not raw_criteria:
            raise KitError("scoring.json: 'criteria' must be a non-empty list")
        self.criteria: List[Dict[str, Any]] = []
        seen = set()
        for i, c in enumerate(raw_criteria):
            if not isinstance(c, dict) or not {"id", "name", "weight"} <= set(c):
                raise KitError(f"scoring.json: criteria[{i}] needs id, name and weight")
            if c["id"] in seen or c["id"] == "total":
                raise KitError(f"scoring.json: criterion id {c['id']!r} is duplicated or reserved")
            seen.add(c["id"])
            self.criteria.append({"id": str(c["id"]), "name": str(c["name"]), "weight": Decimal(str(c["weight"]))})
        total_w = sum((c["weight"] for c in self.criteria), Decimal(0))
        if abs(total_w - 1) > Decimal("0.0001"):
            raise KitError(f"scoring.json: weights must add up to 1, they add up to {total_w}")
        scale = data.get("scale", {})
        self.allowed: List[int] = sorted(scale.get("allowed", [1, 3, 5]))
        if not self.allowed or not all(isinstance(s, int) and not isinstance(s, bool) for s in self.allowed):
            raise KitError("scoring.json: scale.allowed must be whole numbers")
        self.evidence_above: int = int(scale.get("evidence_required_above", self.allowed[0]))
        self.fallback: str = data.get("fallback_decision", "Needs human review")
        self.item_label: str = data.get("item_label", "item")
        self.title: str = data.get("title", "Report")
        self.decider: str = data.get("decider", "A person")
        if not isinstance(self.decisions, list) or not self.decisions:
            raise KitError("scoring.json: 'decisions' must be a non-empty list")
        for i, d in enumerate(self.decisions):
            if "label" not in d or "when" not in d:
                raise KitError(f"scoring.json: decisions[{i}] needs label and when")
            self._validate(d["when"], f"decisions[{i}].when")
        # Reading order for reports: best first. Defaults to the order given in "display_order",
        # else the rule order with any rejecting rule that appears first moved to the end.
        self.display_order: List[str] = data.get("display_order") or self._default_order()

    @property
    def ids(self) -> List[str]:
        return [c["id"] for c in self.criteria]

    @property
    def labels(self) -> List[str]:
        return [d["label"] for d in self.decisions] + [self.fallback]

    def _default_order(self) -> List[str]:
        labels = [d["label"] for d in self.decisions]
        # A first rule that fires on a low total ("total < x") is a rejection rule listed first
        # so it wins; it belongs at the end of a report.
        first = self.decisions[0]["when"]
        leaves = first.get("any", first.get("all", [first]))
        if any(isinstance(l, dict) and l.get("left") == "total" and l.get("op") in ("<", "<=") for l in leaves):
            labels = labels[1:] + labels[:1]
        return labels + [self.fallback]

    def _validate(self, cond: Any, where: str) -> None:
        if not isinstance(cond, dict):
            raise KitError(f"scoring.json {where}: must be an object")
        for key in ("all", "any"):
            if key in cond:
                if not isinstance(cond[key], list) or not cond[key]:
                    raise KitError(f"scoring.json {where}: '{key}' must be a non-empty list")
                for i, part in enumerate(cond[key]):
                    self._validate(part, f"{where}.{key}[{i}]")
                return
        if not {"left", "op", "right"} <= set(cond):
            raise KitError(f"scoring.json {where}: needs left, op and right")
        if cond["op"] not in _OPS:
            raise KitError(f"scoring.json {where}: unknown operator {cond['op']!r}")
        if cond["left"] != "total" and cond["left"] not in self.ids:
            raise KitError(f"scoring.json {where}: left must be 'total' or a criterion id, got {cond['left']!r}")
        if isinstance(cond["right"], bool) or not isinstance(cond["right"], (int, float)):
            raise KitError(f"scoring.json {where}: right must be a number")

    def total(self, scores: Dict[str, int]) -> Decimal:
        # Exact decimal arithmetic: a total of 3.8 is 3.8, never 3.7999999.
        return sum((c["weight"] * Decimal(int(scores[c["id"]])) for c in self.criteria), Decimal(0))

    def _eval(self, cond: Dict[str, Any], values: Dict[str, Decimal]) -> bool:
        if "all" in cond:
            return all(self._eval(c, values) for c in cond["all"])
        if "any" in cond:
            return any(self._eval(c, values) for c in cond["any"])
        return _OPS[cond["op"]](values[cond["left"]], Decimal(str(cond["right"])))

    def decide(self, scores: Dict[str, int]) -> Dict[str, Any]:
        total = self.total(scores)
        values = {cid: Decimal(int(scores[cid])) for cid in self.ids}
        values["total"] = total
        for i, rule in enumerate(self.decisions):
            if self._eval(rule["when"], values):
                return {"total": float(total), "decision": rule["label"], "rule": i}
        return {"total": float(total), "decision": self.fallback, "rule": None}

    @staticmethod
    def describe(cond: Dict[str, Any]) -> str:
        for key, word in (("all", " and "), ("any", " or ")):
            if key in cond:
                parts = [Scoring.describe(c) for c in cond[key]]
                return word.join(f"({p})" if (" and " in p or " or " in p) else p for p in parts)
        return f"{cond['left']} {cond['op']} {cond['right']}"

    def rule_lines(self) -> List[str]:
        lines = [f"{d['label']} when {self.describe(d['when'])}" for d in self.decisions]
        return lines + [f"otherwise {self.fallback}"]


# ---------------------------------------------------------------------------
# Evidence: does a quoted passage really appear in the source?
# ---------------------------------------------------------------------------

_TRANSLATE = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"',
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-", "\u2212": "-",
    "\u00ad": "", "\u2022": " ", "\u25cf": " ", "\u00a0": " ",
})
_HYPHEN_BREAK = re.compile(r"(\w)-\s*\n\s*(\w)")
_SPACE = re.compile(r"\s+")
_ELLIPSIS = re.compile(r"\s*(?:\.\.\.|\[\s*\.\.\.\s*\])\s*")
_MARKUP = re.compile(r"[*_`#>]+")


def normalise(text: str) -> str:
    """Remove differences that do not change meaning: case, spacing, quote and dash styles,
    words split across a line break, and light Markdown emphasis."""
    text = unicodedata.normalize("NFKC", text).translate(_TRANSLATE)
    text = _HYPHEN_BREAK.sub(r"\1\2", text)
    text = _MARKUP.sub("", text)
    return _SPACE.sub(" ", text).strip().lower()


def find_quote(quote: Any, source_norm: str) -> Tuple[bool, str]:
    """Each fragment between '...' must appear in the source, in order."""
    if not isinstance(quote, str) or not quote.strip():
        return False, "empty quote"
    frags = [f.strip(" \"'") for f in _ELLIPSIS.split(normalise(quote))]
    frags = [f for f in frags if f]
    if not frags:
        return False, "empty quote"
    if sum(len(f) for f in frags) < MIN_QUOTE_CHARS:
        return False, f"too short to verify (under {MIN_QUOTE_CHARS} characters): {quote!r}"
    pos = 0
    for frag in frags:
        idx = source_norm.find(frag, pos)
        if idx < 0:
            return False, f"not found in source: {frag[:80]!r}"
        pos = idx + len(frag)
    return True, ""


def _evidence(entry: Any) -> List[str]:
    ev = entry.get("evidence", []) if isinstance(entry, dict) else []
    if isinstance(ev, str):
        ev = [ev]
    return [e for e in ev if isinstance(e, str) and e.strip()] if isinstance(ev, list) else []


def _all_evidence(obj: Any, path: str = "") -> List[Tuple[str, str]]:
    """Every string inside any 'evidence' list anywhere in a result (for projects without scores)."""
    out: List[Tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "review":
                continue
            if k == "evidence":
                for q in v if isinstance(v, list) else [v]:
                    if isinstance(q, str) and q.strip():
                        out.append((path or "result", q))
            else:
                out.extend(_all_evidence(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(_all_evidence(v, f"{path}[{i}]"))
    return out


# ---------------------------------------------------------------------------
# Checking one result
# ---------------------------------------------------------------------------


def check_result(project: Project, card: Dict[str, Any], source: Optional[str]) -> Dict[str, Any]:
    issues: List[Dict[str, Any]] = []

    def issue(sev: str, code: str, msg: str, crit: Optional[str] = None) -> None:
        d = {"severity": sev, "code": code, "message": msg}
        if crit:
            d["criterion"] = crit
        issues.append(d)

    source_norm = normalise(source) if source is not None else None
    computed = None

    if not card.get("item_id"):
        issue("error", "missing_item_id", "result has no 'item_id'")

    if project.has_scoring():
        sc = project.scoring
        scores = card.get("scores")
        if not isinstance(scores, dict):
            issue("error", "missing_scores", "result has no 'scores' object")
            scores = {}
        for unknown in sorted(set(scores) - set(sc.ids)):
            issue("error", "unknown_criterion", f"'{unknown}' is not a criterion in scoring.json", unknown)
        numeric: Dict[str, int] = {}
        for c in sc.criteria:
            cid = c["id"]
            entry = scores.get(cid)
            if not isinstance(entry, dict) or "score" not in entry:
                issue("error", "missing_score", f"{cid} ({c['name']}) has no score", cid)
                continue
            s = entry["score"]
            if isinstance(s, bool) or not isinstance(s, int) or s not in sc.allowed:
                issue("error", "invalid_score", f"{cid} score {s!r} is not one of {sc.allowed}", cid)
                continue
            numeric[cid] = s
            quotes = _evidence(entry)
            if s > sc.evidence_above and not quotes:
                issue("error", "missing_evidence",
                      f"{cid} scored {s} with no quoted evidence. Quote the passage, or use {sc.allowed[0]}.", cid)
            if not str(entry.get("reason", "")).strip():
                issue("warning", "missing_reason", f"{cid} has no reason", cid)
            for q in quotes:
                if source_norm is None:
                    issue("warning", "quotes_unchecked", f"{cid}: no source text, quote not checked", cid)
                    break
                ok, why = find_quote(q, source_norm)
                if not ok:
                    issue("error", "quote_not_found", f"{cid}: {why}", cid)
        if len(numeric) == len(sc.criteria):
            computed = sc.decide(numeric)
            claimed = card.get("total")
            if claimed is not None:
                try:
                    if abs(float(claimed) - computed["total"]) > 0.005:
                        issue("warning", "total_mismatch",
                              f"result says total {claimed}, the weights give {computed['total']:.2f}; the computed value is used")
                except (TypeError, ValueError):
                    issue("warning", "total_mismatch", f"result total {claimed!r} is not a number")
            if card.get("recommendation") and card["recommendation"] != computed["decision"]:
                issue("warning", "decision_mismatch",
                      f"result says {card['recommendation']!r}, the rules give {computed['decision']!r}; the computed decision is used")
    else:
        for where, q in _all_evidence(card):
            if source_norm is None:
                issue("warning", "quotes_unchecked", "no source text, quotes not checked")
                break
            ok, why = find_quote(q, source_norm)
            if not ok:
                issue("error", "quote_not_found", f"{where}: {why}")

    status = "fail" if any(i["severity"] == "error" for i in issues) else "pass"
    return {
        "status": status,
        "issues": issues,
        "computed": computed,
        "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest() if source is not None else None,
        "checked_at": now(),
    }


def source_text_for(project: Project, card: Dict[str, Any]) -> Optional[str]:
    rel = card.get("text")
    candidates = [project.root / rel] if rel else []
    if card.get("item_id"):
        candidates.append(project.text_dir / f"{card['item_id']}.txt")
    for p in candidates:
        if p.exists():
            return p.read_text(encoding="utf-8")
    return None


# ---------------------------------------------------------------------------
# Extracting text
# ---------------------------------------------------------------------------

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md", ".markdown", ".csv", ".json", ".eml", ".html", ".htm"):
        text = path.read_text(encoding="utf-8", errors="replace")
    elif suffix == ".docx":
        try:
            with zipfile.ZipFile(path) as zf:
                root = ElementTree.fromstring(zf.read("word/document.xml"))
        except (zipfile.BadZipFile, KeyError) as exc:
            raise KitError(f"{path.name} is not a readable .docx file ({exc})") from None
        paras = []
        for p in root.iter(f"{_W}p"):
            parts = []
            for node in p.iter():
                if node.tag == f"{_W}t" and node.text:
                    parts.append(node.text)
                elif node.tag == f"{_W}tab":
                    parts.append("\t")
                elif node.tag in (f"{_W}br", f"{_W}cr"):
                    parts.append("\n")
            paras.append("".join(parts))
        text = "\n".join(paras)
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader  # type: ignore
        except ImportError:
            raise KitError("reading PDFs needs pypdf: pip install pypdf") from None
        try:
            text = "\n\n".join((pg.extract_text() or "") for pg in PdfReader(str(path)).pages)
        except Exception as exc:  # pypdf raises many types for damaged files
            raise KitError(f"{path.name} could not be read as a PDF ({exc})") from None
        if not text.strip():
            raise KitError(f"{path.name} has no extractable text (probably a scanned image); review it by hand")
    else:
        raise KitError(f"don't know how to read {suffix} files")
    text = re.sub(r"\n{3,}", "\n\n", text.replace("\r\n", "\n").replace("\r", "\n"))
    if not text.strip():
        raise KitError(f"{path.name} is empty")
    return text


# ---------------------------------------------------------------------------
# Work log: what has already been processed (keyed by content hash)
# ---------------------------------------------------------------------------

DONE = {"done", "skipped"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class WorkLog:
    def __init__(self, project: Project):
        self.p = project
        if project.worklog_path.exists():
            self.data = json.loads(project.worklog_path.read_text(encoding="utf-8"))
        else:
            self.data = {"version": 1, "items": {}}
        self.items: Dict[str, Dict[str, Any]] = self.data.setdefault("items", {})

    def save(self) -> None:
        write_json_atomic(self.p.worklog_path, self.data)

    def files(self) -> List[Path]:
        if not self.p.inbox.is_dir():
            return []
        out = []
        for f in sorted(self.p.inbox.rglob("*")):
            if f.is_file() and not f.name.startswith((".", "~$")) and f.suffix.lower() in self.p.extensions:
                out.append(f)
        return out

    def scan(self) -> List[Dict[str, Any]]:
        by_path = {rec.get("path"): sha for sha, rec in self.items.items()}
        seen, out = set(), []
        for f in self.files():
            sha, rel = sha256_file(f), self.p.rel(f)
            rec = self.items.get(sha)
            if sha in seen:
                state = "duplicate"
            elif rec and rec.get("status") in DONE:
                state = "done"
            elif rec and rec.get("status") == "failed":
                state = "retry"
            elif rel in by_path and by_path[rel] != sha:
                state = "revised"
            else:
                state = "new"
            seen.add(sha)
            out.append({"id": sha[:12], "sha256": sha, "path": rel, "state": state})
        return out

    def pending(self) -> List[Dict[str, Any]]:
        return [f for f in self.scan() if f["state"] in ("new", "revised", "retry")]

    def resolve(self, key: str) -> Tuple[str, str]:
        if key in self.items:
            return key, self.items[key].get("path", key)
        for f in self.scan():
            if key in (f["id"], f["sha256"], f["path"]):
                return f["sha256"], f["path"]
        matches = [s for s in self.items if s.startswith(key)]
        if len(matches) == 1:
            return matches[0], self.items[matches[0]].get("path", key)
        cand = Path(key)
        if cand.is_file():
            return sha256_file(cand), self.p.rel(cand)
        raise KitError(f"no inbox item matches {key!r}")

    def record(self, sha: str, path: str, status: str, report: Optional[str], note: Optional[str]) -> Dict[str, Any]:
        rec = self.items.get(sha, {"first_seen": now(), "attempts": 0})
        rec.update({"path": path, "status": status, "updated": now()})
        rec["attempts"] = int(rec.get("attempts", 0)) + 1
        if report:
            rec["report"] = report
        if note:
            rec["note"] = note
        self.items[sha] = rec
        return rec


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def load_results(folder: Path) -> List[Tuple[Path, Dict[str, Any]]]:
    out = []
    if folder.is_dir():
        for p in sorted(folder.glob("*.json")):
            if p.name == "data.json":
                continue
            try:
                out.append((p, json.loads(p.read_text(encoding="utf-8"))))
            except json.JSONDecodeError as exc:
                out.append((p, {"item_id": p.stem, "_load_error": str(exc)}))
    return out


def build_data(project: Project, folder: Path, day: str) -> Dict[str, Any]:
    """Check every result in a folder and assemble the data a report is drawn from."""
    scoring = project.scoring if project.has_scoring() else None
    attention = "Needs attention"
    items = []
    for path, card in load_results(folder):
        flags: List[str] = []
        issues: List[str] = []
        if "_load_error" in card:
            items.append({"id": path.stem, "label": path.stem, "decision": attention, "total": None,
                          "flags": ["unreadable result"], "issues": [card["_load_error"]]})
            continue
        res = check_result(project, card, source_text_for(project, card))
        if res["status"] == "fail":
            flags.append("check failed")
            issues = [i["message"] for i in res["issues"] if i["severity"] == "error"]
        if res["source_sha256"] is None:
            flags.append("source text missing")
        review = card.get("review") or {}
        if not review.get("verdict"):
            flags.append("not reviewed")
        elif review["verdict"] == "escalate":
            flags.append("reviewer escalated")
        elif review["verdict"] == "correct":
            flags.append("reviewer corrected")
        if review.get("excluded_attribute_use"):
            flags.append("excluded attribute mentioned")
        if res["status"] == "pass" and res["computed"]:
            decision, total = res["computed"]["decision"], res["computed"]["total"]
        elif res["status"] == "pass" and not scoring:
            decision, total = card.get("decision") or card.get("recommendation") or "Unrated", card.get("total")
        else:
            decision, total = attention, None
        item = {
            "id": card.get("item_id") or path.stem,
            "label": card.get("label") or card.get("item_id") or path.stem,
            "source": card.get("source"),
            "summary": card.get("summary"),
            "decision": decision,
            "total": total,
            "scores": card.get("scores") or {},
            "concerns": card.get("concerns") or [],
            "questions": card.get("questions") or [],
            "review": review,
            "flags": flags,
            "issues": issues,
        }
        if card.get("fields"):
            item["fields"] = card["fields"]
        items.append(item)

    if scoring:
        order = [l for l in scoring.display_order if l != attention] + [attention]
    else:
        order = []
        for it in items:
            if it["decision"] not in order and it["decision"] != attention:
                order.append(it["decision"])
        order.append(attention)
    for it in items:
        if it["decision"] not in order:
            order.insert(-1, it["decision"])
    items.sort(key=lambda it: (order.index(it["decision"]), -(it["total"] or 0)))
    counts: Dict[str, int] = {}
    for it in items:
        counts[it["decision"]] = counts.get(it["decision"], 0) + 1

    return {
        "title": (scoring.title if scoring else project.state.get("project", "Report")),
        "date": day,
        "item_label": project.item_label,
        "decider": scoring.decider if scoring else project.state.get("decider", "A person"),
        "criteria": [{"id": c["id"], "name": c["name"], "weight": float(c["weight"])} for c in scoring.criteria] if scoring else [],
        "decisions": [d for d in order if counts.get(d)] if items else order,
        "counts": counts,
        "rules": scoring.rule_lines() if scoring else [],
        "items": items,
    }


def _cell(v: Any) -> str:
    return ("" if v is None else str(v)).replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_markdown(data: Dict[str, Any]) -> str:
    label = data["item_label"]
    out = [f"# {data['title']} · {data['date']}", ""]
    summary = ", ".join(f"{n} {k}" for k, n in data["counts"].items()) or "nothing to report"
    out += [f"{len(data['items'])} {label}(s): {summary}.", "",
            f"> Recommendations are advisory and computed from the evidence below. {data['decider']} decides.", "",
            "## At a glance", "",
            f"| # | {label.capitalize()} | Total | Recommendation | Reviewer | Flags |", "|---:|---|---:|---|---|---|"]
    for i, it in enumerate(data["items"], 1):
        total = f"{it['total']:.2f}" if isinstance(it.get("total"), (int, float)) else "–"
        out.append(f"| {i} | {_cell(it['label'])} | {total} | {_cell(it['decision'])} | "
                   f"{_cell((it.get('review') or {}).get('verdict', '–'))} | {_cell(', '.join(it['flags']))} |")
    out.append("")
    crit = data["criteria"]
    ok_items = [it for it in data["items"] if it["decision"] != "Needs attention"]
    if ok_items:
        out += ["## Details", ""]
    for it in ok_items:
        total = f" ({it['total']:.2f})" if isinstance(it.get("total"), (int, float)) else ""
        out += [f"### {_cell(it['label'])} · {it['decision']}{total}", ""]
        if it.get("summary"):
            out += [_cell(it["summary"]), ""]
        if it.get("source"):
            out += [f"Source: `{it['source']}`", ""]
        if crit:
            out += ["| Criterion | Weight | Score | Evidence | Reason |", "|---|---:|---:|---|---|"]
            for c in crit:
                e = it["scores"].get(c["id"], {})
                ev = " / ".join(f"“{_cell(q)}”" for q in _evidence(e)) or "none"
                out.append(f"| {c['id']} {_cell(c['name'])} | {c['weight'] * 100:.0f}% | {e.get('score', '–')} | {ev} | {_cell(e.get('reason'))} |")
            out.append("")
        for k, v in (it.get("fields") or {}).items():
            out.append(f"- **{_cell(k)}:** {_cell(v)}")
        for heading, key in (("Concerns", "concerns"), ("Questions to ask", "questions")):
            if it.get(key):
                out += [f"**{heading}**", ""] + [f"- {_cell(x)}" for x in it[key]] + [""]
        r = it.get("review") or {}
        if r.get("verdict"):
            out.append(f"**Reviewer:** {r['verdict']}" + (f", confidence {r['confidence']}" if r.get("confidence") else "")
                       + (f". {_cell(r['notes'])}" if r.get("notes") else ""))
            for corr in r.get("corrections") or []:
                out.append(f"- Corrected {corr.get('criterion')}: {corr.get('from')} → {corr.get('to')}. {_cell(corr.get('reason'))}")
            out.append("")
    attention = [it for it in data["items"] if it["decision"] == "Needs attention"]
    if attention:
        out += ["## Needs attention", "", "Could not be judged automatically. Check these by hand.", ""]
        for it in attention:
            out.append(f"### {_cell(it['label'])}")
            out += [f"- {_cell(x)}" for x in it.get("issues") or ["see flags"]] + [""]
    if data["rules"]:
        out += ["---", "", "Decision rules, first match wins:", ""] + [f"- {r}" for r in data["rules"]] + [""]
    return "\n".join(out)


def render_csv(data: Dict[str, Any]) -> str:
    import csv
    import io

    buf = io.StringIO()
    crit_ids = [c["id"] for c in data["criteria"]]
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["date", "id", "label", "source", "total", "recommendation", *crit_ids, "key_evidence", "concerns", "reviewer", "flags"])
    for it in data["items"]:
        key_ev = ""
        for cid in crit_ids:
            ev = _evidence(it["scores"].get(cid, {}))
            if ev:
                key_ev = ev[0]
                break
        w.writerow([data["date"], it["id"], it["label"], it.get("source") or "",
                    f"{it['total']:.2f}" if isinstance(it.get("total"), (int, float)) else "", it["decision"],
                    *[it["scores"].get(cid, {}).get("score", "") for cid in crit_ids], key_ev,
                    "; ".join(it.get("concerns") or []), (it.get("review") or {}).get("verdict", ""), "; ".join(it["flags"])])
    return buf.getvalue()


def inject(template: str, data: Dict[str, Any]) -> str:
    if DATA_PLACEHOLDER not in template:
        raise KitError(f"template has no {DATA_PLACEHOLDER} placeholder")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return template.replace(DATA_PLACEHOLDER, payload, 1)


# ---------------------------------------------------------------------------
# Run log
# ---------------------------------------------------------------------------

RUN_STATUSES = ("reported", "no_new", "partial", "failed")


def runlog_add(project: Project, status: str, detail: str, counts: Dict[str, int]) -> Dict[str, Any]:
    entry: Dict[str, Any] = {"at": now(), "status": status}
    if detail:
        entry["detail"] = detail
    if counts:
        entry["counts"] = counts
    project.runlog_path.parent.mkdir(parents=True, exist_ok=True)
    with project.runlog_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def runlog_read(project: Project, last: int) -> List[Dict[str, Any]]:
    if not project.runlog_path.exists():
        return []
    lines = [l for l in project.runlog_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for line in lines[-last:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"status": "unreadable", "detail": line[:200]})
    return out


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def emit(data: Any, as_json: bool, text: Optional[str] = None) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False) if (as_json or text is None) else text)


def cmd_doctor(a) -> int:
    p = Project.find()
    rows: List[Tuple[str, str]] = []
    if not (p.h / "state.json").exists():
        rows.append(("warn", "harness/state.json missing; run /harness"))
    if p.has_scoring():
        try:
            sc = p.scoring
            rows.append(("ok", f"scoring.json valid: {len(sc.criteria)} criteria, weights add up to 1, {len(sc.decisions)} rules"))
            rules = p.h / "context" / "rules.md"
            if rules.exists():
                text = rules.read_text(encoding="utf-8")
                missing = [c for c in sc.ids if c not in text]
                rows.append(("fail", f"rules.md does not mention {', '.join(missing)}: rules and scoring.json have drifted")
                            if missing else ("ok", "rules.md covers every criterion"))
            else:
                rows.append(("warn", "harness/context/rules.md missing"))
        except KitError as exc:
            rows.append(("fail", str(exc)))
    if p.inbox.is_dir():
        rows.append(("ok", f"{p.rel(p.inbox)}/ has {len(WorkLog(p).files())} readable file(s)"))
    elif p.state.get("kind") == "repeating":
        rows.append(("warn", f"inbox folder {p.rel(p.inbox)} not found (set inbox_path in state.json)"))
    if ".pdf" in p.extensions:
        try:
            import pypdf  # type: ignore  # noqa: F401
            rows.append(("ok", "pypdf installed: PDFs can be read"))
        except ImportError:
            rows.append(("warn", "pypdf not installed: PDFs cannot be read (pip install pypdf)"))
    tpl = [t for t in ("template.html", "template.md") if (p.h / "output" / t).exists()]
    rows.append(("ok", f"output template: harness/output/{tpl[0]}") if tpl else ("warn", "no harness/output/template.html or template.md"))
    if a.json:
        emit([{"level": l, "message": m} for l, m in rows], True)
    else:
        for l, m in rows:
            print(f"[{l}] {m}")
    return 1 if any(l == "fail" for l, _ in rows) else 0


def cmd_rules(a) -> int:
    sc = Project.find().scoring
    data = {"criteria": [{"id": c["id"], "name": c["name"], "weight": float(c["weight"])} for c in sc.criteria],
            "allowed_scores": sc.allowed, "evidence_required_above": sc.evidence_above, "rules": sc.rule_lines()}
    text = "\n".join([f"Scores allowed: {sc.allowed}; a quote is required above {sc.evidence_above}."]
                     + [f"  {c['id']:<4} {float(c['weight']) * 100:>3.0f}%  {c['name']}" for c in sc.criteria]
                     + ["Decision rules, first match wins:"] + [f"  {r}" for r in sc.rule_lines()])
    emit(data, a.json, text)
    return 0


def cmd_score(a) -> int:
    sc = Project.find().scoring
    scores = {}
    for pair in a.scores:
        if "=" not in pair:
            raise KitError(f"expected ID=SCORE, got {pair!r}")
        k, v = pair.split("=", 1)
        scores[k.strip()] = int(v)
    missing = [c for c in sc.ids if c not in scores]
    if missing:
        raise KitError(f"missing scores for {', '.join(missing)}")
    d = sc.decide(scores)
    emit(d, a.json, f"total {d['total']:.2f} -> {d['decision']}")
    return 0


def _extract_into(p: Project, path: Path, sha: str) -> Dict[str, Any]:
    out = p.text_dir / f"{sha[:12]}.txt"
    try:
        text = extract_text(path)
    except KitError as exc:
        return {"error": str(exc)}
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text_lf(out, text)
    return {"text": p.rel(out), "chars": len(text)}


def cmd_pending(a) -> int:
    p = Project.find()
    items = WorkLog(p).pending()
    if a.extract:
        for it in items:
            it.update(_extract_into(p, p.root / it["path"], it["sha256"]))
    data = {"date": date.today().isoformat(), "count": len(items), "pending": items}
    if a.json:
        emit(data, True)
    elif not items:
        print("Nothing new.")
    else:
        for it in items:
            extra = f" -> {it['text']}" if it.get("text") else (f"  ERROR: {it['error']}" if it.get("error") else "")
            print(f"{it['id']}  {it['state']:<8} {it['path']}{extra}")
    return 0


def cmd_worklog(a) -> int:
    rows = WorkLog(Project.find()).scan()
    emit(rows, a.json, "\n".join(f"{r['id']}  {r['state']:<9} {r['path']}" for r in rows) or "Inbox is empty.")
    return 0


def cmd_extract(a) -> int:
    p = Project.find()
    f = Path(a.file)
    res = {"path": p.rel(f), **_extract_into(p, f, sha256_file(f))}
    emit(res, a.json, res.get("text") or f"ERROR: {res.get('error')}")
    return 1 if "error" in res else 0


def cmd_check(a) -> int:
    p = Project.find()
    path = Path(a.result)
    card = json.loads(path.read_text(encoding="utf-8"))
    source = Path(a.source).read_text(encoding="utf-8") if a.source else source_text_for(p, card)
    res = check_result(p, card, source)
    if a.write:
        card["computed"] = res["computed"]
        card["check"] = {k: res[k] for k in ("status", "issues", "checked_at", "source_sha256")}
        write_json_atomic(path, card)
    if a.json:
        emit(res, True)
    else:
        print(f"{path.name}: {res['status'].upper()}")
        if res["computed"]:
            print(f"  total {res['computed']['total']:.2f} -> {res['computed']['decision']}")
        for i in res["issues"]:
            print(f"  [{i['severity']}] {i['message']}")
    return 0 if res["status"] == "pass" else 1


def cmd_install(a) -> int:
    """Copy this file into the project, exactly. Run from the plugin's own copy during setup."""
    target = Path.cwd() / "harness" / "checks" / "harness_kit.py"
    if not (Path.cwd() / "harness").is_dir():
        raise KitError("no harness/ folder here. Run this from the project root during /harness.")
    text = Path(__file__).read_text(encoding="utf-8")
    if target.exists() and target.read_text(encoding="utf-8") == text:
        print(f"{target.name} is already up to date")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    write_text_lf(target, text)
    print(f"Copied harness_kit {__version__} to harness/checks/harness_kit.py")
    return 0


def cmd_selftest(a) -> int:
    """Plant an invented quote in a made-up result and prove the check catches it. Writes nothing."""
    p = Project.find()
    source = Path(a.source).read_text(encoding="utf-8") if Path(a.source).suffix in (".txt", ".md", ".eml") \
        else extract_text(Path(a.source))
    real = next((ln.strip() for ln in source.splitlines() if find_quote(ln, normalise(source))[0]), None)
    if real is None:
        raise KitError(f"{a.source} has no line long enough to quote; use another item")
    fake = "an invented sentence that no real source contains, up 4071 percent"

    def missing(quote: str) -> bool:
        entry = {"evidence": [quote], "reason": "self-test"}
        if p.has_scoring():
            entry["score"] = p.scoring.allowed[-1]
            card = {"item_id": "selftest", "scores": {c: dict(entry) for c in p.scoring.ids}}
        else:
            card = {"item_id": "selftest", "check": entry}
        return any(i["code"] == "quote_not_found" for i in check_result(p, card, source)["issues"])

    ok = missing(fake) and not missing(real)
    print("PASS: a real quote is accepted and an invented one is caught" if ok
          else "FAIL: the quote check does not work on this source")
    return 0 if ok else 1


def cmd_record(a) -> int:
    p = Project.find()
    log = WorkLog(p)
    sha, path = log.resolve(a.key)
    rec = log.record(sha, path, a.status, a.report, a.note)
    log.save()
    emit({"id": sha[:12], **rec}, a.json, f"{sha[:12]} {a.status}: {path}")
    return 0


def cmd_report(a) -> int:
    p = Project.find()
    day = a.date or date.today().isoformat()
    data = build_data(p, p.runs_dir / day, day)
    fmt = a.format
    if not fmt:
        fmt = "html" if (p.h / "output" / "template.html").exists() else "md"
    if fmt == "html":
        tpl = p.h / "output" / "template.html"
        if not tpl.exists():
            raise KitError("harness/output/template.html not found; use --format md or csv")
        text = inject(tpl.read_text(encoding="utf-8"), data)
    elif fmt == "csv":
        text = render_csv(data)
    else:
        text = render_markdown(data)
    out = Path(a.out) if a.out else p.reports_dir / f"{day}.{fmt}"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text_lf(out, text)
    write_json_atomic(p.runs_dir / day / "data.json", data)
    summary = {"report": p.rel(out), "items": len(data["items"]), "counts": data["counts"],
               "needs_attention": data["counts"].get("Needs attention", 0),
               "flagged": sum(1 for it in data["items"] if it["flags"])}
    emit(summary, a.json, f"Wrote {summary['report']}: {summary['items']} item(s), {summary['needs_attention']} need attention")
    return 0


def cmd_render(a) -> int:
    data = json.loads(Path(a.data).read_text(encoding="utf-8"))
    text = inject(Path(a.template).read_text(encoding="utf-8"), data)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text_lf(out, text)
    emit({"out": str(out)}, a.json, f"Wrote {out}")
    return 0


def cmd_runlog(a) -> int:
    p = Project.find()
    if a.action == "add":
        counts = {}
        for pair in a.count or []:
            k, v = pair.split("=", 1)
            counts[k] = int(v)
        e = runlog_add(p, a.status, a.detail or "", counts)
        emit(e, a.json, f"logged {e['status']}")
    else:
        entries = runlog_read(p, a.last)
        emit(entries, a.json, "\n".join(f"{e.get('at', '?')}  {e.get('status', '?'):<9} {e.get('detail', '')}" for e in entries)
             or "No runs recorded yet.")
    return 0


def cmd_diff(a) -> int:
    p = Project.find()

    def index(folder: Path) -> Dict[str, Dict[str, Any]]:
        return {it["id"]: it for it in build_data(p, folder, "")["items"]}

    old, new = index(Path(a.old)), index(Path(a.new))
    changes, unchanged = [], 0
    for key in sorted(set(old) | set(new)):
        b, n = old.get(key), new.get(key)
        if b is None or n is None:
            changes.append({"item_id": key, "label": (b or n)["label"], "kind": "only_in_new" if b is None else "only_in_old"})
            continue
        sc = {}
        for cid in sorted(set(b["scores"]) | set(n["scores"])):
            x, y = (b["scores"].get(cid) or {}).get("score"), (n["scores"].get(cid) or {}).get("score")
            if x != y:
                sc[cid] = [x, y]
        if b["decision"] != n["decision"] or sc:
            changes.append({"item_id": key, "label": n["label"],
                            "kind": "decision_changed" if b["decision"] != n["decision"] else "scores_changed",
                            "decision": [b["decision"], n["decision"]], "total": [b["total"], n["total"]], "scores": sc})
        else:
            unchanged += 1
    res = {"changes": changes, "unchanged": unchanged}
    if a.json:
        emit(res, True)
        return 0
    for c in changes:
        if c["kind"].startswith("only_in"):
            print(f"- {c['label']}: {c['kind'].replace('_', ' ')}")
            continue
        sc = ", ".join(f"{k} {v[0]}->{v[1]}" for k, v in c["scores"].items())
        dec = f"{c['decision'][0]} -> {c['decision'][1]}" if c["kind"] == "decision_changed" else c["decision"][1]
        print(f"- {c['label']}: {dec}" + (f"  ({sc})" if sc else ""))
    print(f"{len(changes)} changed, {unchanged} unchanged.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="harness_kit", description="Exact checks for a harness: scoring, evidence, work log, reports.")
    ap.add_argument("--version", action="version", version=f"harness_kit {__version__}")
    sub = ap.add_subparsers(dest="command", required=True, metavar="<command>")

    def add(name: str, help_: str, fn, json_flag: bool = True):
        sp = sub.add_parser(name, help=help_, description=help_)
        sp.set_defaults(fn=fn)
        if json_flag:
            sp.add_argument("--json", action="store_true", help="print JSON")
        return sp

    add("doctor", "check the harness files are consistent", cmd_doctor)
    add("install", "copy this kit into the project (used by /harness)", cmd_install, json_flag=False)
    sp = add("selftest", "prove that an invented quote is caught, using one real item", cmd_selftest, json_flag=False)
    sp.add_argument("source", help="any real item or its extracted text")
    add("rules", "show criteria, weights and decision rules", cmd_rules)
    sp = add("score", "total and decision for given scores, e.g. C1=5 C2=3", cmd_score)
    sp.add_argument("scores", nargs="+", metavar="ID=SCORE")
    sp = add("pending", "inbox items not processed yet (new, revised, failed before)", cmd_pending)
    sp.add_argument("--extract", action="store_true", help="also extract each item's text to harness/work/text/")
    add("worklog", "every inbox item and its state", cmd_worklog)
    sp = add("extract", "extract one file's text to harness/work/text/", cmd_extract)
    sp.add_argument("file")
    sp = add("check", "check one result: scale, evidence, quotes exist, arithmetic, decision", cmd_check)
    sp.add_argument("result")
    sp.add_argument("--source", help="source text (default: the result's 'text' field)")
    sp.add_argument("--write", action="store_true", help="store the computed values in the result")
    sp = add("record", "mark an inbox item done, failed or skipped", cmd_record)
    sp.add_argument("key", help="short id, full hash or path")
    sp.add_argument("--status", required=True, choices=["done", "failed", "skipped"])
    sp.add_argument("--report")
    sp.add_argument("--note")
    sp = add("report", "build the report for one day's results", cmd_report)
    sp.add_argument("--date", help="YYYY-MM-DD (default today)")
    sp.add_argument("--format", choices=["html", "md", "csv"], help="default: html if harness/output/template.html exists, else md")
    sp.add_argument("--out")
    sp = add("render", "fill any HTML template's HARNESS_DATA placeholder with a JSON file", cmd_render)
    sp.add_argument("--template", required=True)
    sp.add_argument("--data", required=True)
    sp.add_argument("--out", required=True)
    sp = add("runlog", "record or show how runs ended", cmd_runlog, json_flag=False)
    rs = sp.add_subparsers(dest="action", required=True)
    ra = rs.add_parser("add")
    ra.add_argument("status", choices=RUN_STATUSES)
    ra.add_argument("--detail")
    ra.add_argument("--count", action="append", metavar="NAME=N")
    ra.add_argument("--json", action="store_true")
    rsh = rs.add_parser("show")
    rsh.add_argument("--last", type=int, default=10)
    rsh.add_argument("--json", action="store_true")
    sp = add("diff", "every score and decision that changed between two result folders", cmd_diff)
    sp.add_argument("old")
    sp.add_argument("new")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:  # piped output on Windows defaults to a legacy code page; keep names like "Résumé" intact
            stream.reconfigure(encoding="utf-8", errors="backslashreplace") if not stream.isatty() else None  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (KitError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"harness_kit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
