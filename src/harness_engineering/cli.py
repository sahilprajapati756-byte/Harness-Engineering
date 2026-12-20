"""Command line entry point: `harness-eng <command>`.

Every command that a skill calls accepts --json so the model reads structured
output instead of parsing prose.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any, List, Optional

from . import __version__
from . import diff as diff_mod
from . import report as report_mod
from . import runlog
from .check import check_scorecard
from .config import ConfigError, load
from .extract import ExtractError, extract_text
from .ledger import Ledger, file_sha256, short_id, write_json_atomic
from .scaffold import doctor, list_templates, new_project
from .scoring import decide, describe_condition


def _emit(data: Any, as_json: bool, text: Optional[str] = None) -> None:
    if as_json or text is None:
        print(json.dumps(data, indent=2, ensure_ascii=True))
    else:
        print(text)


def _rel(cfg, p: Path) -> str:
    try:
        return p.resolve().relative_to(cfg.root).as_posix()
    except ValueError:
        return str(p.resolve())


# --- commands ---------------------------------------------------------------


def cmd_new(a) -> int:
    created = new_project(a.template, Path(a.dest), samples=a.samples, force=a.force)
    dest = Path(a.dest).resolve()
    print(f"Created {a.template} harness in {dest} ({len(created)} files).")
    print("\nNext steps:")
    print(f"  cd \"{dest}\"")
    print("  harness-eng doctor")
    print("  claude            # then edit context/ and run the project's skill, e.g. /screen-resumes")
    return 0


def cmd_templates(a) -> int:
    for name, about in list_templates().items():
        print(f"{name:<18} {about}")
    return 0


def cmd_doctor(a) -> int:
    findings = doctor(Path.cwd())
    if a.json:
        _emit(findings, True)
    else:
        marks = {"ok": "[ok]  ", "warn": "[warn]", "fail": "[FAIL]"}
        for f in findings:
            print(f"{marks[f['level']]} {f['message']}")
    return 1 if any(f["level"] == "fail" for f in findings) else 0


def cmd_rules(a) -> int:
    cfg = load()
    data = {
        "criteria": [{"id": c.id, "name": c.name, "weight": float(c.weight)} for c in cfg.criteria],
        "allowed_scores": cfg.allowed_scores,
        "evidence_required_above": cfg.evidence_required_above,
        "decisions": [{"label": d["label"], "when": describe_condition(d["when"])} for d in cfg.decisions],
        "fallback": cfg.fallback_decision,
    }
    lines = [f"Criteria (scores allowed: {cfg.allowed_scores}; quote required above {cfg.evidence_required_above}):"]
    lines += [f"  {c.id:<4} {float(c.weight) * 100:>3.0f}%  {c.name}" for c in cfg.criteria]
    lines.append("Decision rules, first match wins:")
    lines += [f"  {d['label']:<14} when {describe_condition(d['when'])}" for d in cfg.decisions]
    lines.append(f"  {cfg.fallback_decision:<14} otherwise")
    _emit(data, a.json, "\n".join(lines))
    return 0


def cmd_score(a) -> int:
    cfg = load()
    scores = {}
    for pair in a.scores:
        if "=" not in pair:
            raise ConfigError(f"expected ID=SCORE, got {pair!r}")
        k, v = pair.split("=", 1)
        scores[k.strip()] = int(v)
    missing = [c for c in cfg.criterion_ids if c not in scores]
    if missing:
        raise ConfigError(f"missing scores for {', '.join(missing)}")
    d = decide(cfg, scores)
    _emit(d.as_dict(), a.json, f"total {float(d.total):.2f} -> {d.label}")
    return 0


def _extract_one(cfg, path: Path, sha: Optional[str] = None) -> dict:
    sha = sha or file_sha256(path)
    out = cfg.text_dir / f"{short_id(sha)}.txt"
    try:
        text = extract_text(path)
    except ExtractError as exc:
        return {"id": short_id(sha), "path": _rel(cfg, path), "error": str(exc)}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return {"id": short_id(sha), "path": _rel(cfg, path), "text": _rel(cfg, out), "chars": len(text)}


def cmd_pending(a) -> int:
    cfg = load()
    ledger = Ledger(cfg)
    items = ledger.pending()
    if a.extract:
        for it in items:
            res = _extract_one(cfg, cfg.root / it["path"], it["sha256"])
            it.update({k: v for k, v in res.items() if k in ("text", "chars", "error")})
    data = {"date": date.today().isoformat(), "pending": items, "count": len(items)}
    if a.json:
        _emit(data, True)
    elif not items:
        print("No new files.")
    else:
        for it in items:
            extra = f" -> {it['text']}" if it.get("text") else (f"  ERROR: {it['error']}" if it.get("error") else "")
            print(f"{it['id']}  {it['state']:<8} {it['path']}{extra}")
    return 0


def cmd_ledger(a) -> int:
    cfg = load()
    rows = Ledger(cfg).scan()
    if a.json:
        _emit(rows, True)
    else:
        if not rows:
            print("Inbox is empty.")
        for r in rows:
            print(f"{r['id']}  {r['state']:<9} {r['path']}")
    return 0


def cmd_extract(a) -> int:
    cfg = load()
    res = _extract_one(cfg, Path(a.file))
    _emit(res, a.json, res.get("text") or f"ERROR: {res.get('error')}")
    return 1 if "error" in res else 0


def cmd_check(a) -> int:
    cfg = load()
    path = Path(a.scorecard)
    card = json.loads(path.read_text(encoding="utf-8"))
    if a.source:
        text: Optional[str] = Path(a.source).read_text(encoding="utf-8")
    else:
        text = report_mod.source_text_for(cfg, card)
    result = check_scorecard(cfg, card, text)
    data = result.as_dict()
    if a.write:
        card["computed"] = result.computed
        card["check"] = {k: data[k] for k in ("status", "issues", "checked_at", "source_sha256")}
        write_json_atomic(path, card)
    if a.json:
        _emit(data, True)
    else:
        print(f"{path.name}: {result.status.upper()}")
        if result.computed:
            print(f"  total {result.computed['total']:.2f} -> {result.computed['decision']}")
        for i in result.issues:
            print(f"  [{i.severity}] {i.message}")
    return 0 if result.status == "pass" else 1


def cmd_record(a) -> int:
    cfg = load()
    ledger = Ledger(cfg)
    sha = ledger.find(a.key)
    path_rel = None
    if sha is None:
        for f in ledger.scan():
            if a.key in (f["id"], f["sha256"], f["path"]):
                sha, path_rel = f["sha256"], f["path"]
                break
    if sha is None:
        candidate = Path(a.key)
        if candidate.is_file():
            sha, path_rel = file_sha256(candidate), _rel(cfg, candidate)
    if sha is None:
        raise ConfigError(f"no inbox file matches {a.key!r}")
    path_rel = path_rel or ledger.items.get(sha, {}).get("path", a.key)
    rec = ledger.record(sha, path_rel, a.status, report=a.report, note=a.note)
    ledger.save()
    _emit({"id": short_id(sha), **rec}, a.json, f"{short_id(sha)} {a.status}: {path_rel}")
    return 0


def cmd_report(a) -> int:
    cfg = load()
    res = report_mod.build(cfg, day=a.date, out=Path(a.out) if a.out else None)
    _emit(
        res,
        a.json,
        f"Wrote {res['report']} ({res['scorecards']} scorecards, {res['needs_attention']} need attention, {res['flagged']} flagged)",
    )
    return 0


def cmd_runlog(a) -> int:
    cfg = load()
    if a.action == "add":
        counts = {}
        for pair in a.count or []:
            k, v = pair.split("=", 1)
            counts[k] = int(v)
        entry = runlog.add(cfg, a.status, a.detail or "", counts or None)
        _emit(entry, a.json, f"logged {entry['status']}")
    else:
        entries = runlog.read(cfg, a.last)
        if a.json:
            _emit(entries, True)
        elif not entries:
            print("No runs recorded yet.")
        else:
            for e in entries:
                print(f"{e.get('at', '?')}  {e.get('status', '?'):<9} {e.get('detail', '')}")
    return 0


def cmd_diff(a) -> int:
    cfg = load()
    res = diff_mod.compare(cfg, Path(a.old), Path(a.new))
    if a.json:
        _emit(res, True)
        return 0
    if not res["changes"]:
        print(f"No changes ({res['unchanged']} unchanged).")
        return 0
    for c in res["changes"]:
        if c["kind"] in ("only_in_new", "only_in_old"):
            print(f"- {c['label']}: {c['kind'].replace('_', ' ')}")
            continue
        sc = ", ".join(f"{k} {v[0]}->{v[1]}" for k, v in c["scores"].items())
        dec = f"{c['decision'][0]} -> {c['decision'][1]}" if c["kind"] == "decision_changed" else c["decision"][1]
        print(f"- {c['label']}: {dec}  ({sc})")
    print(f"{len(res['changes'])} changed, {res['unchanged']} unchanged.")
    return 0


# --- parser -----------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="harness-eng",
        description="Deterministic tools for repeatable AI work: scoring, evidence checks, memory and reports.",
    )
    p.add_argument("--version", action="version", version=f"harness-eng {__version__}")
    sub = p.add_subparsers(dest="command", required=True, metavar="<command>")

    def add(name: str, help_: str, fn, json_flag: bool = True):
        sp = sub.add_parser(name, help=help_, description=help_)
        sp.set_defaults(fn=fn)
        if json_flag:
            sp.add_argument("--json", action="store_true", help="print JSON")
        return sp

    sp = add("new", "create a harness project from a template", cmd_new, json_flag=False)
    sp.add_argument("template", help="template name, see `harness-eng templates`")
    sp.add_argument("dest", help="folder to create")
    sp.add_argument("--samples", action="store_true", help="copy the template's sample files into inbox/")
    sp.add_argument("--force", action="store_true", help="write into a folder that is not empty")

    add("templates", "list available templates", cmd_templates, json_flag=False)
    add("doctor", "check that this project is wired up correctly", cmd_doctor)
    add("rules", "show criteria, weights and decision rules", cmd_rules)

    sp = add("score", "compute a total and decision from scores, e.g. C1=5 C2=3 ...", cmd_score)
    sp.add_argument("scores", nargs="+", metavar="ID=SCORE")

    sp = add("pending", "list inbox files that still need processing", cmd_pending)
    sp.add_argument("--extract", action="store_true", help="also extract each file's text into work/text/")

    add("ledger", "show every inbox file and whether it was processed", cmd_ledger)

    sp = add("extract", "extract one file's text into work/text/", cmd_extract)
    sp.add_argument("file")

    sp = add("check", "check a scorecard: scale, evidence, quotes, arithmetic, decision", cmd_check)
    sp.add_argument("scorecard")
    sp.add_argument("--source", help="source text file (default: the scorecard's 'text' field)")
    sp.add_argument("--write", action="store_true", help="store the computed result in the scorecard")

    sp = add("record", "mark an inbox file as done, failed or skipped", cmd_record)
    sp.add_argument("key", help="short id, full hash or path of the inbox file")
    sp.add_argument("--status", required=True, choices=["done", "failed", "skipped"])
    sp.add_argument("--report", help="report the file appears in")
    sp.add_argument("--note")

    sp = add("report", "render the report for a day's scorecards", cmd_report)
    sp.add_argument("--date", help="YYYY-MM-DD (default: today)")
    sp.add_argument("--out", help="output path (default: reports/<date>.md)")

    sp = add("runlog", "record or show run outcomes", cmd_runlog)
    rs = sp.add_subparsers(dest="action", required=True)
    ra = rs.add_parser("add", help="record a run outcome")
    ra.add_argument("status", choices=list(runlog.STATUSES))
    ra.add_argument("--detail")
    ra.add_argument("--count", action="append", metavar="NAME=N")
    ra.add_argument("--json", action="store_true")
    rsh = rs.add_parser("show", help="show recent runs")
    rsh.add_argument("--last", type=int, default=10)
    rsh.add_argument("--json", action="store_true")

    sp = add("diff", "compare two folders of scorecards (before/after a lesson)", cmd_diff)
    sp.add_argument("old")
    sp.add_argument("new")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    # Piped output (how Claude Code reads it) defaults to the legacy code page on
    # Windows; UTF-8 keeps names like "Résumé" intact. Consoles are unaffected.
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream.isatty():
                stream.reconfigure(errors="backslashreplace")  # type: ignore[attr-defined]
            else:
                stream.reconfigure(encoding="utf-8", errors="backslashreplace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (ConfigError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"harness-eng: {exc}", file=sys.stderr)
        return 2
