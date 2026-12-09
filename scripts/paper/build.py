"""Build, validate and record exact PDF bytes for the selected purpose."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.common.paper_editions import EDITIONS, filename
from scripts.paper.accessibility import check_verapdf, inspect_pdf
from scripts.paper.check_content import BUILD_PDF

CONFIG = "scripts/plop.paper.config.yaml"
OUTPUT = Path("assets/pdfs")
TOOLS = {
    "pandoc": ["pandoc", "--version"],
    "author": ["lualatex", "--version"],
    "academic": ["pdflatex", "--version"],
    "validator": ["verapdf", "--version"],
}


def first_line(command):
    return subprocess.check_output(command, text=True, timeout=30).splitlines()[0]


def build_edition(edition, evidence, provenance, config):
    name = filename(edition)
    with TemporaryDirectory(prefix="circle-paper-", dir=OUTPUT) as directory:
        pdf = Path(directory) / name
        subprocess.run(
            [
                sys.executable,
                "scripts/build-pdf.py",
                CONFIG,
                "--edition",
                edition,
                "--output-directory",
                directory,
            ],
            check=True,
            timeout=240,
        )
        check_verapdf(pdf, evidence / f"{edition}-verapdf.json")
        inspection = inspect_pdf(pdf, config, edition)
        data = {
            **provenance,
            "edition": edition,
            "engine": first_line(TOOLS[edition]),
            "filename": name,
            "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
            "inspection": inspection,
        }
        (evidence / f"{edition}-provenance.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        pdf.replace(OUTPUT / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=(*EDITIONS, "both"), default="author")
    args = parser.parse_args()
    editions = EDITIONS if args.edition == "both" else (args.edition,)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for edition in editions:
        (OUTPUT / filename(edition)).unlink(missing_ok=True)
    evidence = OUTPUT / "evidence"
    evidence.mkdir(exist_ok=True)
    config = BUILD_PDF.CirclePDFBuilder(CONFIG).config
    provenance = {
        "source_commit": first_line(["git", "rev-parse", "HEAD"]),
        "dirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], text=True)
        ),
        "tex_live_snapshot": "2026-12-08",
        "pandoc": first_line(TOOLS["pandoc"]),
        "validator": first_line(TOOLS["validator"]),
    }
    results = {}
    for edition in editions:
        for suffix in ("provenance", "verapdf"):
            (evidence / f"{edition}-{suffix}.json").unlink(missing_ok=True)
        try:
            build_edition(edition, evidence, provenance, config)
            results[edition] = "passed"
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            subprocess.SubprocessError,
        ) as error:
            print(
                f"{edition.capitalize()} PDF verification failed: {error}",
                file=sys.stderr,
            )
            results[edition] = "failed"
    (OUTPUT / "paper-build-report.json").write_text(
        json.dumps({**provenance, "editions": results}) + "\n", encoding="utf-8"
    )
    return int("failed" in results.values())


if __name__ == "__main__":
    raise SystemExit(main())
