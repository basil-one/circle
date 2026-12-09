import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.paper import accessibility, check_content


class PDFValidationTests(unittest.TestCase):
    def test_validator_requires_explicit_profile_and_zero_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            details = {"failedRules": 0, "failedChecks": 0}
            validation = {
                "profileName": accessibility.PROFILE,
                "compliant": True,
                "details": details,
            }
            raw = {"report": {"jobs": [{"validationResult": [validation]}]}}

            def validate(command, *, stdout, **_):
                self.assertIn("ua2", command)
                json.dump(raw, stdout)
                return type("Result", (), {"returncode": 0})()

            with patch.object(accessibility.subprocess, "run", side_effect=validate):
                accessibility.check_verapdf(Path("candidate.pdf"), report)
                for field in details:
                    with self.subTest(field=field), self.assertRaises(ValueError):
                        details[field] = 1
                        try:
                            accessibility.check_verapdf(Path("candidate.pdf"), report)
                        finally:
                            details[field] = 0

    def test_actual_pdfs_expose_required_structure_and_fonts(self):
        config = check_content.BUILD_PDF.CirclePDFBuilder(
            "scripts/plop.paper.config.yaml"
        ).config
        for edition in ("author", "academic"):
            with self.subTest(edition=edition):
                pdf = os.environ.get(f"PAPER_{edition.upper()}_PDF_PATH")
                if not pdf:
                    self.skipTest("requires same-cycle generated PDFs")
                evidence = accessibility.inspect_pdf(Path(pdf), config, edition)
                self.assertGreater(evidence["paint_and_links"]["links"], 0)
                self.assertEqual(evidence["roles"]["/Title"], 1)
                if edition == "author":
                    self.assertEqual(evidence["roles"]["/Figure"], 12)
