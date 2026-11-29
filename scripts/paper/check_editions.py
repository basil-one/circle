"""Run one Paper validator across both editions and emit complete cycle evidence."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from scripts.paper.release import AUTHOR_PDF, PLOP_PDF

EDITIONS = {"author": AUTHOR_PDF, "plop": PLOP_PDF}
CONFIG = "scripts/plop.paper.config.yaml"
OUTCOMES = {0: "passed", 1: "failed", 2: "incomplete", 3: "advisory"}


def validator_arguments(check, edition, directory):
    path = str(Path("assets/pdfs") / EDITIONS[edition])
    stem = directory / f"paper-{check}-{edition}"
    report = stem.with_suffix(".json")
    arguments = [sys.executable, "-m", f"scripts.paper.check_{check}"]
    if check == "content":
        arguments.append(CONFIG)
    arguments.append(path)
    arguments.extend(["--edition", edition])
    if check == "links":
        arguments.extend(["--json-report", str(report), "--report", str(stem.with_suffix(".md"))])
    else:
        arguments.extend(["--report", str(report)])
    return arguments, report


def inspect_edition(check, edition, directory):
    command, report = validator_arguments(check, edition, directory)
    report.unlink(missing_ok=True)
    print(f"Checking {edition} edition", flush=True)
    try:
        result = subprocess.run(command, check=False, timeout=300)
        expected = OUTCOMES.get(result.returncode, "incomplete")
        evidence = json.loads(report.read_text(encoding="utf-8"))
        if (
            evidence["status"] != expected
            or not isinstance(evidence["findings"], list)
            or not all(isinstance(item, str) and item.strip() for item in evidence["findings"])
            or (expected == "passed") != (not evidence["findings"])
        ):
            raise ValueError("report and validator exit status disagree")
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        evidence = {"status": "incomplete", "findings": [f"Evidence unavailable: {error}"]}
        report.write_text(json.dumps(evidence), encoding="utf-8")
    return evidence


def summarize(editions):
    statuses = {edition: report["status"] for edition, report in editions.items()}
    overall = next(
        state
        for state in ("failed", "incomplete", "advisory", "passed")
        if state in statuses.values()
    )
    findings = [
        f"{edition}: {finding}"[:2000]
        for edition, report in editions.items()
        for finding in report["findings"]
    ]
    if len(findings) > 100:
        findings = findings[:99] + ["Additional findings are in the edition reports."]
    return {"status": overall, "findings": findings, "editions": statuses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=["content", "links", "rendering"])
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    editions = {
        edition: inspect_edition(args.check, edition, args.report.parent) for edition in EDITIONS
    }
    evidence = summarize(editions)
    args.report.write_text(json.dumps(evidence, ensure_ascii=False), encoding="utf-8")
    print(" | ".join(f"{edition}: {state}" for edition, state in evidence["editions"].items()))
    return next(code for code, state in OUTCOMES.items() if state == evidence["status"])


if __name__ == "__main__":
    sys.exit(main())
