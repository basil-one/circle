import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.paper import builder as BUILD_PDF

ROOT = Path(__file__).resolve().parents[2]


class CopyrightNoticeConfigTests(unittest.TestCase):
    def setUp(self):
        self.builder = BUILD_PDF.CirclePDFBuilder(
            str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT)
        )

    def test_config_supplies_notice_values(self):
        self.assertEqual(
            self.builder._get_copyright_notice(),
            {
                "year": "2026",
                "holder": "Michael Basil",
                "license_name": "CC BY-SA 4.0",
                "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
                "additional_text": "Third-party rights are not covered by this license.",
            },
        )

    def test_notice_is_optional_for_other_editions(self):
        del self.builder.config["framing"]["copyright_notice"]
        self.assertIsNone(self.builder._get_copyright_notice())

    def test_notice_must_be_a_mapping_with_all_fields(self):
        for notice in ("", {"year": "2026", "holder": "Author"}):
            with self.subTest(notice=notice):
                self.builder.config["framing"]["copyright_notice"] = notice
                with self.assertRaises(ValueError):
                    self.builder._get_copyright_notice()

    def test_notice_year_and_license_url_are_validated(self):
        notice = self.builder.config["framing"]["copyright_notice"]
        notice["year"] = "26"
        with self.assertRaisesRegex(ValueError, "four-digit year"):
            self.builder._get_copyright_notice()

        notice["year"] = "2026"
        notice["license_url"] = "javascript:alert(1)"
        with self.assertRaisesRegex(ValueError, "HTTPS URL"):
            self.builder._get_copyright_notice()

        notice["license_url"] = "https://example.test/}{\\input{secrets}"
        with self.assertRaisesRegex(ValueError, "HTTPS URL"):
            self.builder._get_copyright_notice()

    @patch.object(BUILD_PDF, "latex_citations", return_value="")
    def test_notice_variables_are_injected_only_when_configured(self, _citations):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "preview.pdf"
            success = subprocess.CompletedProcess(["pandoc"], 0, b"", b"")
            with patch.object(BUILD_PDF.subprocess, "run", return_value=success) as run:
                self.assertTrue(self.builder._call_pandoc("", output))
            args = run.call_args.args[0]
            self.assertIn("-V", args)
            self.assertIn("copyright_notice=true", args)
            self.assertIn("copyright_notice_year=2026", args)
            self.assertIn("copyright_notice_holder=Michael Basil", args)
            self.assertIn("copyright_notice_license_name=CC BY-SA 4.0", args)
            self.assertIn(
                "copyright_notice_license_url=https://creativecommons.org/licenses/by-sa/4.0/",
                args,
            )

            self.assertIn(
                "copyright_notice_additional_text=Third-party rights are not covered by this license.",
                args,
            )
            del self.builder.config["framing"]["copyright_notice"]["additional_text"]
            with patch.object(BUILD_PDF.subprocess, "run", return_value=success) as run:
                self.assertTrue(self.builder._call_pandoc("", output))
            self.assertFalse(
                any(
                    arg.startswith("copyright_notice_additional_text=")
                    for arg in run.call_args.args[0]
                )
            )

            del self.builder.config["framing"]["copyright_notice"]
            with patch.object(BUILD_PDF.subprocess, "run", return_value=success) as run:
                self.assertTrue(self.builder._call_pandoc("", output))
            self.assertFalse(
                any(arg.startswith("copyright_notice") for arg in run.call_args.args[0])
            )

    def test_failed_pdf_generation_is_not_reported_as_success(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary = Path(directory)
            fake_bin = temporary / "bin"
            fake_bin.mkdir()
            for command in ("pandoc", "lualatex", "latexmk", "bibtex"):
                executable = fake_bin / command
                output = (
                    'if [ "$2" = bibtex ]; then\n'
                    '  printf \'%s\\n\' \'[{"id":"manns-rising-2005"},'
                    '{"id":"snowden-boone-2007"},{"id":"whitelaw-2020"}]\'\n'
                    "  exit 0\n"
                    "fi\n"
                    "printf '%s\\n' 'deliberate generation failure' >&2\n"
                    if command == "pandoc"
                    else ""
                )
                executable.write_text(f"#!/bin/sh\n{output}exit 1\n", encoding="utf-8")
                executable.chmod(0o755)

            output = temporary / "output"
            for name, target in (
                ("content", ROOT / "scripts/content"),
                ("_moves", ROOT / "_moves"),
                ("_lenses", ROOT / "_lenses"),
                ("images", ROOT / "images"),
            ):
                (temporary / name).symlink_to(target, target_is_directory=True)
            config = temporary / "paper.yaml"
            config.write_bytes((ROOT / "scripts/plop.paper.config.yaml").read_bytes())
            (temporary / "template.tex").write_text(
                (ROOT / "scripts/template.tex").read_text(), encoding="utf-8"
            )
            environment = os.environ.copy()
            environment["PATH"] = f"{fake_bin}{os.pathsep}{environment['PATH']}"

            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/build-pdf.py"),
                    str(config),
                    "--output-directory",
                    str(output),
                ],
                cwd=ROOT,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("deliberate generation failure", result.stderr)
            self.assertTrue(output.is_dir())
            self.assertFalse((output / "circle3-paper.pdf").exists())

    def test_template_places_only_configured_notice_in_existing_slot(self):
        template = (ROOT / "scripts/template.tex").read_text()
        notice_block = template.split("$if(copyright_notice)$", 2)[2].split(r"\end{center}", 1)[0]
        self.assertIn(r"© $copyright_notice_year$ $copyright_notice_holder$\par", notice_block)
        self.assertIn(
            r"\href{$copyright_notice_license_url$}{$copyright_notice_license_name$}",
            notice_block,
        )
        self.assertIn("$if(copyright_notice_additional_text)$", notice_block)
        self.assertIn("$copyright_notice_additional_text$\\par\n$endif$", notice_block)
        self.assertIn(
            r"\href{$copyright_notice_license_url$}{$copyright_notice_license_name$}.\par",
            notice_block,
        )
        self.assertNotIn(r"\newline", notice_block)
        self.assertNotIn("Third-party rights are not covered by this license.", template)
        self.assertNotIn("2026 Michael Basil", template)
        self.assertNotIn("creativecommons.org/licenses/by-sa/4.0/", template)


