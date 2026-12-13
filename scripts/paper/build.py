"""Build, validate and record exact PDF bytes for the selected purpose."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.common.paper_editions import EDITIONS, ENGINES, filename
from scripts.common.paper_editions import OUTPUT_DIRECTORY as OUTPUT
from scripts.paper.accessibility import check_verapdf, inspect_pdf
from scripts.paper.builder import CirclePDFBuilder
from scripts.paper.check_editions import CAPABILITIES, report_paths, run_capability

CONFIG = "scripts/plop.paper.config.yaml"
TOOLS = {
    "pandoc": ["pandoc", "--version"],
    "validator": ["verapdf", "--version"],
}


def first_line(command):
    return subprocess.check_output(command, text=True, timeout=30).splitlines()[0]


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def build_edition(edition, evidence, provenance, config):
    name = filename(edition)
    with TemporaryDirectory(prefix="circle-paper-", dir=OUTPUT) as directory:
        pdf = Path(directory) / name
        subprocess.run(
            [
                sys.executable,
                "-m",
                "scripts.paper.builder",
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
            "engine": first_line([ENGINES[edition], "--version"]),
            "filename": name,
            "sha256": sha256(pdf),
            "inspection": inspection,
        }
        (evidence / f"{edition}-provenance.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        pdf.replace(OUTPUT / name)
        return data["sha256"]


def verify_preview(evidence, provenance, verified):
    outcomes = {
        capability: run_capability(capability, evidence)["editions"] for capability in CAPABILITIES
    }
    artifacts = {}
    for edition, digest in verified.items():
        name = filename(edition)
        if sha256(OUTPUT / name) != digest:
            raise ValueError(f"{name} changed during preview verification")
        artifacts[edition] = {
            "filename": name,
            "sha256": digest,
            "accessibility": "passed",
            **{capability: results[edition] for capability, results in outcomes.items()},
        }
    report = {
        "source_commit": provenance["source_commit"],
        "dirty": provenance["dirty"],
        "artifacts": artifacts,
    }
    (evidence / "paper-review-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return all(
        status in {"passed", "advisory"}
        for results in outcomes.values()
        for status in results.values()
    )


def invalidate_outputs(editions, evidence):
    (evidence / "paper-review-report.json").unlink(missing_ok=True)
    (OUTPUT / "paper-build-report.json").unlink(missing_ok=True)
    for capability in CAPABILITIES:
        (report,) = report_paths(capability, evidence)
        report.unlink(missing_ok=True)
    for edition in editions:
        (OUTPUT / filename(edition)).unlink(missing_ok=True)
        for suffix in ("provenance", "verapdf"):
            (evidence / f"{edition}-{suffix}.json").unlink(missing_ok=True)
        for capability in CAPABILITIES:
            for report in report_paths(capability, evidence, edition):
                report.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=(*EDITIONS, "both"), default="author")
    parser.add_argument(
        "--verify-preview",
        action="store_true",
        help="also run content, link and rendering checks on the preview bytes",
    )
    args = parser.parse_args()
    if args.verify_preview and args.edition != "both":
        parser.error("--verify-preview requires --edition both")
    editions = EDITIONS if args.edition == "both" else (args.edition,)
    evidence = OUTPUT / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    invalidate_outputs(editions, evidence)
    config = CirclePDFBuilder(CONFIG).config
    provenance = {
        "source_commit": first_line(["git", "rev-parse", "HEAD"]),
        "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], text=True)),
        "tex_live_snapshot": os.environ["CIRCLE_PAPER_TEXLIVE_SNAPSHOT"],
        "toolchain_fingerprint": os.environ["CIRCLE_PAPER_TOOLCHAIN_FINGERPRINT"],
        "pandoc": first_line(TOOLS["pandoc"]),
        "validator": first_line(TOOLS["validator"]),
    }
    results, verified = {}, {}
    for edition in editions:
        try:
            verified[edition] = build_edition(edition, evidence, provenance, config)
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
    if "failed" in results.values():
        return 1
    if args.verify_preview:
        return int(not verify_preview(evidence, provenance, verified))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
