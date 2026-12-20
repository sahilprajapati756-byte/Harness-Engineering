import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness_engineering import cli  # noqa: E402
from harness_engineering.check import check_scorecard  # noqa: E402
from harness_engineering.config import ConfigError, load, parse  # noqa: E402
from harness_engineering.diff import compare  # noqa: E402
from harness_engineering.evidence import check_quotes  # noqa: E402
from harness_engineering.extract import extract_text  # noqa: E402
from harness_engineering.ledger import Ledger  # noqa: E402
from harness_engineering.report import build  # noqa: E402
from harness_engineering.scaffold import doctor, list_templates, new_project  # noqa: E402
from harness_engineering.scoring import decide  # noqa: E402


def scores(**kw):
    return {k: kw[k] for k in ("C1", "C2", "C3", "C4", "C5", "C6")}


class ProjectCase(unittest.TestCase):
    """Each test gets a fresh résumé-screener project in a temp folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "proj"
        new_project("resume-screener", self.root, samples=True)
        self.cfg = load(self.root)
        self._cwd = os.getcwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self._cwd)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = cli.main(list(args))
        return code, out.getvalue()


class ScoringTests(ProjectCase):
    def test_worked_example_from_the_video(self):
        before = decide(self.cfg, scores(C1=5, C2=5, C3=5, C4=3, C5=3, C6=1))
        self.assertEqual(before.total, Decimal("4.10"))
        self.assertEqual(before.label, "Shortlist")
        after = decide(self.cfg, scores(C1=5, C2=3, C3=5, C4=3, C5=3, C6=1))
        self.assertEqual(after.total, Decimal("3.60"))
        self.assertEqual(after.label, "Maybe")

    def test_threshold_is_exact_not_floating_point(self):
        d = decide(self.cfg, scores(C1=5, C2=5, C3=3, C4=3, C5=3, C6=1))
        self.assertEqual(d.total, Decimal("3.80"))
        self.assertEqual(d.label, "Shortlist")

    def test_mandatory_criterion_overrides_total(self):
        d = decide(self.cfg, scores(C1=1, C2=5, C3=5, C4=5, C5=5, C6=5))
        self.assertEqual(d.label, "Not recommended")

    def test_high_total_but_weak_performance_is_not_shortlisted(self):
        d = decide(self.cfg, scores(C1=5, C2=1, C3=5, C4=5, C5=5, C6=5))
        self.assertEqual(d.label, "Maybe")

    def test_weights_must_sum_to_one(self):
        data = json.loads((self.root / "harness.json").read_text(encoding="utf-8"))
        data["criteria"][0]["weight"] = 0.5
        with self.assertRaises(ConfigError):
            parse(data, self.root)

    def test_unknown_criterion_in_rule_is_rejected(self):
        data = json.loads((self.root / "harness.json").read_text(encoding="utf-8"))
        data["decisions"][0]["when"] = {"left": "C9", "op": ">", "right": 1}
        with self.assertRaises(ConfigError):
            parse(data, self.root)


class EvidenceTests(unittest.TestCase):
    SOURCE = (
        "Closed 186 enrolments in FY24, 121% of annual target; ranked 3rd of 28 counsellors.\n"
        "Took ownership of the weekend enquiry queue after response times slip-\nped badly.\n"
        "Wrote a \u201cprompt library\u201d \u2014 used by 12 people."
    )

    def found(self, q):
        return check_quotes([q], self.SOURCE)[0]

    def test_exact_and_case_insensitive(self):
        self.assertTrue(self.found("121% of annual target").found)
        self.assertTrue(self.found("CLOSED 186 ENROLMENTS").found)

    def test_typography_and_line_breaks(self):
        self.assertTrue(self.found('Wrote a "prompt library" - used by 12 people').found)
        self.assertTrue(self.found("after response times slipped badly").found)

    def test_ellipsis_joins_fragments_in_order(self):
        self.assertTrue(self.found("Closed 186 enrolments ... ranked 3rd of 28").found)
        self.assertFalse(self.found("ranked 3rd of 28 ... Closed 186 enrolments").found)

    def test_invented_and_trivial_quotes_fail(self):
        self.assertFalse(self.found("exceeded target every quarter").found)
        self.assertFalse(self.found("target").found)


class CheckTests(ProjectCase):
    def card(self, **overrides):
        base = {
            "item_id": "abc",
            "scores": {
                cid: {"score": 1, "evidence": [], "reason": "none"} for cid in self.cfg.criterion_ids
            },
        }
        base["scores"].update(overrides)
        return base

    def test_minimum_scores_need_no_evidence(self):
        r = check_scorecard(self.cfg, self.card(), "text")
        self.assertEqual(r.status, "pass")
        self.assertEqual(r.computed["decision"], "Not recommended")

    def test_score_without_quote_fails(self):
        r = check_scorecard(self.cfg, self.card(C2={"score": 5, "evidence": [], "reason": "x"}), "text")
        self.assertEqual(r.status, "fail")
        self.assertIn("missing_evidence", [i.code for i in r.issues])

    def test_invented_quote_fails(self):
        c = self.card(C2={"score": 5, "evidence": ["achieved 150% of target"], "reason": "x"})
        r = check_scorecard(self.cfg, c, "Consistently exceeded targets.")
        self.assertIn("quote_not_found", [i.code for i in r.issues])

    def test_off_scale_score_fails(self):
        r = check_scorecard(self.cfg, self.card(C1={"score": 4, "evidence": ["x" * 20], "reason": "x"}), "x" * 20)
        self.assertIn("invalid_score", [i.code for i in r.issues])

    def test_claimed_total_mismatch_is_reported(self):
        c = self.card()
        c["total"] = 4.2
        c["recommendation"] = "Shortlist"
        codes = [i.code for i in check_scorecard(self.cfg, c, "t").issues]
        self.assertIn("total_mismatch", codes)
        self.assertIn("decision_mismatch", codes)


class LedgerTests(ProjectCase):
    def test_second_run_finds_nothing_new(self):
        ledger = Ledger(self.cfg)
        pending = ledger.pending()
        self.assertEqual(len(pending), 4)
        for p in pending:
            ledger.record(p["sha256"], p["path"], "done")
        ledger.save()
        self.assertEqual(Ledger(self.cfg).pending(), [])

    def test_failed_files_are_retried_and_revisions_detected(self):
        ledger = Ledger(self.cfg)
        items = ledger.pending()
        ledger.record(items[0]["sha256"], items[0]["path"], "failed")
        for p in items[1:]:
            ledger.record(p["sha256"], p["path"], "done")
        ledger.save()
        revised = self.root / items[1]["path"]
        revised.write_text(revised.read_text(encoding="utf-8") + "\nNew line.", encoding="utf-8")
        states = {p["path"]: p["state"] for p in Ledger(self.cfg).pending()}
        self.assertEqual(states[items[0]["path"]], "retry")
        self.assertEqual(states[items[1]["path"]], "revised")

    def test_same_content_under_two_names_is_a_duplicate(self):
        src = self.root / "inbox" / "ananya-rao.txt"
        shutil.copy(src, self.root / "inbox" / "resume.txt")
        states = [p["state"] for p in Ledger(self.cfg).scan()]
        self.assertEqual(states.count("duplicate"), 1)

    def test_temp_and_hidden_files_are_ignored(self):
        (self.root / "inbox" / "~$draft.docx").write_text("x", encoding="utf-8")
        names = [Path(p["path"]).name for p in Ledger(self.cfg).scan()]
        self.assertNotIn("~$draft.docx", names)
        self.assertNotIn(".gitkeep", names)


class ExtractTests(unittest.TestCase):
    def test_docx(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            path = tmp / "cv.docx"
            xml = (
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                "<w:p><w:r><w:t>Achieved 120% of target</w:t></w:r></w:p>"
                "<w:p><w:r><w:t>Line two</w:t></w:r></w:p></w:body></w:document>"
            )
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("word/document.xml", xml)
            self.assertEqual(extract_text(path), "Achieved 120% of target\nLine two")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class EndToEndTests(ProjectCase):
    def write_card(self, folder, item, scores_, label, text_rel, ev):
        card = {
            "item_id": item,
            "label": label,
            "source": "inbox/x.txt",
            "text": text_rel,
            "scores": {
                cid: {"score": s, "evidence": [ev] if s > 1 else [], "reason": "r"} for cid, s in scores_.items()
            },
            "review": {"verdict": "confirm", "confidence": "high"},
        }
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{item}.json").write_text(json.dumps(card), encoding="utf-8")

    def test_pipeline_report_and_diff(self):
        code, out = self.run_cli("pending", "--extract", "--json")
        self.assertEqual(code, 0)
        pending = json.loads(out)["pending"]
        ananya = next(p for p in pending if "ananya" in p["path"])
        quote = "121% of annual target"

        day = self.cfg.scorecard_dir / "2026-01-05"
        self.write_card(day, ananya["id"], scores(C1=5, C2=5, C3=5, C4=3, C5=3, C6=1), "Ananya", ananya["text"], quote)
        self.write_card(day, "bad", scores(C1=5, C2=5, C3=5, C4=5, C5=5, C6=5), "Invented", ananya["text"], "won every award there is")

        code, out = self.run_cli("check", str(day / f"{ananya['id']}.json"), "--write", "--json")
        self.assertEqual(code, 0, out)
        code, _ = self.run_cli("check", str(day / "bad.json"), "--json")
        self.assertEqual(code, 1)

        code, out = self.run_cli("report", "--date", "2026-01-05", "--json")
        self.assertEqual(code, 0)
        report = (self.root / json.loads(out)["report"]).read_text(encoding="utf-8")
        self.assertIn("Ananya · Shortlist (4.10)", report)
        overview = report.split("## Overview")[1].split("##")[0]
        self.assertLess(overview.index("Shortlist"), overview.index("Needs attention"))
        self.assertIn("## Needs attention", report)
        self.assertIn("Invented", report)

        replay = self.cfg.work_dir / "replay" / "L-001"
        self.write_card(replay, ananya["id"], scores(C1=5, C2=3, C3=5, C4=3, C5=3, C6=1), "Ananya", ananya["text"], quote)
        self.write_card(replay, "bad", scores(C1=5, C2=5, C3=5, C4=5, C5=5, C6=5), "Invented", ananya["text"], "won every award there is")
        res = compare(self.cfg, day, replay)
        self.assertEqual(len(res["changes"]), 1)
        self.assertEqual(res["changes"][0]["decision"], ["Shortlist", "Maybe"])

    def test_record_runlog_and_rerun(self):
        code, out = self.run_cli("pending", "--json")
        for p in json.loads(out)["pending"]:
            self.assertEqual(self.run_cli("record", p["id"], "--status", "done")[0], 0)
        code, out = self.run_cli("pending", "--json")
        self.assertEqual(json.loads(out)["count"], 0)
        self.run_cli("runlog", "add", "no_new", "--detail", "nothing")
        code, out = self.run_cli("runlog", "show", "--json")
        self.assertEqual(json.loads(out)[-1]["status"], "no_new")

    def test_score_command(self):
        code, out = self.run_cli("score", "C1=5", "C2=5", "C3=5", "C4=3", "C5=3", "C6=1", "--json")
        self.assertEqual(json.loads(out)["decision"], "Shortlist")


class ScaffoldTests(unittest.TestCase):
    def test_every_template_scaffolds_and_passes_doctor(self):
        for name in list_templates():
            tmp = Path(tempfile.mkdtemp())
            try:
                root = tmp / name
                new_project(name, root)
                self.assertTrue((root / ".claude" / "settings.json").exists(), name)
                self.assertTrue((root / ".gitignore").exists(), name)
                self.assertTrue(any((root / ".claude" / "skills").glob("*/SKILL.md")), name)
                levels = [f["level"] for f in doctor(root)]
                self.assertNotIn("fail", levels, (name, doctor(root)))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)

    def test_refuses_non_empty_folder(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "x.txt").write_text("x", encoding="utf-8")
            with self.assertRaises(ConfigError):
                new_project("starter", tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
