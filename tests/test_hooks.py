"""The setup lock and the review reminder, run exactly as Claude Code runs them: the command text in
hooks/hooks.json, given to each shell this computer has. sh and PowerShell must behave the same."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
EVENT = {"guard": "PreToolUse", "reviewed": "SubagentStop", "stop": "Stop", "session": "SessionStart"}
PROOF = ["CLAUDE.md", "harness/context/brief.md", "harness/context/rules.md", "harness/tools.md",
         "harness/output/spec.md", "harness/checks/checklist.md", "harness/memory/lessons.md",
         "harness/checks/verifier-active.txt"]


def find_sh():
    if sys.platform != "win32":
        return shutil.which("sh")
    git = shutil.which("git")  # not the WSL bash.exe that Windows also has
    for base in (Path(git).resolve().parents if git else []):
        if (base / "bin" / "bash.exe").exists():
            return str(base / "bin" / "bash.exe")
    return None


class Base:
    shell = None

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve() / "my project é"
        self.dir.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, text="x"):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def state(self, setup=None, **more):
        self.put("harness/state.json", json.dumps({**({"setup": setup} if setup else {}), **more}, indent=2))

    def complete(self):
        self.state("complete")
        for rel in PROOF:
            self.put(rel)

    def run_hook(self, mode, **data):
        command = HOOKS[EVENT[mode]][0]["hooks"][0]["command"].replace("${CLAUDE_PLUGIN_ROOT}", ROOT.as_posix())
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.dir)}
        payload = json.dumps({"cwd": str(self.dir), **data}, ensure_ascii=False, separators=(",", ":"))
        r = subprocess.run([*self.shell, command], input=payload.encode("utf-8"), capture_output=True,
                           env=env, cwd=str(self.dir), timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr.strip(), b"")
        out = r.stdout.decode("utf-8").strip()
        return json.loads(out) if out else None

    def edit(self, rel, tool="Write", **fields):
        path = rel if os.path.isabs(rel) else str(self.dir / rel)
        out = self.run_hook("guard", tool_name=tool, tool_input={"file_path": path, **fields})
        return out["hookSpecificOutput"]["permissionDecision"] if out else "no opinion"

    def unreviewed(self):
        p = self.dir / "harness/work/unreviewed.txt"
        return p.read_text(encoding="utf-8").split() if p.exists() else []

    # The lock

    def test_never_touches_a_project_without_a_harness(self):
        self.assertEqual(self.edit("src/app.js"), "no opinion")
        self.assertIsNone(self.run_hook("stop"))
        self.assertIsNone(self.run_hook("session"))
        self.assertIsNone(self.run_hook("reviewed", last_assistant_message='{"verdict":"confirm"}'))
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_never_touches_a_harness_made_before_the_lock_existed(self):
        self.state(None, layers={"context": "pending"})
        self.assertEqual(self.edit("src/app.js"), "no opinion")
        self.assertIsNone(self.run_hook("stop"))
        self.assertEqual(self.unreviewed(), [])

    def test_project_files_are_locked_during_setup(self):
        self.state("in_progress", goal='a "complete" app')
        for rel in ("demo/index.html", "package.json", "docs/harness/x.md", "harness/../src/app.js"):
            self.assertEqual(self.edit(rel), "deny", rel)

    def test_harness_files_are_open_during_setup(self):
        self.state("in_progress")
        for rel in ("harness/context/brief.md", "harness/output/samples/a.html", ".claude/settings.json",
                    "CLAUDE.md", ".gitignore", ".mcp.json"):
            self.assertEqual(self.edit(rel), "no opinion", rel)

    def test_claude_cannot_edit_the_review_records(self):
        for prepare in (lambda: self.state("in_progress"), self.complete):
            prepare()
            for rel in ("harness/work/unreviewed.txt", "harness/work/review-asked", "harness/checks/verifier-active.txt"):
                self.assertEqual(self.edit(rel), "deny", rel)

    def test_files_outside_the_project_are_not_its_business(self):
        self.state("in_progress")
        self.assertEqual(self.edit(str(self.dir.parent / "elsewhere.txt")), "no opinion")
        self.assertEqual(self.edit(str(self.dir) + "-copy/app.js"), "no opinion")

    def test_text_inside_a_file_cannot_pass_as_the_path(self):
        self.state("in_progress")
        trick = '{"file_path":"%s"}' % str(self.dir / "harness" / "x.md")
        self.assertEqual(self.edit("src/a.js", content=trick), "deny")
        out = self.run_hook("guard", tool_name="Write",
                            tool_input={"content": trick, "file_path": str(self.dir / "src" / "a.js")})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_complete_without_proof_stays_locked(self):
        self.complete()
        (self.dir / "harness/checks/verifier-active.txt").unlink()
        self.assertEqual(self.edit("src/app.js"), "deny")

    def test_complete_with_proof_is_open(self):
        self.complete()
        self.assertEqual(self.edit("src/app.js"), "no opinion")

    def test_skipping_setup_asks_the_person(self):
        self.state("in_progress")
        self.assertEqual(self.edit("harness/state.json", content='{\n  "setup": "off"\n}'), "ask")
        self.assertEqual(self.edit("harness/state.json", tool="Edit", old_string="in_progress", new_string="off"), "ask")
        self.assertEqual(self.edit("harness/state.json", content='{"setup": "in_progress"}'), "no opinion")
        self.state("off")
        self.assertEqual(self.edit("src/app.js"), "no opinion")

    # The review

    def test_changed_files_are_noted_once_and_harness_files_are_not(self):
        self.complete()
        for rel in ("src/app.js", "src/app.js", "src/b.js", "harness/memory/decisions.md"):
            self.edit(rel)
        self.assertEqual(self.unreviewed(), ["src/app.js", "src/b.js"])

    def test_stop_asks_for_a_review_once_per_round_of_changes(self):
        self.complete()
        self.assertIsNone(self.run_hook("stop", stop_hook_active=False))
        self.edit("src/app.js")
        self.assertIsNone(self.run_hook("stop", stop_hook_active=True))
        self.assertEqual(self.run_hook("stop", stop_hook_active=False)["decision"], "block")
        self.assertIsNone(self.run_hook("stop", stop_hook_active=False))
        self.edit("src/app.js")
        self.assertEqual(self.run_hook("stop", stop_hook_active=False)["decision"], "block")

    def test_a_verdict_clears_the_list_and_silence_does_not(self):
        self.complete()
        self.edit("src/app.js")
        self.run_hook("reviewed", last_assistant_message="I ran out of time")
        self.assertEqual(self.unreviewed(), ["src/app.js"])
        self.run_hook("reviewed", last_assistant_message='{"verdict": "confirm"}')
        self.assertEqual(self.unreviewed(), [])
        self.assertIsNone(self.run_hook("stop", stop_hook_active=False))

    def test_first_verdict_is_the_proof_that_the_verifier_ran(self):
        self.state("in_progress")
        self.run_hook("reviewed", last_assistant_message='{"verdict": "correct"}')
        self.assertIn("first check", (self.dir / "harness/checks/verifier-active.txt").read_text(encoding="utf-8"))

    # New chats

    def test_a_new_chat_hears_about_unfinished_setup_only(self):
        self.state("in_progress")
        self.assertIn("not finished", self.run_hook("session")["hookSpecificOutput"]["additionalContext"])
        self.complete()
        self.assertIsNone(self.run_hook("session"))


SH, PS = find_sh(), shutil.which("powershell") or shutil.which("pwsh")


@unittest.skipUnless(SH, "no sh on this computer")
class ShTests(Base, unittest.TestCase):
    shell = [SH, "-c"]


@unittest.skipUnless(sys.platform == "win32" and PS, "PowerShell hooks are for Windows")
class PowerShellTests(Base, unittest.TestCase):
    shell = [PS, "-NoProfile", "-Command"]


class SameTextTests(unittest.TestCase):
    def test_both_versions_say_the_same_things(self):
        sh = (ROOT / "hooks" / "harness.sh").read_text(encoding="utf-8")
        ps = (ROOT / "hooks" / "harness.ps1").read_bytes()
        ps.decode("ascii")  # Windows PowerShell 5.1 misreads other characters
        ps = ps.decode("ascii")
        for start in ("The plugin keeps this", "This skips the harness", "The harness setup is not finished", "Files changed since",
                      "The harness setup of this project"):
            pick = lambda text: next(l for l in text.splitlines() if start in l).split(start)[1].split('"')[0].split("'")[0]
            self.assertEqual(pick(sh), pick(ps), start)


if __name__ == "__main__":
    unittest.main()
