"""Tests for kit/harness_kit.py, the exact-check half of a harness."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("harness_kit", ROOT / "kit" / "harness_kit.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)

SAMPLES = ROOT / "examples" / "resume-screener" / "inbox"


def scores(**kw):
    return {k: kw[k] for k in ("C1", "C2", "C3", "C4", "C5", "C6")}


class ProjectCase(unittest.TestCase):
    """A fresh scoring project with the four sample résumés in its inbox."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "proj"
        h = self.root / "harness"
        (h / "checks").mkdir(parents=True)
        (h / "context").mkdir()
        shutil.copytree(SAMPLES, self.root / "inbox")
        shutil.copy(ROOT / "kit" / "scoring.example.json", h / "checks" / "scoring.json")
        (h / "context" / "rules.md").write_text("C1 C2 C3 C4 C5 C6", encoding="utf-8")
        (h / "state.json").write_text(json.dumps({"kind": "repeating", "inbox_path": "inbox",
                                                  "extensions": [".txt", ".md", ".docx"]}), encoding="utf-8")
        self._cwd = os.getcwd()
        os.chdir(self.root)
        self.p = kit.Project.find()

    def tearDown(self):
        os.chdir(self._cwd)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_kit(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = kit.main(list(args))
        return code, out.getvalue()


class SetupTests(ProjectCase):
    def test_install_copies_the_kit_exactly(self):
        self.assertEqual(self.run_kit("install")[0], 0)
        self.assertEqual((self.root / "harness/checks/harness_kit.py").read_bytes().replace(b"\r\n", b"\n"),
                         (ROOT / "kit/harness_kit.py").read_bytes().replace(b"\r\n", b"\n"))
        self.assertIn("up to date", self.run_kit("install")[1])

    def test_install_refuses_outside_a_harness(self):
        os.chdir(self.tmp)
        self.assertEqual(self.run_kit("install")[0], 2)

    def test_selftest_catches_an_invented_quote_with_and_without_scoring(self):
        before = sorted(self.root.rglob("*"))
        self.assertEqual(self.run_kit("selftest", "inbox/rohan-mehta.txt")[0], 0)
        self.assertEqual(sorted(self.root.rglob("*")), before)
        (self.root / "harness/checks/scoring.json").unlink()
        self.assertEqual(self.run_kit("selftest", "inbox/rohan-mehta.txt")[0], 0)

    def test_selftest_fails_when_the_quote_check_is_broken(self):
        real, kit.find_quote = kit.find_quote, lambda quote, source: (True, "")
        try:
            self.assertEqual(self.run_kit("selftest", "inbox/rohan-mehta.txt")[0], 1)
        finally:
            kit.find_quote = real


class ScoringTests(ProjectCase):
    def test_worked_example_from_the_video(self):
        sc = self.p.scoring
        before = sc.decide(scores(C1=5, C2=5, C3=5, C4=3, C5=3, C6=1))
        self.assertEqual((before["total"], before["decision"]), (4.1, "Shortlist"))
        after = sc.decide(scores(C1=5, C2=3, C3=5, C4=3, C5=3, C6=1))
        self.assertEqual((after["total"], after["decision"]), (3.6, "Maybe"))

    def test_threshold_is_exact(self):
        sc = self.p.scoring
        self.assertEqual(sc.total(scores(C1=5, C2=5, C3=3, C4=3, C5=3, C6=1)), Decimal("3.80"))
        self.assertEqual(sc.decide(scores(C1=5, C2=5, C3=3, C4=3, C5=3, C6=1))["decision"], "Shortlist")

    def test_mandatory_criterion_overrides_total(self):
        self.assertEqual(self.p.scoring.decide(scores(C1=1, C2=5, C3=5, C4=5, C5=5, C6=5))["decision"], "Not recommended")

    def test_weak_performance_is_not_shortlisted(self):
        self.assertEqual(self.p.scoring.decide(scores(C1=5, C2=1, C3=5, C4=5, C5=5, C6=5))["decision"], "Maybe")

    def test_bad_configs_are_rejected(self):
        base = json.loads((ROOT / "kit" / "scoring.example.json").read_text(encoding="utf-8"))
        bad_weight = json.loads(json.dumps(base))
        bad_weight["criteria"][0]["weight"] = 0.5
        bad_rule = json.loads(json.dumps(base))
        bad_rule["decisions"][0]["when"] = {"left": "C9", "op": ">", "right": 1}
        for data in (bad_weight, bad_rule):
            with self.assertRaises(kit.KitError):
                kit.Scoring(data)

    def test_default_display_order_puts_rejection_last(self):
        data = json.loads((ROOT / "kit" / "scoring.example.json").read_text(encoding="utf-8"))
        del data["display_order"]
        self.assertEqual(kit.Scoring(data).display_order[0], "Shortlist")
        self.assertEqual(kit.Scoring(data).display_order[-2], "Not recommended")


class EvidenceTests(unittest.TestCase):
    SOURCE = (
        "**Sales Executive**, a SaaS startup.\n"
        "Closed 186 enrolments in FY24, 121% of annual target; ranked 3rd of 28 counsellors.\n"
        "Took ownership of the weekend enquiry queue after response times slip-\nped badly.\n"
        "Wrote a \u201cprompt library\u201d \u2014 used by 12 people."
    )

    def found(self, q):
        return kit.find_quote(q, kit.normalise(self.SOURCE))[0]

    def test_exact_case_and_markdown(self):
        self.assertTrue(self.found("121% of annual target"))
        self.assertTrue(self.found("CLOSED 186 ENROLMENTS"))
        self.assertTrue(self.found("Sales Executive, a SaaS startup"))

    def test_typography_and_line_breaks(self):
        self.assertTrue(self.found('Wrote a "prompt library" - used by 12 people'))
        self.assertTrue(self.found("after response times slipped badly"))

    def test_ellipsis_fragments_in_order(self):
        self.assertTrue(self.found("Closed 186 enrolments ... ranked 3rd of 28"))
        self.assertFalse(self.found("ranked 3rd of 28 ... Closed 186 enrolments"))

    def test_invented_and_trivial_quotes_fail(self):
        self.assertFalse(self.found("exceeded quota by 40% in 2024"))
        self.assertFalse(self.found("target"))


class CheckTests(ProjectCase):
    def card(self, **over):
        c = {"item_id": "x", "scores": {cid: {"score": 1, "evidence": [], "reason": "r"} for cid in self.p.scoring.ids}}
        c["scores"].update(over)
        return c

    def test_minimum_scores_need_no_evidence(self):
        r = kit.check_result(self.p, self.card(), "text")
        self.assertEqual((r["status"], r["computed"]["decision"]), ("pass", "Not recommended"))

    def test_errors_are_reported(self):
        cases = {
            "missing_evidence": self.card(C2={"score": 5, "evidence": [], "reason": "x"}),
            "quote_not_found": self.card(C2={"score": 5, "evidence": ["achieved 150% of target"], "reason": "x"}),
            "invalid_score": self.card(C1={"score": 4, "evidence": ["x" * 20], "reason": "x"}),
        }
        for code, card in cases.items():
            r = kit.check_result(self.p, card, "Consistently exceeded targets. " + "x" * 20)
            self.assertEqual(r["status"], "fail", code)
            self.assertIn(code, [i["code"] for i in r["issues"]])

    def test_claimed_values_are_overridden(self):
        c = self.card()
        c.update(total=4.2, recommendation="Shortlist")
        codes = [i["code"] for i in kit.check_result(self.p, c, "t")["issues"]]
        self.assertIn("total_mismatch", codes)
        self.assertIn("decision_mismatch", codes)

    def test_projects_without_scoring_check_every_evidence_list(self):
        (self.root / "harness" / "checks" / "scoring.json").unlink()
        p = kit.Project.find()
        card = {"item_id": "t1", "findings": [{"claim": "a", "evidence": ["refund within 30 days"]},
                                               {"claim": "b", "evidence": ["free shipping worldwide"]}]}
        r = kit.check_result(p, card, "Policy: refund within 30 days of delivery.")
        self.assertEqual(r["status"], "fail")
        self.assertEqual(len([i for i in r["issues"] if i["code"] == "quote_not_found"]), 1)


class WorkLogTests(ProjectCase):
    def test_second_run_finds_nothing_new(self):
        log = kit.WorkLog(self.p)
        pending = log.pending()
        self.assertEqual(len(pending), 4)
        for it in pending:
            log.record(it["sha256"], it["path"], "done", None, None)
        log.save()
        self.assertEqual(kit.WorkLog(self.p).pending(), [])

    def test_retry_revised_duplicate_and_ignored(self):
        log = kit.WorkLog(self.p)
        items = log.pending()
        log.record(items[0]["sha256"], items[0]["path"], "failed", None, None)
        for it in items[1:]:
            log.record(it["sha256"], it["path"], "done", None, None)
        log.save()
        revised = self.root / items[1]["path"]
        revised.write_text(revised.read_text(encoding="utf-8") + "\nNew line.", encoding="utf-8")
        shutil.copy(self.root / items[2]["path"], self.root / "inbox" / "copy.txt")
        (self.root / "inbox" / "~$lock.docx").write_text("x", encoding="utf-8")
        states = {it["path"]: it["state"] for it in kit.WorkLog(self.p).scan()}
        self.assertEqual(states[items[0]["path"]], "retry")
        self.assertEqual(states[items[1]["path"]], "revised")
        self.assertIn("duplicate", states.values())
        self.assertNotIn("inbox/~$lock.docx", states)


class ExtractTests(unittest.TestCase):
    def test_docx(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            path = tmp / "cv.docx"
            xml = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                   "<w:p><w:r><w:t>Achieved 120% of target</w:t></w:r></w:p>"
                   "<w:p><w:r><w:t>Line two</w:t></w:r></w:p></w:body></w:document>")
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("word/document.xml", xml)
            self.assertEqual(kit.extract_text(path), "Achieved 120% of target\nLine two")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class EndToEndTests(ProjectCase):
    def write(self, folder, item_id, sc, text, quote, label):
        folder.mkdir(parents=True, exist_ok=True)
        card = {"item_id": item_id, "label": label, "text": text,
                "scores": {k: {"score": v, "evidence": [quote] if v > 1 else [], "reason": "r"} for k, v in sc.items()},
                "review": {"verdict": "confirm"}}
        (folder / f"{item_id}.json").write_text(json.dumps(card), encoding="utf-8")

    def test_full_run(self):
        code, out = self.run_kit("pending", "--extract", "--json")
        self.assertEqual(code, 0)
        ananya = next(i for i in json.loads(out)["pending"] if "ananya" in i["path"])
        day = self.p.runs_dir / "2026-01-05"
        good = "121% of annual target"
        self.write(day, ananya["id"], scores(C1=5, C2=5, C3=5, C4=3, C5=3, C6=1), ananya["text"], good, "Ananya")
        self.write(day, "bad", scores(C1=5, C2=5, C3=5, C4=5, C5=5, C6=5), ananya["text"], "won every award there is", "Invented")

        self.assertEqual(self.run_kit("check", str(day / f"{ananya['id']}.json"), "--write")[0], 0)
        self.assertEqual(self.run_kit("check", str(day / "bad.json"))[0], 1)

        # Markdown report: best first, invented item under Needs attention.
        code, out = self.run_kit("report", "--date", "2026-01-05", "--format", "md", "--json")
        md = (self.root / json.loads(out)["report"]).read_text(encoding="utf-8")
        self.assertIn("Ananya · Shortlist (4.10)", md)
        self.assertLess(md.index("| Ananya"), md.index("| Invented"))
        self.assertIn("## Needs attention", md)

        # HTML report: the template's placeholder is replaced with the data.
        tpl = ROOT / "skills" / "harness-output" / "styles" / "dashboard.html"
        (self.root / "harness" / "output").mkdir()
        shutil.copy(tpl, self.root / "harness" / "output" / "template.html")
        code, out = self.run_kit("report", "--date", "2026-01-05", "--json")
        html = (self.root / json.loads(out)["report"]).read_text(encoding="utf-8")
        self.assertNotIn(kit.DATA_PLACEHOLDER, html)
        self.assertIn('"label": "Ananya"', html)

        # CSV report.
        code, out = self.run_kit("report", "--date", "2026-01-05", "--format", "csv", "--json")
        csv_text = (self.root / json.loads(out)["report"]).read_text(encoding="utf-8")
        self.assertTrue(csv_text.startswith("date,id,label"))

        # Replay after a lesson: one decision changes, the other result does not.
        replay = self.p.runs_dir / "replay-L-001" / "2026-01-05"
        self.write(replay, ananya["id"], scores(C1=5, C2=3, C3=5, C4=3, C5=3, C6=1), ananya["text"], good, "Ananya")
        self.write(replay, "bad", scores(C1=5, C2=5, C3=5, C4=5, C5=5, C6=5), ananya["text"], "won every award there is", "Invented")
        code, out = self.run_kit("diff", str(day), str(replay), "--json")
        changes = json.loads(out)["changes"]
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["decision"], ["Shortlist", "Maybe"])

    def test_record_runlog_and_rerun(self):
        _, out = self.run_kit("pending", "--json")
        for it in json.loads(out)["pending"]:
            self.assertEqual(self.run_kit("record", it["id"], "--status", "done")[0], 0)
        self.assertEqual(json.loads(self.run_kit("pending", "--json")[1])["count"], 0)
        self.run_kit("runlog", "add", "no_new", "--detail", "nothing")
        self.assertEqual(json.loads(self.run_kit("runlog", "show", "--json")[1])[-1]["status"], "no_new")

    def test_doctor_detects_rule_drift(self):
        self.assertEqual(self.run_kit("doctor")[0], 0)
        (self.root / "harness" / "context" / "rules.md").write_text("C1 only", encoding="utf-8")
        self.assertEqual(self.run_kit("doctor")[0], 1)


class ExampleTests(unittest.TestCase):
    def test_example_kit_copy_is_current(self):
        a = (ROOT / "kit" / "harness_kit.py").read_bytes()
        b = (ROOT / "examples" / "resume-screener" / "harness" / "checks" / "harness_kit.py").read_bytes()
        self.assertEqual(a, b, "examples/resume-screener/harness/checks/harness_kit.py is out of date: copy kit/harness_kit.py over it")


if __name__ == "__main__":
    unittest.main()
