#!/usr/bin/env python3
"""Check bounded source-derived evidence in the generated paper PDF."""

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("build_pdf", ROOT / "scripts/build-pdf.py")
BUILD_PDF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILD_PDF)
TIMEOUT = 60


def compact(text):
    text = unicodedata.normalize("NFKD", text).casefold()
    return "".join(char for char in text if char.isalnum())


def run_tool(args, *, input_text=None):
    return subprocess.run(
        args, input=input_text, text=True, capture_output=True, check=True, timeout=TIMEOUT
    ).stdout


def plain_text(markdown):
    return run_tool(["pandoc", "-f", "markdown", "-t", "plain", "--wrap=none"], input_text=markdown)


def evidence(markdown):
    markdown = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", markdown)
    paragraphs = []
    for paragraph in re.split(r"\n\s*\n", plain_text(markdown)):
        words = re.findall(r"\w+", unicodedata.normalize("NFKD", paragraph))
        if words:
            paragraphs.append(words)
    if not paragraphs:
        return []
    substantive = [words for words in paragraphs if len(words) >= 12] or paragraphs
    indexes = sorted({0, len(substantive) // 2, len(substantive) - 1})
    return [compact(" ".join(substantive[index][:12])) for index in indexes]


def plan(builder):
    config = builder.config
    _, abstract_anchor, _ = builder._get_framing_abstract_toc_settings()
    intro, _, intro_anchor, _ = builder._get_body_intro()
    back, _ = builder._get_body_back_matter()
    _, discussion_anchor = builder._get_discussion_meta()
    _, conclusion_anchor = builder._get_conclusion_meta()
    sections, intro_anchor, discussion_anchor, conclusion_anchor, back_sections, *_ = (
        builder._plan_paper_content(
            builder._get_pattern_sections(),
            abstract_anchor,
            intro,
            intro_anchor,
            discussion_anchor,
            conclusion_anchor,
            back,
        )
    )
    abstract = builder._get_markdown_content(
        config["framing"], inline_key="abstract", file_key="abstract_file"
    )
    blocks = [("abstract", abstract_anchor, abstract)]
    if intro.strip():
        blocks.append(("introduction", intro_anchor, intro))
    for section in sections:
        if not section["is_appendix"]:
            blocks.extend((p["file"], p["anchor"], p["body"]) for p in section["patterns"])
    for key, anchor in (("discussion", discussion_anchor), ("conclusion", conclusion_anchor)):
        markdown = builder._get_markdown_content(
            config[key], inline_key="main_text", file_key="main_text_file"
        )
        blocks.append((key, anchor, markdown))
    blocks.extend(
        (section["label"], section["anchor"], section["body"]) for section in back_sections
    )
    for section in sections:
        if section["is_appendix"]:
            blocks.extend((p["file"], p["anchor"], p["body"]) for p in section["patterns"])
    return blocks, sections, back


def block_text(blocks, pages, destinations, *, shared_pages=False):
    result = {}
    for index, (label, anchor, _) in enumerate(blocks):
        start = destinations.get(anchor)
        if not start or start > len(pages):
            raise ValueError(
                f"{label}: destination {anchor!r} missing or invalid; cannot scope content"
            )
        end = len(pages)
        for _, next_anchor, _ in blocks[index + 1 :]:
            next_page = destinations.get(next_anchor)
            if next_page:
                if next_page < start:
                    raise ValueError(f"{label}: destination {anchor!r} is out of document order")
                end = max(start, next_page if shared_pages else next_page - 1)
                break
        result[anchor] = (start, end, "\n".join(pages[start - 1 : end]))
    return result


def source_errors(blocks, scopes):
    errors = []
    for label, anchor, markdown in blocks:
        start, end, text = scopes[anchor]
        for index, fragment in enumerate(evidence(markdown), 1):
            if fragment not in compact(text):
                errors.append(
                    f"{label} (destination {anchor}, pages {start}-{end}): "
                    f"source fragment {index} missing; inspect this section and regenerate"
                )
    return errors


def reference_entries(back):
    section = re.search(r"(?ms)^#{1,6}\s+References\s*$\n(.*?)(?=^#{1,6}\s|\Z)", back)
    if not section:
        raise ValueError("Numeric citations require a References heading and numbered list")
    entries = re.findall(r"(?m)^\s*(\d+)\.\s+(.+)$", section.group(1))
    if not entries or len(entries) != len(dict(entries)):
        raise ValueError("Unsupported References format: expected unique '1. entry' lines")
    return dict(entries)


def citation_errors(builder, sections, scopes, back, incomplete):
    errors = []
    original = builder.config.get("citations")
    rules = builder._get_citation_annotations()
    references = {}
    if any(re.fullmatch(r"\[\d+\]", rule["annotation"]) for rule in rules):
        try:
            references = reference_entries(back)
        except ValueError as error:
            incomplete.append(str(error))
    try:
        builder.config["citations"] = []
        patterns = [
            (
                pattern["file"],
                pattern["anchor"],
                builder._read_and_clean_pattern(pattern["file"])[1],
            )
            for section in sections
            for pattern in section["patterns"]
        ]
        for index, rule in enumerate(rules):
            builder.config["citations"] = [original[index]]
            try:
                errors.extend(
                    check_citation(builder, index, rule, patterns, scopes, references, incomplete)
                )
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                incomplete.append(f"citations[{index}]: verification unavailable: {error}")
    finally:
        if original is None:
            builder.config.pop("citations", None)
        else:
            builder.config["citations"] = original
    return errors


def check_citation(builder, index, rule, patterns, scopes, references, incomplete=None):
    if incomplete is None:
        incomplete = []
    errors = []
    matched = False
    annotation = rule["annotation"]
    number = re.fullmatch(r"\[(\d+)\]", annotation)
    if number and references and number.group(1) not in references:
        errors.append(f"citations[{index}]: {annotation} has no numbered References entry")
    for label, anchor, body in patterns:
        annotated = builder._apply_citation_annotations(body)
        if annotated == body:
            continue
        matched = True
        try:
            rendered = plain_text(annotated)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            incomplete.append(f"citations[{index}] in {label}: conversion unavailable: {error}")
            continue
        matches = list(re.finditer(re.escape(annotation), rendered))
        if not matches:
            incomplete.append(
                f"citations[{index}] in {label}: marker {annotation} was lost during text "
                "conversion; inspect citation syntax"
            )
            continue
        for match in matches:
            before = re.findall(r"\w+", rendered[max(0, match.start() - 150) : match.start()])
            context = " ".join(before[-6:])
            start, end, pdf_text = scopes[anchor]
            needle = compact(context) + "marker" + compact(annotation)
            pdf_marked = re.sub(re.escape(annotation), " marker " + compact(annotation), pdf_text)
            if needle not in compact(pdf_marked):
                errors.append(
                    f"citations[{index}] in {label} (pages {start}-{end}): "
                    f"marker {annotation} missing after matched text; regenerate PDF"
                )
    if not matched:
        errors.append(f"citations[{index}]: configured target does not match any pattern body")
    return errors


def academic_body(page, index):
    if index > 1:
        page = re.sub(r"^.*PLoP 2026, October 19.*Ottawa, Ontario, Canada.*\n", "", page, count=1)
    return re.sub(rf"(?m)^\s*{index}\s*\Z", "", page)


def check_content(builder, pdf_text, destinations, incomplete=None, *, shared_pages=False):
    if incomplete is None:
        incomplete = []
    blocks, sections, back = plan(builder)
    pages = pdf_text.split("\f")
    if pages[-1] == "":
        pages.pop()
    if shared_pages:
        pages = [academic_body(page, index) for index, page in enumerate(pages, 1)]
    scopes = block_text(blocks, pages, destinations, shared_pages=shared_pages)
    errors = source_errors(blocks, scopes)
    errors.extend(citation_errors(builder, sections, scopes, back, incomplete))
    references_anchor = next((anchor for label, anchor, _ in blocks if label == "References"), None)
    if (
        references_anchor
        and not incomplete
        and any(
            re.fullmatch(r"\[\d+\]", rule["annotation"])
            for rule in builder._get_citation_annotations()
        )
    ):
        for number, entry in reference_entries(back).items():
            reference_text = scopes[references_anchor][2]
            pdf_reference = re.search(rf"(?m)^\s*{re.escape(number)}\.\s+", reference_text)
            following = reference_text[pdf_reference.end() :] if pdf_reference else ""
            if not compact(following).startswith(compact(entry)[:50]):
                errors.append(
                    f"back matter: reference {number} number or source evidence missing; regenerate PDF"
                )
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config")
    parser.add_argument("pdf")
    parser.add_argument("--report")
    parser.add_argument("--edition", choices=("author", "academic"), default="author")
    args = parser.parse_args()
    status = "passed"
    incomplete = []
    try:
        builder = BUILD_PDF.CirclePDFBuilder(args.config)
        text = run_tool(["pdftotext", "-layout", args.pdf, "-"])
        dests = run_tool(["pdfinfo", "-dests", args.pdf])
        destinations = {
            name: int(page)
            for page, name in re.findall(r'(?m)^\s*(\d+)\s+\[.*?\]\s+"([^"]+)"\s*$', dests)
        }
        errors = check_content(
            builder, text, destinations, incomplete, shared_pages=args.edition == "academic"
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.SubprocessError,
        SystemExit,
    ) as error:
        status = "incomplete"
        errors = [f"Extraction or configuration unavailable: {error}; inspect logs and rerun"]
    if incomplete:
        if not errors:
            status = "incomplete"
        errors.extend(incomplete)
    if errors:
        if status != "incomplete":
            status = "failed"
        for error in errors:
            print(f"Paper content integrity: {error}", file=sys.stderr)
    else:
        print("Paper content integrity: sampled source and citation evidence found.")
        print(
            "Samples do not prove completeness or semantic/visual fidelity; author review is necessary."
        )
        print(
            "Reference numbering is checked only for numeric markers and a numbered References list."
        )
    if args.report:
        findings = [error[:2000] for error in errors[:99]]
        if len(errors) > 99:
            findings.append(f"{len(errors) - 99} additional findings; inspect the job log")
        Path(args.report).write_text(
            json.dumps({"status": status, "findings": findings}, ensure_ascii=False),
            encoding="utf-8",
        )
    return {"passed": 0, "failed": 1, "incomplete": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
