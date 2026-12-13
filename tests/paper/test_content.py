import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.paper import check_content as content
from scripts.paper.academic import lens_markdown, verify_proceedings_metadata
from scripts.paper.scholarly import bibliography_records, latex_citations, reveal_citations

ROOT = Path(__file__).resolve().parents[2]


class PaperContentTests(unittest.TestCase):
    def setUp(self):
        self.builder = content.CirclePDFBuilder(
            str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT)
        )

    def test_evidence_samples_start_middle_end_and_short_or_image_only_content(self):
        with patch.object(content, "plain_text", side_effect=lambda text: text):
            self.assertEqual(content.evidence("A brief note."), ["abriefnote"])
            self.assertEqual(content.evidence("![Image](image.png)"), [])
            paragraphs = [" ".join([word] * 12) for word in ("first", "middle", "last")]
            self.assertEqual(
                content.evidence("\n\n".join(paragraphs)),
                [word * 12 for word in ("first", "middle", "last")],
            )

    def test_page_scope_does_not_accept_other_sections(self):
        blocks = [("one", "a", "missing"), ("two", "b", "present")]
        scopes = content.block_text(blocks, ["first", "missing"], {"a": 1, "b": 2})
        with patch.object(content, "evidence", return_value=["missing"]):
            errors = content.source_errors(blocks[:1], scopes)
        self.assertIn("one", errors[0])

    def test_missing_and_out_of_order_destinations_are_incomplete(self):
        blocks = [("one", "a", ""), ("two", "b", "")]
        for destinations in ({"b": 1}, {"a": 2, "b": 1}):
            with self.subTest(destinations=destinations), self.assertRaises(ValueError):
                content.block_text(blocks, ["a", "b"], destinations)

    def test_repeated_source_uses_each_planned_destination(self):
        blocks = [("same.md", "one", "first"), ("same.md", "two", "second")]
        scopes = content.block_text(blocks, ["first", "second"], {"one": 1, "two": 2})
        with patch.object(content, "evidence", side_effect=lambda text: [text]):
            self.assertEqual(content.source_errors(blocks, scopes), [])

    def test_pdf_citations_are_keyed_and_reject_unknown_sources(self):
        source = "Heading<!-- [@manns-rising-2005] -->"
        self.assertEqual(reveal_citations(source), "Heading [@manns-rising-2005]")
        with patch(
            "scripts.paper.scholarly.bibliography_records",
            return_value=[{"id": "manns-rising-2005"}],
        ):
            self.assertEqual(latex_citations(source), r"Heading \citep{manns-rising-2005}")
            with self.assertRaisesRegex(ValueError, "unknown-work"):
                latex_citations("Heading [@unknown-work]")

    def test_numbered_reference_must_match_its_bibtex_identity(self):
        records = bibliography_records()
        with self.assertRaisesRegex(ValueError, "reference 1"):
            content.reference_numbering("[1] Unrelated work", records)

    def test_citation_context_rejects_wrong_reference(self):
        with patch.object(content, "plain_text", side_effect=lambda text: text):
            errors = content.citation_context_errors(
                "lens", "A source [@known-work]", "A source [2]", {"known-work": "1"}
            )
        self.assertEqual(
            errors, ["lens: citation known-work is missing or points to the wrong reference"]
        )

    def test_right_margin_folio_does_not_interrupt_citation_context(self):
        page = "A source by Whitelaw\n\n" + " " * 45 + "7\n"
        following = " [3] describes leadership."
        extracted = content.without_folio(page, 7) + following
        with patch.object(content, "plain_text", side_effect=lambda text: text):
            source = "A source by Whitelaw [@whitelaw-2020]"
            numbers = {"whitelaw-2020": "3"}
            self.assertEqual(
                content.citation_context_errors("lens", source, extracted, numbers), []
            )
            self.assertTrue(
                content.citation_context_errors(
                    "lens", source, extracted.replace("[3]", "[2]"), numbers
                )
            )
        self.assertEqual(content.without_folio(page, 8), page)
        self.assertEqual(content.without_folio("7\n", 7), "7\n")

    def test_same_page_boundaries_remain_inclusive(self):
        blocks = [("one", "a", ""), ("two", "b", "")]
        scopes = content.block_text(blocks, ["shared", "next"], {"a": 1, "b": 1})
        self.assertEqual(scopes["a"][2], "shared")

    def test_subprocess_timeout_is_bounded(self):
        with patch.object(
            content.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 60)
        ):
            with self.assertRaises(subprocess.TimeoutExpired):
                content.plain_text("text")

    def test_timeout_and_bad_config_write_incomplete_report(self):
        failures = [subprocess.TimeoutExpired("pdftotext", 60), KeyError("framing")]
        for failure in failures:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                report = str(Path(directory) / "report.json")
                with (
                    patch.object(
                        content.sys, "argv", ["check", "config", "pdf", "--report", report]
                    ),
                    patch.object(content, "CirclePDFBuilder", side_effect=failure),
                ):
                    self.assertEqual(content.main(), 2)
                self.assertEqual(json.loads(Path(report).read_text())["status"], "incomplete")

    def test_confirmed_failure_retains_incomplete_findings(self):
        def result(_builder, _text, _destinations, incomplete, *, shared_pages):
            incomplete.append("citation conversion unavailable")
            return ["discussion fragment missing"]

        with tempfile.TemporaryDirectory() as directory:
            report = str(Path(directory) / "report.json")
            with (
                patch.object(content.sys, "argv", ["check", "config", "pdf", "--report", report]),
                patch.object(content, "CirclePDFBuilder"),
                patch.object(content, "run_tool", return_value=""),
                patch.object(content, "check_content", side_effect=result),
            ):
                self.assertEqual(content.main(), 1)
            data = json.loads(Path(report).read_text())
            self.assertEqual(data["status"], "failed")
            self.assertEqual(
                data["findings"], ["discussion fragment missing", "citation conversion unavailable"]
            )

    def test_builder_normalizes_abstract_and_reserves_collisions(self):
        self.builder.config["framing"]["abstract_anchor"] = "Abstract heading!"
        self.builder.config["body"]["introduction_anchor"] = "abstract-heading"
        blocks, _, _ = content.plan(self.builder)
        self.assertEqual(blocks[0][1], "abstract-heading")
        self.assertEqual(blocks[1][1], "abstract-heading-2")

    def test_pattern_coverage_does_not_depend_on_toc_flag(self):
        self.builder.config["sections"][0]["include_in_toc"] = "false"
        blocks, sections, _ = content.plan(self.builder)
        pattern = sections[0]["patterns"][0]
        self.assertIn(pattern["anchor"], [block[1] for block in blocks])

    def test_lens_labels_keep_their_paragraphs_and_nested_options(self):
        markdown = (
            "#### Three paradigms\n\n"
            "**Survival**\n\nProtection.\n\nPossible responses:\n\n- Protect what is.\n\n"
            "**Neutrality**\n\nOpenness.\n\n"
            "#### Another prompt\n\nA separate paragraph."
        )
        self.assertEqual(
            lens_markdown(markdown),
            "#### Three paradigms\n\n"
            "Survival\n\n:   Protection.\n\n    Possible responses:\n\n    - Protect what is.\n\n"
            "Neutrality\n\n:   Openness.\n\n"
            "#### Another prompt\n\nA separate paragraph.",
        )

    def test_academic_metadata_validates_the_rendered_proceedings(self):
        first_page = (
            "MICHAEL BASIL, Self, USA\n"
            "Human-centered computing → Collaborative and social computing theory, concepts and paradigms\n"
            "Michael Basil. 2027. Circle3. ACM, New York, NY, USA\n"
            "PLoP 2026, October 19–22, 2026, Strathmere Country Retreat, Ottawa, Ontario, Canada\n"
            "Correspondence: michael@basil.one\n"
            "© 2027 Copyright held by the owner/author(s).\n"
            "Hillside ISBN 978-1-941652-24-4\n"
            "https://doi.org/10.64346/PLoP2026p05\n"
            "The text discusses ‘People &amp; Practices’ and Vol. 32, No. 4.\n"
        )
        metadata = {
            **self.builder.config["proceedings"],
            "short_title": "Circle3",
            "email": self.builder.config["metadata"]["email"],
        }
        with patch(
            "scripts.paper.academic.subprocess.check_output", return_value=first_page
        ) as extract:
            verify_proceedings_metadata(Path("candidate.pdf"), metadata)
            for text, error in (
                (first_page.replace("Self, USA", "Self"), "Self, USA"),
                (
                    first_page.replace("Strathmere Country", "Strathmere &amp; Country"),
                    "Strathmere",
                ),
            ):
                with (
                    self.subTest(error=error, text=text),
                    self.assertRaisesRegex(ValueError, error),
                ):
                    extract.return_value = text
                    verify_proceedings_metadata(Path("candidate.pdf"), metadata)