class SimpleYamlLoadTests(unittest.TestCase):
    def test_nested_sections_lists_and_block_scalars_keep_the_supported_shape(self):
        parsed = BUILD_PDF.simple_yaml_load(
            """title: Circle3
sections:
  - title: Moves
    patterns:
      - file: moves/establish.md
        image: images/moves.png
description: |
  First line.

  Third line.
"""
        )

        self.assertEqual(parsed["title"], "Circle3")
        self.assertEqual(
            parsed["sections"],
            [
                {
                    "title": "Moves",
                    "patterns": [
                        {
                            "file": "moves/establish.md",
                            "image": "images/moves.png",
                        }
                    ],
                }
            ],
        )
        self.assertEqual(parsed["description"], "First line.\n\nThird line.")

    def test_invalid_list_and_mapping_contexts_keep_line_diagnostics(self):
        for content, diagnostic in (
            ("- item\n", "line 1"),
            ("items:\n  - item\n    invalid\n", "line 3"),
        ):
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, diagnostic):
                BUILD_PDF.simple_yaml_load(content)


class PatternConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.builder = BUILD_PDF.CirclePDFBuilder(
            str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT)
        )

    def test_retired_settings_fail_when_loading_config(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "paper.yaml"
            for heading in ("output:", "pdf_engine: xelatex", "root_url: https://example.test"):
                with self.subTest(heading=heading):
                    config.write_text(heading + "\n")
                    with self.assertLogs(BUILD_PDF.logger, level="ERROR") as messages:
                        with self.assertRaises(SystemExit):
                            BUILD_PDF.CirclePDFBuilder(str(config))
                    self.assertIn("Unsupported configuration keys", messages.output[0])

    def test_site_path_normalization_keeps_local_routes_and_ignores_assets(self):
        self.assertEqual(
            self.builder._normalize_site_path("/moves/establish/index.html"),
            "/moves/establish/",
        )
        self.assertEqual(
            self.builder._normalize_site_path("https://circle.basil.one/moves/establish/"),
            "/moves/establish/",
        )
        self.assertIsNone(self.builder._normalize_site_path("/images/example.png"))
        self.assertIsNone(self.builder._normalize_site_path("https://other.example/moves/"))

    def test_pattern_sections_keep_string_coercion_and_required_file_validation(self):
        self.builder.config["sections"] = [
            {
                "title": "Moves",
                "ignored": None,
                "patterns": [{"file": "moves/example.md", "count": 3, "ignored": None}],
            }
        ]
        self.assertEqual(
            self.builder._get_pattern_sections(),
            [
                {
                    "title": "Moves",
                    "patterns": [{"file": "moves/example.md", "count": "3"}],
                }
            ],
        )

        self.builder.config["sections"][0]["patterns"] = [{"title": "No file"}]
        with self.assertRaisesRegex(ValueError, "must include 'file'"):
            self.builder._get_pattern_sections()

    def test_missing_pattern_list_diagnostic_preserves_original_section(self):
        self.builder.config["sections"] = [{"title": "Moves", "ignored": None, "patterns": None}]
        with self.assertRaisesRegex(ValueError, r"Got: \{'title': 'Moves', 'ignored': None"):
            self.builder._get_pattern_sections()


class PaperMarkdownAssemblyTests(unittest.TestCase):
    def setUp(self):
        self.builder = BUILD_PDF.CirclePDFBuilder(
            str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT)
        )

    def test_author_transport_uses_canonical_title_and_lualatex(self):
        args = self.builder._build_pandoc_arguments(
            ROOT / "scripts/template.tex", Path("candidate.pdf"), ""
        )
        self.assertIn("--pdf-engine-opt=-lualatex", args)
        self.assertIn("title=Circle3 - Three Guiding Moves for Leading Difficult Change", args)
        self.assertIn("framing_title=Circle3", args)
        self.assertIn("framing_subtitle=Three Guiding Moves for Leading Difficult Change", args)

    def test_author_requires_the_conclusion_illustration(self):
        del self.builder.config["conclusion"]["image"]
        with (
            patch.object(self.builder, "_check_dependencies", return_value=True),
            self.assertLogs(BUILD_PDF.logger, level="ERROR") as log,
        ):
            self.assertFalse(self.builder.build())
        self.assertIn("conclusion.image", log.output[0])

    def test_markdown_and_toc_keep_anchor_collisions_and_section_order(self):
        markdown, toc = self.builder._build_markdown_for_pandoc(
            [],
            abstract_label="Abstract",
            abstract_anchor="shared",
            include_abstract_in_toc=True,
            intro_markdown="Introduction text",
            intro_label="Introduction",
            intro_anchor="shared",
            include_intro_in_toc=True,
            back_matter_markdown="# Acknowledgements\n\nThanks.\n\n# References",
            include_back_matter_in_toc=True,
            discussion_title="Discussion",
            discussion_anchor="discussion",
            discussion_image=self.builder.config["discussion"]["image"],
            discussion_main_markdown="Discussion text",
            conclusion_title="Conclusion",
            conclusion_anchor="conclusion",
            conclusion_image=self.builder.config["conclusion"]["image"],
            conclusion_main_markdown="Conclusion text",
        )

        anchors = [item["anchor"] for item in toc]
        self.assertEqual(
            anchors,
            ["shared", "shared-2", "discussion", "conclusion", "acknowledgements", "references"],
        )
        self.assertLess(markdown.index("Introduction text"), markdown.index("Discussion text"))
        self.assertLess(markdown.index("Discussion text"), markdown.index("Conclusion text"))
        self.assertLess(markdown.index("Conclusion text"), markdown.index("Thanks."))
        self.assertLess(
            markdown.index("Thanks."), markdown.index(r"\bibliography{circle3-references}")
        )

    def test_academic_builder_calls_the_proceedings_renderer(self):
        metadata = self.builder.config["metadata"]
        output = Path("candidate.pdf")
        with patch("scripts.paper.academic.build") as render:
            self.builder._build_academic("# Introduction", output)
        markdown, variables, target = render.call_args.args
        self.assertEqual((markdown, target), ("# Introduction", output))
        self.assertEqual(variables["email"], metadata["email"])
        self.assertEqual(variables["orcid"], self.builder.config["proceedings"]["orcid"])
        self.assertEqual(variables["orcid"], "0009-0002-3118-2145")
        self.assertEqual(
            variables["title"], "Circle3 - Three Guiding Moves for Leading Difficult Change"
        )
        self.assertEqual(variables["short_title"], "Circle3")


if __name__ == "__main__":
    unittest.main()
