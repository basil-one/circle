"""Run one paper integrity capability on both editions and preserve its evidence."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from scripts.common.paper_editions import EDITIONS, filename

STATUS = {0: "passed", 1: "failed", 2: "incomplete", 3: "advisory"}
OUTPUTS = {
    "passed": "success",
    "failed": "failure",
    "incomplete": "incomplete",
    "advisory": "advisory",
}


def check_edition(capability, edition, directory):
    pdf = f"assets/pdfs/{filename(edition)}"
    report = directory / f"paper-{capability}-{edition}.json"
    args = [sys.executable, "-m", f"scripts.paper.check_{capability}"]
    if capability == "content":
        args.append("scripts/plop.paper.config.yaml")
    args.append(pdf)
    if capability == "links":
        args.extend(("--json-report", str(report), "--report", str(report.with_suffix(".md"))))
    else:
        args.extend(("--report", str(report)))
    if capability != "rendering":
        args.extend(("--edition", edition))
    print(f"Checking {edition} edition ({capability}).", flush=True)
    code = subprocess.run(args, check=False).returncode
    return read_report(report, STATUS.get(code, "incomplete"))


def read_report(path, expected):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if report["status"] != expected or not isinstance(report["findings"], list):
            raise ValueError("report disagrees with exit code")
        return report
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {
            "status": "failed" if expected == "failed" else "incomplete",
            "findings": [f"Evidence unavailable ({error}). See the edition logs."],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capability", choices=("content", "links", "rendering"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    kind = "link" if args.capability == "links" else args.capability
    directory = args.directory
    results = {edition: check_edition(args.capability, edition, directory) for edition in EDITIONS}
    outcome = next(
        status
        for status in ("failed", "incomplete", "advisory", "passed")
        if status == "passed" or any(report["status"] == status for report in results.values())
    )
    findings = [
        f"{edition}: {finding}"[:2000]
        for edition, report in results.items()
        for finding in report["findings"][:49]
    ]
    editions = {edition: report["status"] for edition, report in results.items()}
    evidence = {"status": outcome, "findings": findings, "editions": editions}
    (directory / f"paper-{kind}-report.json").write_text(json.dumps(evidence), encoding="utf-8")
    for edition, status in editions.items():
        print(f"{edition} edition: {status}", flush=True)
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            print(f"status={OUTPUTS[outcome]}", file=stream)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as stream:
            for edition, status in editions.items():
                print(f"- {edition.capitalize()} edition: **{status}**.", file=stream)
    return int(outcome in {"failed", "incomplete"})


if __name__ == "__main__":
    sys.exit(main())
