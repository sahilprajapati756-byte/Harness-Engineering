"""Render the same report structure every day, from checked scorecards.

The report is produced by code, not by the model, so day one and day five
look the same and every number in it was computed rather than written.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .check import check_scorecard
from .config import Config
from .scoring import describe_condition


def _cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def load_scorecards(folder: Path) -> List[Tuple[Path, Dict[str, Any]]]:
    cards = []
    if not folder.is_dir():
        return cards
    for p in sorted(folder.glob("*.json")):
        try:
            cards.append((p, json.loads(p.read_text(encoding="utf-8"))))
        except json.JSONDecodeError as exc:
            cards.append((p, {"item_id": p.stem, "_load_error": str(exc)}))
    return cards


def source_text_for(cfg: Config, card: Dict[str, Any]) -> Optional[str]:
    rel = card.get("text")
    if not rel:
        guess = cfg.text_dir / f"{card.get('item_id', '')}.txt"
        if card.get("item_id") and guess.exists():
            return guess.read_text(encoding="utf-8")
        return None
    p = (cfg.root / rel).resolve()
    return p.read_text(encoding="utf-8") if p.exists() else None


def evaluate_cards(cfg: Config, cards: List[Tuple[Path, Dict[str, Any]]]) -> List[Dict[str, Any]]:
    rows = []
    for path, card in cards:
        if "_load_error" in card:
            rows.append({"path": path, "card": card, "check": None, "decision": None, "flags": ["unreadable scorecard"]})
            continue
        result = check_scorecard(cfg, card, source_text_for(cfg, card))
        flags = []
        if result.status == "fail":
            flags.append("check failed")
        if result.source_sha256 is None:
            flags.append("source text missing")
        review = card.get("review") or {}
        verdict = review.get("verdict")
        if not verdict:
            flags.append("not reviewed")
        elif verdict == "escalate":
            flags.append("reviewer escalated")
        if review.get("excluded_attribute_use"):
            flags.append("excluded attribute mentioned")
        rows.append(
            {
                "path": path,
                "card": card,
                "check": result,
                "decision": result.computed if result.status == "pass" else None,
                "flags": flags,
            }
        )
    return rows


def _sort_key(cfg: Config, row: Dict[str, Any]) -> Tuple[int, float]:
    # Rules are listed in evaluation order (often the rejection rule first), which is not
    # reading order. Show report.order if given, else detailed decisions first.
    preferred = list(cfg.report.get("order", cfg.report.get("detail_for", [])))
    labels = preferred + [l for l in cfg.decision_labels if l not in preferred]
    order = {label: i for i, label in enumerate(labels)}
    d = row["decision"]
    if d is None:
        return (len(order) + 1, 0.0)
    return (order.get(d["decision"], len(order)), -d["total"])


def render(cfg: Config, rows: List[Dict[str, Any]], day: str) -> str:
    title = cfg.report.get("title", f"{cfg.name} report")
    label = cfg.item_label
    detail_for = set(cfg.report.get("detail_for", [d["label"] for d in cfg.decisions[:1]]))
    rows = sorted(rows, key=lambda r: _sort_key(cfg, r))

    out: List[str] = [f"# {title} · {day}", ""]
    counts: Dict[str, int] = {}
    for r in rows:
        key = r["decision"]["decision"] if r["decision"] else "Needs attention"
        counts[key] = counts.get(key, 0) + 1
    summary = ", ".join(f"{n} {k}" for k, n in counts.items()) or "nothing to report"
    out.append(f"{len(rows)} {label}(s) screened: {summary}.")
    out.append("")
    out.append(
        "> Recommendations are advisory. Totals and recommendations were computed by `harness-eng` "
        "from the scores below; a person makes the decision."
    )
    out.append("")

    out.append("## Overview")
    out.append("")
    out.append(f"| # | {label.capitalize()} | Total | Recommendation | Review | Flags |")
    out.append("|---:|---|---:|---|---|---|")
    for i, r in enumerate(rows, 1):
        card = r["card"]
        name = card.get("label") or card.get("item_id") or r["path"].stem
        if r["decision"]:
            total = f"{r['decision']['total']:.2f}"
            rec = r["decision"]["decision"]
        else:
            total, rec = "–", "Needs attention"
        verdict = (card.get("review") or {}).get("verdict", "–")
        out.append(f"| {i} | {_cell(name)} | {total} | {_cell(rec)} | {_cell(verdict)} | {_cell(', '.join(r['flags']))} |")
    out.append("")

    attention = [r for r in rows if r["decision"] is None]
    detailed = [r for r in rows if r["decision"] and r["decision"]["decision"] in detail_for]

    if detailed:
        out.append("## Details")
        out.append("")
    for r in detailed:
        out.extend(_detail(cfg, r))

    if attention:
        out.append("## Needs attention")
        out.append("")
        out.append("These could not be scored automatically. Read the source file and decide by hand.")
        out.append("")
        for r in attention:
            card = r["card"]
            name = card.get("label") or card.get("item_id") or r["path"].stem
            out.append(f"### {_cell(name)}")
            out.append("")
            if card.get("source"):
                out.append(f"Source: `{card['source']}`")
                out.append("")
            if card.get("_load_error"):
                out.append(f"- Scorecard is not valid JSON: {card['_load_error']}")
            elif r["check"]:
                for issue in r["check"].issues:
                    if issue.severity == "error":
                        out.append(f"- {issue.message}")
            out.append("")

    out.append("---")
    out.append("")
    out.append("Decision rules applied, in order:")
    out.append("")
    for d in cfg.decisions:
        out.append(f"- **{d['label']}** when {describe_condition(d['when'])}")
    out.append(f"- otherwise **{cfg.fallback_decision}**")
    out.append("")
    return "\n".join(out)


def _detail(cfg: Config, r: Dict[str, Any]) -> List[str]:
    card = r["card"]
    d = r["decision"]
    name = card.get("label") or card.get("item_id")
    lines = [f"### {_cell(name)} · {d['decision']} ({d['total']:.2f})", ""]
    if card.get("summary"):
        lines += [_cell(card["summary"]), ""]
    if card.get("source"):
        lines += [f"Source: `{card['source']}`", ""]
    lines.append("| Criterion | Weight | Score | Evidence | Reason |")
    lines.append("|---|---:|---:|---|---|")
    for c in cfg.criteria:
        entry = card["scores"][c.id]
        ev = entry.get("evidence") or []
        if isinstance(ev, str):
            ev = [ev]
        evidence = " / ".join(f"“{_cell(q)}”" for q in ev) or "none found"
        lines.append(
            f"| {c.id} {_cell(c.name)} | {float(c.weight) * 100:.0f}% | {entry['score']} | {evidence} | {_cell(entry.get('reason', ''))} |"
        )
    lines.append("")
    for heading, key in (("Concerns", "concerns"), ("Questions to ask", "questions")):
        items = card.get(key) or []
        if items:
            lines.append(f"**{heading}**")
            lines.append("")
            lines += [f"- {_cell(x)}" for x in items]
            lines.append("")
    review = card.get("review") or {}
    if review:
        lines.append(
            f"**Reviewer:** {review.get('verdict', '–')}"
            + (f", confidence {review['confidence']}" if review.get("confidence") else "")
        )
        lines.append("")
        if review.get("notes"):
            lines.append(_cell(review["notes"]))
            lines.append("")
        for corr in review.get("corrections") or []:
            lines.append(
                f"- Corrected {corr.get('criterion')}: {corr.get('from')} → {corr.get('to')}. {_cell(corr.get('reason', ''))}"
            )
        for miss in review.get("missed_concerns") or []:
            lines.append(f"- Missed concern: {_cell(miss)}")
        lines.append("")
    return lines


def build(cfg: Config, day: Optional[str] = None, out: Optional[Path] = None) -> Dict[str, Any]:
    day = day or date.today().isoformat()
    folder = cfg.scorecard_dir / day
    cards = load_scorecards(folder)
    rows = evaluate_cards(cfg, cards)
    text = render(cfg, rows, day)
    out = out or cfg.reports_dir / f"{day}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return {
        "report": out.resolve().relative_to(cfg.root).as_posix() if out.resolve().is_relative_to(cfg.root) else str(out),
        "scorecards": len(rows),
        "needs_attention": sum(1 for r in rows if r["decision"] is None),
        "flagged": sum(1 for r in rows if r["flags"]),
    }