@unittest.skipUnless(os.environ.get("PAPER_PDF_PATH"), "requires same-cycle generated PDF")
class ActualPaperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder = content.CirclePDFBuilder(
            str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT)
        )
        cls.options = {"shared_pages": os.environ.get("PAPER_EDITION") == "academic"}
        pdf = os.environ["PAPER_PDF_PATH"]
        cls.text = content.run_tool(["pdftotext", "-layout", pdf, "-"])
        dests = content.run_tool(["pdfinfo", "-dests", pdf])
        cls.destinations = {
            name: int(page)
            for page, name in re.findall(r'(?m)^\s*(\d+)\s+\[.*?\]\s+"([^"]+)"\s*$', dests)
        }

    def test_actual_pdf_passes_and_missing_body_page_fails(self):
        self.assertEqual(
            content.check_content(self.builder, self.text, self.destinations, **self.options), []
        )
        blocks, _, _ = content.plan(self.builder)
        pattern = next(block for block in blocks if block[0].startswith("_moves/"))
        start = self.destinations[pattern[1]]
        next_block = blocks[blocks.index(pattern) + 1]
        end = self.destinations[next_block[1]]
        pages = self.text.split("\f")
        for index in range(start, end - 1):
            pages[index] = ""
        errors = content.check_content(
            self.builder, "\f".join(pages), self.destinations, **self.options
        )
        self.assertTrue(any(pattern[0] in error and "fragment" in error for error in errors))

    def test_actual_pdf_missing_citation_marker_fails(self):
        corrupted = re.sub(r"(developed by Dave Snowden\s*)\[2\]", r"\1", self.text)
        self.assertNotEqual(corrupted, self.text)
        errors = content.check_content(self.builder, corrupted, self.destinations, **self.options)
        self.assertTrue(any("snowden-boone-2007" in error for error in errors))

    def test_actual_pdf_wrong_whitelaw_citation_fails(self):
        corrupted = self.text.replace(
            "Zen Leadership Patterns [3]", "Zen Leadership Patterns [2]", 1
        )
        self.assertNotEqual(corrupted, self.text)
        errors = content.check_content(self.builder, corrupted, self.destinations, **self.options)
        self.assertTrue(any("whitelaw-2020" in error for error in errors))

    def test_actual_pdf_back_matter_order_and_first_page_contact(self):
        pages = self.text.split("\f")
        self.assertIn(self.builder.config["metadata"]["email"], pages[0])
        body = "\n".join(pages[self.destinations["conclusion"] - 1 :])
        headings = re.findall(
            r"(?m)^[ \t]*(?:\d+[ \t]+)?(Conclusion)[ \t]*$"
            r"|^[ \t]*(Acknowledgements|References)[ \t]*$"
            r"|^[ \t]*(APPENDIX|A[ \t]+Leadership Lenses)[ \t]*$",
            body,
        )
        ordered = [" ".join(next(title for title in match if title).split()) for match in headings]
        appendix = "A Leadership Lenses" if self.options["shared_pages"] else "APPENDIX"
        self.assertEqual(ordered, ["Conclusion", "Acknowledgements", "References", appendix])

    def test_actual_pdf_uses_the_approved_acknowledgement_and_appendix_labels(self):
        text = " ".join(self.text.split())
        self.assertEqual(text.count("Explore in the appendix"), 3)
        self.assertIn("work on labeling and deliberate silence", text)

    def test_actual_pdf_localizes_the_failure_mode_separator_to_academic(self):
        text = " ".join(self.text.split())
        gap = " — " if self.options["shared_pages"] else " "
        for heading in ("No One Shows Up", "Lack of Visibility"):
            self.assertIn(f"{heading}{gap}Description:", text)

    def test_author_paragraph_and_rating_prompt_keep_their_opening_groups(self):
        if self.options["shared_pages"]:
            self.skipTest("Author edition pagination")
        pages = [content.compact(page) for page in self.text.split("\f")]
        context = (
            "As circumstances change, the Circle may continue as a small recurring group, "
            "evolve into a broader coalition or community of practice, "
            "or adjourn when its purpose has been fulfilled."
        )
        fear = (
            "When fear is present across conversations, how strongly does each type of energy "
            "show up? Driver (1–10)"
        )
        reflection = (
            "Take a moment to notice: what feels consistent where their energy shifts "
            "and how those patterns may be shaping the experience between you"
        )
        paradigm = "Generative The primary orientation is possibility."
        for group in (context, fear, reflection, paradigm):
            with self.subTest(group=group):
                self.assertTrue(any(content.compact(group) in page for page in pages))

    def test_actual_pdf_wrong_reference_number_fails(self):
        corrupted, replacements = re.subn(
            r"(?m)^([ \t]*)\[1\]([ \t]+Mary Lynn Manns)",
            r"\1[999]\2",
            self.text,
            count=1,
        )
        self.assertEqual(replacements, 1)
        errors = content.check_content(self.builder, corrupted, self.destinations, **self.options)
        self.assertTrue(any("consecutive numbers" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
