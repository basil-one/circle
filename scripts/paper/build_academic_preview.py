#!/usr/bin/env python3
"""Build the issue #83 preview with the supplied PLoP class and shared paper source."""

import argparse
import hashlib
import importlib.util
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("build_pdf", ROOT / "scripts/build-pdf.py")
BUILD_PDF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILD_PDF)
CLASS_PATH = "ACM-single-column-plop-tex/acmlarge.cls"
CLASS_SHA256 = "194482185311e3d0859adf2ef440165ff06bd53af110cb228c14041bb343ca18"
TEMPLATE = Path(__file__).with_name("academic-preview.tex")


def pattern_section(section):
    title = section["title"]
    parts = [f'# {title.removeprefix("Appendix: ")} {{#{section["anchor"]}}}']
    for pattern in section["patterns"]:
        # Add the section's heading level while preserving the manuscript's hierarchy.
        content = re.sub(r"(?m)^(#{1,5})[ \t]", r"#\1 ", pattern["body"])
        heading, rest = content.split("\n", 1)
        parts.append(f'{heading.strip()} {{#{pattern["anchor"]}}}\n{rest}')
    if section["is_appendix"]:
        parts.insert(0, "\\appendix")
    return "\n\n".join(parts)


def manuscript(builder):
    intro, _, intro_anchor, _ = builder._get_body_intro()
    back, _, back_anchor, _ = builder._get_body_back_matter()
    discussion_title, discussion_anchor = builder._get_discussion_meta()
    conclusion_title, conclusion_anchor = builder._get_conclusion_meta()
    _, abstract_anchor, _ = builder._get_framing_abstract_toc_settings()
    core, appendix, links = [], [], {}
    sections = builder._plan_pdf_sections(
        builder._get_pattern_sections(),
        {intro_anchor, back_anchor, discussion_anchor, conclusion_anchor, abstract_anchor},
        [],
        [],
        links,
    )
    for section in sections:
        (appendix if section["is_appendix"] else core).append(pattern_section(section))
    parts = [re.sub(r"(?m)^#(#+ )", r"\1", intro), *core]
    for key, title, anchor in (
        ("discussion", discussion_title, discussion_anchor),
        ("conclusion", conclusion_title, conclusion_anchor),
    ):
        content = builder._get_markdown_content(
            builder.config[key], inline_key="main_text", file_key="main_text_file"
        )
        heading, rest = content.split("\n", 1)
        if heading.strip() != f"## {title}":
            raise ValueError(f"Expected the shared {title} heading")
        parts.append(f"# {title} {{#{anchor}}}\n{rest}")
    parts.extend([back, *appendix])
    return builder._replace_unicode_arrows(builder._clean_pdf_markdown("\n\n".join(parts), links))


def latex(markdown):
    return subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "latex", "--number-sections", "--no-highlight"],
        input=markdown,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def font_maps():
    """Load Debian's CM-Super maps for a user-local TeX tree if present."""
    maps = ("cm-super-minimal-t1.map", "cm-super-extended-t1.map")
    return "\n".join(
        rf"\pdfmapfile{{+{name}}}"
        for name in maps
        if subprocess.run(["kpsewhich", name], capture_output=True, check=False).returncode == 0
    )


def expose_abstract(class_data):
    # The legacy class hides its abstract together with the obsolete CCS field.
    # Keep the template's abstract slot while leaving the unconfirmed field empty.
    class_data = class_data.replace(rb"\ifx \@categories\@empty", rb"\iffalse", 1)
    return class_data.replace(
        rb"Categories and Subject Descriptors: \@categories",
        rb"\ifx\@categories\@empty\else Categories and Subject Descriptors: \@categories\fi",
        1,
    )


def verify_fonts(pdf):
    rows = subprocess.check_output(["pdffonts", pdf], text=True).splitlines()[2:]
    for row in rows:
        columns = row.split()
        if columns[1:3] != ["Type", "1"] or columns[-5] != "yes":
            raise ValueError(f"Expected an embedded Type 1 font: {row}. Check CM-Super installation.")
    if not rows:
        raise ValueError("The Academic PDF contains no fonts.")


def build(archive, output_dir):
    with ZipFile(archive) as template_zip:
        class_data = template_zip.read(CLASS_PATH)
    if hashlib.sha256(class_data).hexdigest() != CLASS_SHA256:
        raise ValueError("acmlarge.cls does not match the class in the PLoP ZIP linked in #83")

    builder = BUILD_PDF.CirclePDFBuilder(str(ROOT / "scripts/plop.paper.config.yaml"), str(ROOT))
    meta = builder.config["metadata"]
    abstract = builder._get_markdown_content(
        builder.config["framing"], inline_key="abstract", file_key="abstract_file"
    )
    fields = {
        "title": latex(meta["title"]),
        "author": latex(meta["author"]),
        "email": meta["email"],
        "keywords": latex(", ".join(meta["keywords"])),
        "abstract": latex(abstract),
        "font_maps": font_maps(),
        "body": latex(manuscript(builder)),
    }
    document = re.sub(r"\$(\w+)\$", lambda match: fields[match[1]], TEMPLATE.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = "circle3-academic-preview"
    with TemporaryDirectory() as work:
        work = Path(work)
        (work / "acmlarge.cls").write_bytes(expose_abstract(class_data))
        (output_dir / f"{stem}.tex").write_text(document, encoding="utf-8")
        (work / f"{stem}.tex").write_text(document, encoding="utf-8")
        command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{stem}.tex"]
        for _ in range(2):
            result = subprocess.run(command, cwd=work, capture_output=True, text=True)
            (output_dir / f"{stem}.log").write_bytes((work / f"{stem}.log").read_bytes())
            if result.returncode:
                raise SystemExit(result.stdout)
        pdf = work / f"{stem}.pdf"
        verify_fonts(pdf)
        (output_dir / pdf.name).write_bytes(pdf.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template_zip", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    build(args.template_zip, args.output_dir)
