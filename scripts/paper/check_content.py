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

from scripts.paper.scholarly import CITATION, bibliography_records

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
    markdown = CITATION.sub("", markdown)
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


def reference_numbering(text, records):
    """Recover the printed numbers by bibliographic identity, independent of sorting."""
    entries = re.split(r"(?m)^[ \t]*\[(\d+)\][ \t]+", text)[1:]
    numbering = {}
    for number, entry in zip(entries[::2], entries[1::2], strict=True):
        normalized = compact(entry)
        identities = [record["id"] for record in records if reference_matches(record, normalized)]
        if len(identities) != 1 or identities[0] in numbering:
            raise ValueError(f"reference {number} is missing, duplicated, or does not match BibTeX")
        numbering[identities[0]] = number
    if list(numbering.values()) != [str(i) for i in range(1, len(records) + 1)]:
        raise ValueError("References must contain all BibTeX records with consecutive numbers")
    return numbering


def reference_matches(record, normalized):
    year = record["issued"]["date-parts"][0][0]
    authors = [author["family"] for author in record["author"]]
    return all(compact(value) in normalized for value in [record["title"], str(year), *authors])


def citation_context_errors(label, markdown, pdf_text, numbering):
    if not CITATION.search(markdown):
        return []
    rendered = plain_text(markdown)
    if CITATION.findall(rendered) != CITATION.findall(markdown):
        raise ValueError(f"{label}: citation keys were lost during text conversion")
    marked_pdf = compact(re.sub(r"\[(\d+)\]", r" marker \1 ", pdf_text))
    errors = []
    for match in CITATION.finditer(rendered):
        key = match[1]
        number = numbering.get(key)
        before = re.findall(r"\w+", rendered[max(0, match.start() - 150) : match.start()])
        context = compact(" ".join(before[-6:]))
        if not number or f"{context}marker{number}" not in marked_pdf:
            errors.append(f"{label}: citation {key} is missing or points to the wrong reference")
    return errors


def scholarly_errors(blocks, scopes, incomplete):
    references_anchor = next((anchor for label, anchor, _ in blocks if label == "References"), None)
    if references_anchor is None:
        return ["References heading is missing"]
    try:
        records = bibliography_records()
        numbering = reference_numbering(scopes[references_anchor][2], records)
        return [
            error
            for label, anchor, markdown in blocks
            for error in citation_context_errors(label, markdown, scopes[anchor][2], numbering)
        ]
    except ValueError as error:
        return [str(error)]
    except (OSError, subprocess.SubprocessError) as error:
        incomplete.append(f"Bibliography or citation evidence unavailable: {error}")
        return []


def academic_body(page, index, proceedings):
    if index > 1:
        short_name = re.escape(proceedings["conference_short"])
        venue = re.escape(proceedings["venue"])
        page = re.sub(rf"^.*{short_name},.*{venue}.*\n", "", page, count=1)
    return without_folio(page, index)


def without_folio(page, index):
    # Poppler's layout extraction puts the right-margin folio on its own final line.
    return re.sub(rf"(?m)^ {{30,}}{index}[ \t]*(?:\n[ \t]*)*\Z", "", page)


def check_content(builder, pdf_text, destinations, incomplete=None, *, shared_pages=False):
    if incomplete is None:
        incomplete = []
    blocks, _, _ = plan(builder)
    pages = pdf_text.split("\f")
    if pages[-1] == "":
        pages.pop()
    if shared_pages:
        pages = [
            academic_body(page, index, builder.config["proceedings"])
            for index, page in enumerate(pages, 1)
        ]
    else:
        pages = [without_folio(page, index) for index, page in enumerate(pages, 1)]
    scopes = block_text(blocks, pages, destinations, shared_pages=shared_pages)
    errors = source_errors(blocks, scopes)
    errors.extend(scholarly_errors(blocks, scopes, incomplete))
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
        print("Printed reference numbers match the BibTeX identities and keyed citation contexts.")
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
