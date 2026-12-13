"""Run one paper integrity capability on both editions and preserve its evidence."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from scripts.common.paper_editions import EDITIONS, OUTPUT_DIRECTORY, filename

CAPABILITIES = ("content", "links", "rendering")
STATUS = {0: "passed", 1: "failed", 2: "incomplete", 3: "advisory"}
PRIORITY = ("failed", "incomplete", "advisory", "passed")
OUTPUTS = {
    "passed": "success",
    "failed": "failure",
    "incomplete": "incomplete",
    "advisory": "advisory",
}


def unavailable(expected, error):
    return {
        "status": "failed" if expected == "failed" else "incomplete",
        "findings": [f"Evidence unavailable ({error}). See the edition logs."],
    }


def read_report(path, expected):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if report["status"] != expected:
            raise ValueError("report disagrees with exit code")
        findings = report["findings"]
        if (
            not isinstance(findings, list)
            or any(not isinstance(item, str) or not item.strip() for item in findings)
            or bool(findings) == (expected == "passed")
        ):
            raise ValueError("report findings are invalid for its status")
        return report
    except (OSError, ValueError, KeyError, TypeError) as error:
        return unavailable(expected, error)


def report_paths(capability, directory, edition=None):
    if edition is None:
        kind = "link" if capability == "links" else capability
        return (directory / f"paper-{kind}-report.json",)
    report = directory / f"paper-{capability}-{edition}.json"
    return (report, report.with_suffix(".md")) if capability == "links" else (report,)


def check_edition(capability, edition, directory):
    pdf = str(OUTPUT_DIRECTORY / filename(edition))
    report, *summaries = report_paths(capability, directory, edition)
    args = [sys.executable, "-m", f"scripts.paper.check_{capability}"]
    if capability == "content":
        args.append("scripts/plop.paper.config.yaml")
    args.append(pdf)
    if capability == "links":
        args.extend(("--json-report", str(report), "--report", str(summaries[0])))
    else:
        args.extend(("--report", str(report)))
    if capability != "rendering":
        args.extend(("--edition", edition))
    print(f"Checking {edition} edition ({capability}).", flush=True)
    try:
        report.unlink(missing_ok=True)
        for summary in summaries:
            summary.unlink(missing_ok=True)
        code = subprocess.run(args, check=False).returncode
    except OSError as error:
        return unavailable("incomplete", error)
    if code not in STATUS:
        return unavailable("incomplete", f"unexpected validator exit code {code}")
    return read_report(report, STATUS[code])


def summarize(results):
    editions = {edition: report["status"] for edition, report in results.items()}
    outcome = min(editions.values(), key=PRIORITY.index)
    findings = []
    omitted = 0
    for edition, report in results.items():
        items = report["findings"]
        for item in items[:49]:
            detail = f"{edition}: {item}"
            findings.append(detail if len(detail) <= 2000 else detail[:1999] + "…")
        omitted += max(0, len(items) - 49)
    if omitted:
        findings.append(f"{omitted} further findings omitted; see the per-edition reports.")
    return {"status": outcome, "findings": findings, "editions": editions}


def run_capability(capability, directory):
    (report_path,) = report_paths(capability, directory)
    report_path.unlink(missing_ok=True)
    evidence = summarize(
        {edition: check_edition(capability, edition, directory) for edition in EDITIONS}
    )
    report_path.write_text(json.dumps(evidence), encoding="utf-8")
    for edition, status in evidence["editions"].items():
        print(f"{edition} edition: {status}", flush=True)
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capability", choices=CAPABILITIES)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    evidence = run_capability(args.capability, args.directory)
    outcome = evidence["status"]
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            print(f"status={OUTPUTS[outcome]}", file=stream)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as stream:
            for edition, status in evidence["editions"].items():
                print(f"- {edition.capitalize()} edition: **{status}**.", file=stream)
    return int(outcome in {"failed", "incomplete"})


if __name__ == "__main__":
    sys.exit(main())
