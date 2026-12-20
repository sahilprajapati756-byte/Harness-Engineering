"""Create a harness project from a template, and check an existing one."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Dict, List

from .config import CONFIG_NAME, ConfigError, load

TEMPLATES = Path(__file__).parent / "templates"

# Files are stored without their leading dot so that packaging tools keep them.
RENAMES = {"gitignore": ".gitignore", "dot-claude": ".claude"}
PROJECT_DIRS = ["inbox", "work", "reports", "memory"]


def list_templates() -> Dict[str, str]:
    out = {}
    for d in sorted(TEMPLATES.iterdir()):
        if d.is_dir() and (d / CONFIG_NAME).exists():
            about = d / "TEMPLATE.txt"
            out[d.name] = about.read_text(encoding="utf-8").strip() if about.exists() else ""
    return out


def new_project(template: str, dest: Path, samples: bool = False, force: bool = False) -> List[str]:
    src = TEMPLATES / template
    if not (src / CONFIG_NAME).exists():
        raise ConfigError(f"unknown template {template!r}. Available: {', '.join(list_templates())}")
    dest = dest.resolve()
    if dest.exists() and any(dest.iterdir()) and not force:
        raise ConfigError(f"{dest} is not empty. Choose a new folder, or pass --force to write into it.")
    dest.mkdir(parents=True, exist_ok=True)

    created: List[str] = []
    for item in sorted(src.rglob("*")):
        rel = item.relative_to(src)
        if rel.parts[0] in ("TEMPLATE.txt", "__pycache__") or item.suffix == ".pyc":
            continue
        parts = [RENAMES.get(p, p) for p in rel.parts]
        target = dest.joinpath(*parts)
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        created.append(Path(*parts).as_posix())

    for d in PROJECT_DIRS:
        (dest / d).mkdir(exist_ok=True)
    keep = dest / "inbox" / ".gitkeep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")

    if samples:
        sample_dir = dest / "samples"
        if sample_dir.is_dir():
            for s in sorted(sample_dir.iterdir()):
                if s.is_file():
                    shutil.copy2(s, dest / "inbox" / s.name)
                    created.append(f"inbox/{s.name}")
    return created


def doctor(start: Path) -> List[Dict[str, str]]:
    """Return a list of {level, message} findings. level is ok, warn or fail."""
    findings: List[Dict[str, str]] = []

    def ok(m: str) -> None:
        findings.append({"level": "ok", "message": m})

    def warn(m: str) -> None:
        findings.append({"level": "warn", "message": m})

    def fail(m: str) -> None:
        findings.append({"level": "fail", "message": m})

    try:
        cfg = load(start)
    except ConfigError as exc:
        fail(str(exc))
        return findings
    root = cfg.root
    ok(f"{CONFIG_NAME} is valid: {len(cfg.criteria)} criteria, weights add up to 1, {len(cfg.decisions)} decision rules")

    for name in ("CLAUDE.md",):
        (ok if (root / name).exists() else fail)(f"{name} {'found' if (root / name).exists() else 'is missing'}")

    rubric = root / "context" / "rubric.md"
    if rubric.exists():
        text = rubric.read_text(encoding="utf-8")
        missing = [c.id for c in cfg.criteria if c.id not in text]
        if missing:
            fail(f"context/rubric.md does not mention {', '.join(missing)}; the written rubric and harness.json have drifted apart")
        else:
            ok("context/rubric.md covers every criterion in harness.json")
    else:
        warn("context/rubric.md is missing; the model will only see criterion names")

    skills = root / ".claude" / "skills"
    if skills.is_dir() and any(skills.glob("*/SKILL.md")):
        ok("skills: " + ", ".join("/" + p.parent.name for p in sorted(skills.glob("*/SKILL.md"))))
    else:
        warn("no skills in .claude/skills; there is no repeatable procedure to invoke")

    agents = root / ".claude" / "agents"
    if (agents / "verifier.md").exists():
        ok("verifier agent found")
    else:
        warn("no .claude/agents/verifier.md; scores will not get an independent review")

    settings = root / ".claude" / "settings.json"
    if settings.exists():
        try:
            perms = json.loads(settings.read_text(encoding="utf-8")).get("permissions", {})
            inbox_rel = cfg.inbox.relative_to(root).as_posix()
            protected = any(inbox_rel in rule and rule.startswith("Edit(") for rule in perms.get("deny", []))
            (ok if protected else warn)(
                f"inbox is {'protected' if protected else 'NOT protected'} from edits in .claude/settings.json"
            )
        except (json.JSONDecodeError, ValueError):
            warn(".claude/settings.json could not be read")
    else:
        warn("no .claude/settings.json; the model's file access is not restricted")

    if cfg.inbox.is_dir():
        from .ledger import Ledger

        n = len(Ledger(cfg).source_files())
        ok(f"{cfg.inbox.relative_to(root).as_posix()}/ has {n} readable file(s)")
    else:
        fail(f"inbox folder {cfg.inbox} does not exist")

    if ".pdf" in cfg.extensions:
        try:
            import pypdf  # type: ignore  # noqa: F401

            ok("pypdf installed: PDFs can be read")
        except ImportError:
            warn('pypdf is not installed, PDFs cannot be read. Run: pip install "harness-engineering[pdf]"')

    cal = root / "memory" / "calibration.md"
    (ok if cal.exists() else warn)(f"memory/calibration.md {'found' if cal.exists() else 'is missing'}")
    return findings
