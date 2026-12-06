#!/usr/bin/env python3
"""Build the provisional acmart preview from the approved Circle3 manuscript."""

import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from build_academic_preview import BUILD_PDF, ROOT, latex, manuscript

CLASS_SHA256 = "240f8f02aeda394e2912b75751d0cbb671f59159001fc09d6bef682093df4f1b"
PATCH_SHA256 = "dbe00fd48f565e70978e3b0a6c16445d6d569daaf374b14cc8e4bb7b87bf86cd"
TEMPLATE = Path(__file__).with_name("acmart-preview.tex")
STEM = "circle3-acmart-preview"


def render_source():
    builder = BUILD_PDF.CirclePDFBuilder(str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT))
    metadata = builder.config["metadata"]
    abstract = builder._get_markdown_content(
        builder.config["framing"], inline_key="abstract", file_key="abstract_file"
    )
    fields = {
        "title": latex(metadata["title"]),
        "author": latex(metadata["author"]),
        "email": metadata["email"],
        "keywords": latex(", ".join(metadata["keywords"])),
        "abstract": latex(abstract),
        "body": latex(manuscript(builder)),
    }
    return re.sub(r"\$(\w+)\$", lambda match: fields[match[1]], TEMPLATE.read_text(encoding="utf-8"))


def build(acmart_class, hillside_patch, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as directory:
        work = Path(directory)
        for source, expected, name in (
            (acmart_class, CLASS_SHA256, "acmart.cls"),
            (hillside_patch, PATCH_SHA256, "HillsidePatch-doi.tex"),
        ):
            data = source.read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"{source} does not match the verified {name} used in this experiment")
            (work / name).write_bytes(data)

        tex = work / f"{STEM}.tex"
        tex.write_text(render_source(), encoding="utf-8")
        shutil.copyfile(tex, output_dir / tex.name)
        command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name]
        for _ in range(2):
            result = subprocess.run(command, cwd=work, capture_output=True, text=True)
            log = tex.with_suffix(".log")
            shutil.copyfile(log, output_dir / log.name)
            if result.returncode:
                raise SystemExit(result.stdout)
        pdf = tex.with_suffix(".pdf")
        shutil.copyfile(pdf, output_dir / pdf.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acmart_class", type=Path)
    parser.add_argument("hillside_patch", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    build(args.acmart_class, args.hillside_patch, args.output_dir)
