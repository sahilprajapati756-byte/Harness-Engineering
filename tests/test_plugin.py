"""Structural checks for the plugin: manifests, skills, references and examples."""

import json
import re
import unittest
from pathlib import Path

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
        for path in list((ROOT / "skills").rglob("*.md")):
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
                            "work-log.json", "runs.jsonl", "scoring.json", "verifier.md", "data.json", "CLAUDE.md",
                            "package.json", ".mcp.json"):
                    continue  # project files the skills create, not plugin files
                self.assertTrue(candidates, f"{path.relative_to(ROOT)} mentions {name}, which is not in the plugin")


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

    def test_example_verifiers_are_read_only(self):
        for agent in (ROOT / "examples").glob("*/.claude/agents/verifier.md"):
            tools = frontmatter(agent).get("tools", "")
            self.assertNotIn("Edit", tools, agent)
            self.assertNotIn("Write", tools, agent)


if __name__ == "__main__":
    unittest.main()
