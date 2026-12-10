import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from pypdf import PdfReader

from scripts.paper import accessibility, build
from scripts.paper.builder import CirclePDFBuilder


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

    def test_metadata_values_must_be_in_the_correct_properties(self):
        config = {
            "metadata": {
                "title": "Example",
                "subtitle": "Paper",
                "author": "Example Author",
                "language": "en",
                "keywords": ["one", "two"],
            },
            "framing": {
                "copyright_notice": {
                    "year": 2026,
                    "holder": "Example Author",
                    "license_name": "CC BY-SA 4.0",
                    "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
                }
            },
        }
        xml = """<x:xmpmeta xmlns:x="adobe:ns:meta/"
          xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
          xmlns:dc="http://purl.org/dc/elements/1.1/"
          xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/">
          <rdf:RDF><rdf:Description>
            <dc:title><rdf:Alt><rdf:li xml:lang="x-default">Example - Paper</rdf:li></rdf:Alt></dc:title>
            <dc:creator><rdf:Seq><rdf:li>Example Author</rdf:li></rdf:Seq></dc:creator>
            <dc:language><rdf:Bag><rdf:li>en</rdf:li></rdf:Bag></dc:language>
            <dc:subject><rdf:Bag><rdf:li>one</rdf:li><rdf:li>two</rdf:li></rdf:Bag></dc:subject>
            <dc:rights><rdf:Alt><rdf:li xml:lang="x-default">© 2026 Example Author. Original
            content licensed under CC BY-SA 4.0.</rdf:li></rdf:Alt></dc:rights>
            <xmpRights:WebStatement>https://creativecommons.org/licenses/by-sa/4.0/</xmpRights:WebStatement>
          </rdf:Description></rdf:RDF>
        </x:xmpmeta>"""
        metadata = Mock()
        reader = Mock(root_object={"/Metadata": metadata})
        metadata.get_data.return_value = xml.encode()
        accessibility.check_metadata(reader, config, "author")
        for source, other in (
            ("dc:creator", "dc:contributor"),
            ("xmpRights:WebStatement", "dc:relation"),
        ):
            with self.subTest(property=source), self.assertRaisesRegex(ValueError, "XMP property"):
                metadata.get_data.return_value = xml.replace(source, other).encode()
                accessibility.check_metadata(reader, config, "author")

    def test_type_3_is_rejected_even_with_unicode_mapping(self):
        report = "Font report header\n------------------\nExample Type 3 Custom yes yes yes 1 0\n"
        with self.assertRaisesRegex(ValueError, "Type 3"):
            accessibility.check_fonts(report, "author.pdf")
        self.assertEqual(
            accessibility.check_fonts(report.replace("Type 3", "Type 1"), "author.pdf"), 1
        )

    def test_review_report_binds_the_checked_sha_and_keeps_advisories(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            pdf = output / "5-basil.pdf"
            pdf.write_bytes(b"built and validated")
            verified = {"academic": build.sha256(pdf)}
            results = [
                {"editions": {"academic": status}} for status in ("passed", "advisory", "passed")
            ]
            source = {"source_commit": "a" * 40, "dirty": False}
            with (
                patch.object(build, "OUTPUT", output),
                patch.object(build, "run_capability", side_effect=results),
            ):
                self.assertTrue(build.verify_preview(output, source, verified))
            report = json.loads((output / "paper-review-report.json").read_text())
            self.assertEqual(report["source_commit"], source["source_commit"])
            self.assertFalse(report["dirty"])
            self.assertEqual(report["artifacts"]["academic"]["sha256"], verified["academic"])
            self.assertEqual(report["artifacts"]["academic"]["links"], "advisory")
            pdf.write_bytes(b"different bytes")
            with (
                patch.object(build, "OUTPUT", output),
                patch.object(build, "run_capability", side_effect=results),
                self.assertRaisesRegex(ValueError, "changed during preview verification"),
            ):
                build.verify_preview(output, source, verified)

    def test_rebuild_invalidates_reports_for_replaced_pdfs(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            review = output / "evidence" / "paper-review-report.json"
            review.parent.mkdir()
            report = output / "paper-build-report.json"
            for path in (review, report):
                path.write_text("from a previous build")

            with (
                patch.object(build, "OUTPUT", output),
                patch.object(build.sys, "argv", ["build", "--edition", "author"]),
                patch.object(build, "first_line", side_effect=OSError("source unavailable")),
                self.assertRaisesRegex(OSError, "source unavailable"),
            ):
                build.main()

            self.assertFalse(review.exists())
            self.assertFalse(report.exists())

    def test_actual_pdfs_expose_required_structure_and_fonts(self):
        config = CirclePDFBuilder("scripts/plop.paper.config.yaml").config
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

    def test_proceedings_metadata_rejects_conflicts_and_journal_fields(self):
        pdf = os.environ.get("PAPER_ACADEMIC_PDF_PATH")
        if not pdf:
            self.skipTest("requires the same-cycle Academic PDF")
        source = PdfReader(pdf)
        config = CirclePDFBuilder("scripts/plop.paper.config.yaml").config
        accessibility.check_metadata(source, config, "academic")
        stream = source.root_object["/Metadata"]
        original = stream.get_data()
        reader = Mock(root_object={"/Metadata": Mock(get_data=Mock(return_value=original))})
        reader.metadata = dict(source.metadata)
        for key in ("/Title", "/Author", "/Subject"):
            with self.subTest(key=key), patch.dict(reader.metadata, {key: "Conflicting value"}):
                with self.assertRaisesRegex(ValueError, f"Info {key} disagrees"):
                    accessibility.check_metadata(reader, config, "academic")
        for before, after, field in (
            (b">book<", b">journal<", "aggregationType"),
            (b"</prism:isbn>", b"</prism:isbn><prism:volume>32</prism:volume>", "volume"),
            (b"</prism:isbn>", b"</prism:isbn><prism:number>4</prism:number>", "number"),
            (b"People, and Practices", b"People, &amp;amp; Practices", "publicationName"),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                reader.root_object["/Metadata"].get_data.return_value = original.replace(
                    before, after
                )
                accessibility.check_metadata(reader, config, "academic")

    def test_manuscript_arrows_are_text_and_keep_their_directions(self):
        for edition in ("author", "academic"):
            with self.subTest(edition=edition):
                pdf = os.environ.get(f"PAPER_{edition.upper()}_PDF_PATH")
                if not pdf:
                    self.skipTest("requires same-cycle generated PDFs")
                root = PdfReader(pdf).root_object["/StructTreeRoot"]
                roles = {node["/S"] for node in accessibility.structure_nodes(root["/K"])}
                # The current manuscript has no equations. Its former Formula tags were arrows.
                self.assertNotIn("/Formula", roles)
                text = subprocess.check_output(["pdftotext", "-enc", "UTF-8", pdf, "-"], text=True)
                text = " ".join(text.split())
                for passage in (
                    "sense → categorize → respond",
                    "sense → analyze → respond",
                    "probe → sense → respond",
                    "act → sense → respond",
                    "Survival → Neutrality",
                    "Neutrality → Generative",
                ):
                    self.assertIn(passage, text)

    def test_author_introduction_headings_are_one_level_below_the_introduction(self):
        pdf = os.environ.get("PAPER_AUTHOR_PDF_PATH")
        if not pdf:
            self.skipTest("requires the same-cycle Author PDF")
        root = PdfReader(pdf).root_object["/StructTreeRoot"]
        titles = set()
        for node in accessibility.structure_nodes(root["/K"]):
            if node["/S"] == "/subsection-heading":
                titles.add(node.get("/T"))
        self.assertTrue(
            {"Audience and boundaries", "How to read and use the Moves", "Pattern format"} <= titles
        )
