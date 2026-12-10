"""Proceedings presentation for the shared Circle3 manuscript."""

import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import indent
from urllib.request import urlopen

from scripts.common.paper_editions import ENGINES

from .scholarly import BIBLIOGRAPHY_MARKDOWN, latex_environment

ACMART = Path(__file__).resolve().parent / "third_party" / "acmart"
HILLSIDE = "https://drive.google.com/uc?export=download&id=1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS"
CLASS_SHA = "240f8f02aeda394e2912b75751d0cbb671f59159001fc09d6bef682093df4f1b"
PATCH_SHA = "dbe00fd48f565e70978e3b0a6c16445d6d569daaf374b14cc8e4bb7b87bf86cd"
SOURCE_HASHES = {
    "acmart.dtx": "a9356da563514a1d48c15fe47d0e5022be2ed538a198a7c6c15d047e234ada4d",
    "acmart.ins": "fa7daaa9375775ce699f33f909667bdb83c0408fd8d67606926df86c346c4044",
}


def anchored_heading(markdown, anchor, shift=0):
    if not markdown.strip():
        return ""
    markdown = re.sub(r"(?m)^#+(?= )", lambda match: "#" * (len(match[0]) + shift), markdown)
    heading, _, rest = markdown.strip().partition("\n")
    return f"{heading.strip()} {{#{anchor}}}\n{rest}"


def lens_markdown(body):
    """Translate standalone exercise labels into Pandoc definition lists."""
    # Keep adjacent run-in headings with their opening text.
    body = re.sub(
        r"(?m)^### [^\n]+\n\n(?=#### )",
        lambda heading: r"\Needspace{4\baselineskip}" + "\n\n" + heading[0],
        body,
    )
    labels = re.compile(r"(?m)^\*\*([^*\n]+)\*\*\n\n(?=\S)(?!\*\*[^*\n]+\*\*$)")
    parts = []
    for block in re.split(r"(?m)(?=^#{2,4} )", body):
        if block.startswith("## "):
            # Keep the lens title, subtitle, and opening lines on the same page.
            parts.append(r"\Needspace{8\baselineskip}")
        elif re.match(r"#### \d+\. ", block) and re.search(r"(?m)^(?:[-+*] |\*\*)", block):
            # Keep a numbered prompt with its opening options at page boundaries.
            parts.append(r"\Needspace{9\baselineskip}")
        opening, *entries = labels.split(block)
        parts.append(opening.strip())
        for term, definition in zip(entries[::2], entries[1::2], strict=True):
            content = indent(definition.rstrip(), "    ")
            parts.append(f"{term}\n\n:   {content[4:]}")
    return "\n\n".join(part for part in parts if part)


def section_markdown(section):
    title = section["title"].removeprefix("Appendix: ")
    parts = [f"# {title} {{#{section['anchor']}}}"]
    for pattern in section["patterns"]:
        body = anchored_heading(pattern["body"], pattern["anchor"], 1)
        if section["is_appendix"]:
            body = lens_markdown(body)
        parts.append(body)
    if section["is_appendix"]:
        parts.insert(0, r"\appendix")
    return "\n\n".join(parts)


def back_matter(sections):
    parts = []
    for section in sections:
        label, anchor, body = section["label"], section["anchor"], section["body"]
        if label == "Acknowledgements":
            start = f"```{{=latex}}\n\\begin{{acks}}\n\\label{{{anchor}}}\n```"
            parts.extend((start, body, "```{=latex}\n\\end{acks}\n```"))
        else:
            if label == "References":
                body = BIBLIOGRAPHY_MARKDOWN
            parts.append(f"# {label} {{#{anchor} .unnumbered}}\n\n{body}")
    return "\n\n".join(parts)


def manuscript(sections, intro, discussion, conclusion, back):
    main = [section_markdown(section) for section in sections if not section["is_appendix"]]
    appendix = [section_markdown(section) for section in sections if section["is_appendix"]]
    return "\n\n".join(
        part for part in (intro, *main, discussion, conclusion, back, *appendix) if part
    )


def download(url, destination):
    with urlopen(url, timeout=45) as response:
        data = response.read(2_000_001)
    if not 0 < len(data) <= 2_000_000:
        raise ValueError(f"Unexpected template download size for {destination.name}")
    destination.write_bytes(data)


