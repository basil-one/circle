#!/usr/bin/env python3
"""Check that each page of an existing paper PDF renders and is not wholly blank."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


class IncompleteCheck(Exception):
    def __init__(self, message, findings=()):
        super().__init__(message)
        self.findings = list(findings)


def run_poppler(arguments, timeout=60):
    try:
        return subprocess.run(
            arguments,
            capture_output=True,
            timeout=timeout,
            env={**os.environ, "LC_ALL": "C"},
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise IncompleteCheck(f"could not run {arguments[0]}: {error}") from error


def page_count(pdf, timeout=60):
    result = run_poppler(["pdfinfo", str(pdf)], timeout=timeout)
    match = re.search(rb"^Pages:\s*(\d+)\s*$", result.stdout, re.MULTILINE)
    if result.returncode or not match or int(match.group(1)) < 1:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise IncompleteCheck(
            f"could not determine PDF pages: {detail or 'invalid pdfinfo output'}"
        )
    return int(match.group(1))


def raster_pixels(data):
    # Poppler emits binary PPM (P6); retain the binary data after the header.
    header = re.match(rb"\AP6\s+(\d+)\s+(\d+)\s+255[\r\n]", data)
    if not header:
        raise ValueError("invalid PPM header")
    width, height = (int(value) for value in header.groups())
    pixels = data[header.end() :]
    if width < 1 or height < 1 or len(pixels) != width * height * 3:
        raise ValueError("incomplete PPM raster")
    return pixels


def check_rendering(pdf, time_limit=300):
    deadline = time.monotonic() + time_limit

    def remaining():
        seconds = deadline - time.monotonic()
        if seconds <= 0:
            raise IncompleteCheck("rendering time limit exceeded")
        return min(60, seconds)

    try:
        pdf = pdf.resolve()
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise IncompleteCheck(f"PDF is missing or empty: {pdf}")
    except OSError as error:
        raise IncompleteCheck(f"cannot access PDF {pdf}: {error}") from error
    pages = page_count(pdf, timeout=remaining())
    findings = []
    for page in range(1, pages + 1):
        try:
            result = run_poppler(
                [
                    "pdftoppm",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    "-singlefile",
                    "-scale-to",
                    "1000",
                    str(pdf),
                ],
                timeout=remaining(),
            )
        except IncompleteCheck as error:
            raise IncompleteCheck(f"page {page}: {error}", findings) from error
        diagnostic = result.stderr.decode("utf-8", "replace").strip()
        if result.returncode or re.search(r"\b(?:error|fatal)\b", diagnostic, re.IGNORECASE):
            detail = " ".join(diagnostic.split())[:500] or "pdftoppm failed"
            findings.append(f"page {page}: rendering error: {detail}")
            continue
        try:
            pixels = raster_pixels(result.stdout)
        except ValueError as error:
            findings.append(f"page {page}: rendering error: {error}")
            continue
        if pixels.count(b"\xff") == len(pixels):
            findings.append(
                f"page {page}: rendered completely blank; review for an unintended page"
            )
    return pages, findings


def check_edition_layout(pdf, edition):
    fonts = run_poppler(["pdffonts", str(pdf)])
    entries = fonts.stdout.decode("utf-8", "replace").splitlines()[2:]
    if fonts.returncode or not entries or any(len(row.split()) < 7 for row in entries):
        raise IncompleteCheck("could not inspect embedded fonts")
    findings = [
        f"Font {row.split()[0]} is not embedded or lacks a Unicode map"
        for row in entries
        if row.split()[-5] != "yes" or row.split()[-3] != "yes"
    ]
    if edition == "plop":
        result = run_poppler(["pdfinfo", "-box", str(pdf)])
        if result.returncode or b"Page size:" not in result.stdout:
            raise IncompleteCheck("could not determine the PLoP page size", findings)
        if not re.search(rb"^Page size:\s+630 x 810 pts\s*$", result.stdout, re.MULTILINE):
            findings.append("PLoP page size differs from the Hillside sample (630 × 810 pt)")
    return findings


def inspect(pdf, edition):
    pages, findings = check_rendering(pdf)
    if edition:
        try:
            findings.extend(check_edition_layout(pdf, edition))
        except IncompleteCheck as error:
            raise IncompleteCheck(str(error), findings + error.findings) from error
    return pages, findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="existing paper PDF to inspect")
    parser.add_argument("--report", type=Path, help="write a JSON outcome for orchestration")
    parser.add_argument("--edition", choices=("author", "plop"))
    args = parser.parse_args()
    try:
        pages, findings = inspect(args.pdf, args.edition)
    except IncompleteCheck as error:
        pages, findings = None, error.findings
        outcome = "failed" if findings else "incomplete"
        findings.append(
            f"Rendering inspection incomplete: {str(error)[:500]}; inspect logs and rerun"
        )
    else:
        outcome = "failed" if findings else "passed"

    code = {"passed": 0, "failed": 1, "incomplete": 2}[outcome]
    if args.report:
        report_findings = findings
        if len(findings) > 100:
            report_findings = findings[:98] + [
                f"{len(findings) - 99} further findings omitted; see job logs",
                findings[-1],
            ]
        report = {"status": outcome, "findings": report_findings}
        try:
            args.report.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
        except OSError as error:
            print(
                f"Paper: Rendering Integrity — incomplete: cannot write report: {error}",
                file=sys.stderr,
            )
            if outcome != "failed":
                outcome, code = "incomplete", 2
    if outcome == "incomplete":
        print("Paper: Rendering Integrity — incomplete:", file=sys.stderr)
    elif outcome == "failed":
        print("Paper: Rendering Integrity — failed:", file=sys.stderr)
    else:
        print(f"Paper: Rendering Integrity — passed: rendered {pages} nonblank pages.")
        print("Rendering checks do not replace human review of images, clipping, or layout.")
    for finding in findings:
        print(f"- {finding}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
