import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.paper.check_editions import check_edition, read_report, summarize


class EditionReportTests(unittest.TestCase):
    def test_stale_success_cannot_replace_current_output(self):
        with tempfile.TemporaryDirectory() as directory:
            evidence = Path(directory)
            report = evidence / "paper-links-academic.json"
            summary = report.with_suffix(".md")
            report.write_text('{"status":"passed","findings":[]}')
            summary.write_text("stale details")

            def run(*_, **__):
                self.assertFalse(report.exists())
                self.assertFalse(summary.exists())
                return subprocess.CompletedProcess([], 0)

            with patch("scripts.paper.check_editions.subprocess.run", side_effect=run):
                self.assertEqual(
                    check_edition("links", "academic", evidence)["status"], "incomplete"
                )

    def test_missing_malformed_and_mismatched_evidence_does_not_pass(self):
        cases = (
            None,
            "{",
            '{"status":"failed","findings":["defect"]}',
            '{"status":"passed","findings":["unexpected finding"]}',
            '{"status":"passed","findings":"not a list"}',
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            for report in cases:
                with self.subTest(report=report):
                    if report is not None:
                        path.write_text(report)
                    self.assertEqual(read_report(path, "passed")["status"], "incomplete")

    def test_nonpassing_report_requires_meaningful_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            for invalid in ([], [""], ["   "], [42]):
                with self.subTest(invalid=invalid):
                    path.write_text(json.dumps({"status": "advisory", "findings": invalid}))
                    self.assertEqual(read_report(path, "advisory")["status"], "incomplete")
            path.write_text('{"status":"passed","findings":[]}')
            self.assertEqual(read_report(path, "failed")["status"], "failed")

    def test_both_edition_outcomes_obey_precedence(self):
        for other, first in (
            ("incomplete", "failed"),
            ("advisory", "incomplete"),
            ("passed", "advisory"),
        ):
            for names in (("author", "academic"), ("academic", "author")):
                with self.subTest(first=first, other=other, names=names):
                    results = {
                        names[0]: {
                            "status": other,
                            "findings": [] if other == "passed" else [other],
                        },
                        names[1]: {"status": first, "findings": [first]},
                    }
                    result = summarize(results)
                    self.assertEqual(result["status"], first)
                    self.assertEqual(result["editions"], {names[0]: other, names[1]: first})

    def test_bounded_evidence_notes_omitted_findings(self):
        results = {
            "author": {"status": "failed", "findings": ["x" * 2001] * 50},
            "academic": {"status": "failed", "findings": ["y"] * 51},
        }
        findings = summarize(results)["findings"]
        self.assertEqual(len(findings), 99)
        self.assertEqual(len(findings[0]), 2000)
        self.assertTrue(findings[0].endswith("…"))
        self.assertIn("3 further findings omitted", findings[-1])