def verify_digest(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected checksum for {path.name}")


def prepare_template(work):
    for name, checksum in SOURCE_HASHES.items():
        source = ACMART / name
        verify_digest(source, checksum)
        shutil.copyfile(source, work / name)
    subprocess.run(
        ["latex", "-interaction=batchmode", "-halt-on-error", "acmart.ins"],
        cwd=work,
        check=True,
        timeout=60,
    )
    verify_digest(work / "acmart.cls", CLASS_SHA)
    patch = work / "HillsidePatch-doi.tex"
    try:
        download(HILLSIDE, patch)
    except OSError as error:
        raise ValueError(f"Could not download the pinned Hillside DOI patch: {error}") from error
    verify_digest(patch, PATCH_SHA)


def build(markdown, variables, output):
    template = Path(__file__).with_name("academic.tex").resolve()
    with TemporaryDirectory(prefix="circle3-academic-") as directory:
        work = Path(directory)
        prepare_template(work)
        shutil.copyfile(template.with_name("academic-tagging.tex"), work / "academic-tagging.tex")
        args = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "latex",
            "--number-sections",
            "--template",
            str(template),
            "-o",
            "paper.tex",
        ]
        for name, value in variables.items():
            args.extend(("-V", f"{name}={value}"))
        subprocess.run(args, cwd=work, input=markdown, text=True, check=True, timeout=60)
        subprocess.run(
            [
                "latexmk",
                "-norc",
                "-pdf",
                f"-pdflatex={ENGINES['academic']} %O %S",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "paper.tex",
            ],
            cwd=work,
            check=True,
            timeout=180,
            env=latex_environment(),
        )
        pdf = work / "paper.pdf"
        verify_format(pdf)
        verify_proceedings_metadata(pdf, variables)
        output.write_bytes(pdf.read_bytes())


def verify_format(pdf):
    info = subprocess.check_output(["pdfinfo", "-f", "1", "-l", "99999", pdf], text=True)
    sizes = re.findall(r"^Page\s+\d+ size:\s+(\d+) x (\d+) pts", info, re.MULTILINE)
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.MULTILINE)[1])
    if len(sizes) != pages or not sizes or set(sizes) != {("612", "792")}:
        raise ValueError("Academic PDF must use US Letter on every page")
    fonts = subprocess.check_output(["pdffonts", pdf], text=True).splitlines()[2:]
    if not fonts or any(
        row.split()[1:3] != ["Type", "1"] or row.split()[-5] != "yes" or row.split()[-3] != "yes"
        for row in fonts
    ):
        raise ValueError("Academic PDF must use embedded Type 1 fonts with Unicode maps")


def verify_proceedings_metadata(pdf, metadata):
    text = subprocess.check_output(["pdftotext", "-layout", pdf, "-"], text=True, timeout=60)
    first_page = " ".join(text.split("\f", 1)[0].split())
    if re.search(r"&(?:amp|apos|quot|lt|gt|nbsp|#\d+|#x[0-9a-f]+);", first_page, re.I):
        raise ValueError("Academic first page contains a literal escaped entity")
    expected = (
        f"{metadata['ccs_domain']} → {metadata['ccs_topic']}",
        f"{metadata['conference_short']}, {metadata['conference_date']}, {metadata['venue']}",
        f". {metadata['year']}. {metadata['short_title']}",
        "ACM, New York, NY, USA",
        # acmlarge prints the institution and country. City and state remain in the source.
        f", {metadata['institution']}, {metadata['country']}",
        f"Correspondence: {metadata['email']}",
        f"© {metadata['year']} Copyright held by the owner/author(s).",
        f"Hillside ISBN {metadata['isbn']}",
        f"https://doi.org/{metadata['doi']}",
    )
    missing = [item for item in expected if item not in first_page]
    if missing:
        raise ValueError(f"Missing Academic proceedings metadata: {', '.join(missing)}")
    if re.search(
        r"\b(?:Publication\s+date\s*:|(?:Vol\.|Volume)\s*\d+\s*,\s*(?:No\.|Issue)\s*\d+)",
        text,
        re.I,
    ):
        raise ValueError("Academic PDF contains generic ACM journal metadata")
