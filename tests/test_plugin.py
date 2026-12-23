"""Structural checks for the plugin: manifests, skills, references and examples."""

import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def frontmatter(path: Path) -> dict:
    m = FRONTMATTER.match(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


class ManifestTests(unittest.TestCase):
    def test_manifests_parse_and_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "harness-engineering")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertEqual(market["plugins"][0]["source"], "./")


class SkillTests(unittest.TestCase):
    def test_expected_skills_exist(self):
        names = {p.parent.name for p in SKILLS}
        for n in ("harness", "harness-context", "harness-tools", "harness-output", "harness-verify",
                  "harness-memory", "harness-automate", "harness-status", "calibrate"):
            self.assertIn(n, names)

    def test_frontmatter(self):
        for path in SKILLS:
            fm = frontmatter(path)
            self.assertEqual(fm.get("name"), path.parent.name, path)
            self.assertGreater(len(fm.get("description", "")), 40, path)

    def test_calibrate_is_owner_only(self):
        self.assertEqual(frontmatter(ROOT / "skills" / "calibrate" / "SKILL.md").get("disable-model-invocation"), "true")

    def test_every_plugin_path_reference_exists(self):
        pattern = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)")
        for path in [*(ROOT / "skills").rglob("*.md"), ROOT / "hooks" / "hooks.json"]:
            for ref in pattern.findall(path.read_text(encoding="utf-8")):
                ref = ref.rstrip(".`,)")
                self.assertTrue((ROOT / ref).exists(), f"{path.relative_to(ROOT)} refers to missing {ref}")

    def test_templates_mentioned_in_skills_exist(self):
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            for name in re.findall(r"`([a-z-]+\.(?:md|html|json|ps1|sh))`", text):
                candidates = list((ROOT / "skills").rglob(name)) + list((ROOT / "kit").glob(name))
                if name in ("SKILL.md", "state.json", "settings.json", "brief.md", "rules.md", "good-example.md",
                            "tools.md", "spec.md", "template.md", "template.html", "lessons.md", "decisions.md",
                            "work-log.json", "runs.jsonl", "scoring.json", "answers.md", "checklist.md", "data.json", "CLAUDE.md",
                            "package.json", ".mcp.json"):
                    continue  # project files the skills create, not plugin files
                self.assertTrue(candidates, f"{path.relative_to(ROOT)} mentions {name}, which is not in the plugin")


class ReadmeTests(unittest.TestCase):
    def test_every_local_link_works(self):
        for doc in [ROOT / "README.md", *(ROOT / "examples").glob("*/README.md")]:
            for a, b in re.findall(r'\]\(([^)]+)\)|(?:src|href)="([^"]+)"', doc.read_text(encoding="utf-8")):
                link = (a or b).split("#")[0]
                if link and not link.startswith("http"):
                    self.assertTrue((doc.parent / link).exists(), f"{doc.relative_to(ROOT)} links to missing {link}")

    def test_the_wheel_works_as_a_plain_image(self):
        """GitHub shows it with <img>: scripts and outside files would not load."""
        svg = (ROOT / "assets" / "harness-wheel.svg").read_text(encoding="utf-8")
        ElementTree.fromstring(svg)
        self.assertNotIn("<script", svg)
        self.assertEqual(re.findall(r'(?:href|src)="[^#"]', svg), [])


class ExampleTests(unittest.TestCase):
    def test_examples_have_no_unfilled_placeholders(self):
        for path in (ROOT / "examples").rglob("*"):
            if path.is_file() and path.suffix in (".md", ".json") and path.name != "template.md":
                self.assertNotIn("{{", path.read_text(encoding="utf-8"), path)

    def test_example_json_parses_and_layers_are_set(self):
        for state in (ROOT / "examples").glob("*/harness/state.json"):
            data = json.loads(state.read_text(encoding="utf-8"))
            self.assertIn(data["kind"], ("repeating", "build"))
            self.assertEqual(set(data["layers"]),
                             {"context", "tools", "output", "verification", "memory", "automation"})
        for settings in (ROOT / "examples").glob("*/.claude/settings.json"):
            self.assertIn("deny", json.loads(settings.read_text(encoding="utf-8"))["permissions"])

    def test_example_is_a_finished_harness(self):
        """The same files the setup lock asks for."""
        needed = re.findall(r"(?:harness/[\w/-]+|CLAUDE)\.(?:md|txt)", (ROOT / "hooks" / "harness.sh").read_text(encoding="utf-8")
                            .split("missing() {")[1].split("\n}")[0])
        self.assertEqual(len(needed), 8)
        for example in (ROOT / "examples").iterdir():
            self.assertEqual(json.loads((example / "harness/state.json").read_text(encoding="utf-8"))["setup"], "complete")
            for rel in needed:
                self.assertTrue((example / rel).exists(), f"{example.name} has no {rel}")


class VerifierTests(unittest.TestCase):
    AGENT = ROOT / "agents" / "verifier.md"

    def test_it_cannot_edit(self):
        tools = [t.strip() for t in frontmatter(self.AGENT)["tools"].split(",")]
        self.assertIn("Read", tools)
        for t in ("Edit", "Write", "NotebookEdit", "Agent", "*"):
            self.assertNotIn(t, tools)

    def test_it_may_confirm_and_must_answer_with_a_verdict(self):
        text = self.AGENT.read_text(encoding="utf-8")
        self.assertIn("You may confirm", text)
        self.assertIn('"verdict": "confirm | correct | escalate"', text)

    def test_every_workflow_calls_it_by_its_full_name(self):
        flows = list((ROOT / "skills").rglob("job-skill-*.md")) + list((ROOT / "examples").glob("*/.claude/skills/*/SKILL.md"))
        self.assertEqual(len(flows), 4)
        for path in flows + [ROOT / "skills" / "harness-verify" / "SKILL.md"]:
            self.assertIn("harness-engineering:verifier", path.read_text(encoding="utf-8"), path)


if __name__ == "__main__":
    unittest.main()
