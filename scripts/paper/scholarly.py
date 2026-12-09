"""Shared scholarly metadata, citation markup, and BibTeX inputs."""

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parent
BIBLIOGRAPHY = PAPER_DIR.parent / "content" / "circle3-references.bib"
BST = PAPER_DIR / "third_party" / "acmart" / "ACM-Reference-Format.bst"
BST_SHA = "7a1307213cd4bb8661530587293578fe9b32fcd47040bebd2de0b423135b8765"
CITATION = re.compile(r"\[@([a-z0-9][a-z0-9-]*)\]")
BIBLIOGRAPHY_MARKDOWN = (
    "```{=latex}\n"
    "\\bibliographystyle{ACM-Reference-Format}\n"
    "\\bibliography{circle3-references}\n"
    "```"
)


def full_title(metadata):
    return f"{metadata['title']} - {metadata['subtitle']}"


def reveal_citations(markdown):
    return re.sub(r"<!--\s*(\[@[a-z0-9][a-z0-9-]*\])\s*-->", r" \1", markdown)


def latex_citations(markdown):
    markdown = reveal_citations(markdown)
    known = {record["id"] for record in bibliography_records()}
    cited = set(CITATION.findall(markdown))
    if cited != known:
        raise ValueError(
            f"Unknown citation keys: {sorted(cited - known)}. Unused records: {sorted(known - cited)}."
        )
    # Raw inline LaTeX keeps Pandoc from putting unresolved citation keys in bookmarks.
    return CITATION.sub(r"\\citep{\1}", markdown)


def latex_environment():
    if hashlib.sha256(BST.read_bytes()).hexdigest() != BST_SHA:
        raise ValueError("Unexpected checksum for ACM-Reference-Format.bst")
    return {
        **os.environ,
        "BIBINPUTS": f"{BIBLIOGRAPHY.parent}{os.pathsep}{os.environ.get('BIBINPUTS', '')}",
        "BSTINPUTS": f"{BST.parent}{os.pathsep}{os.environ.get('BSTINPUTS', '')}",
    }


def bibliography_records():
    data = subprocess.check_output(
        ["pandoc", "-f", "bibtex", "-t", "csljson", BIBLIOGRAPHY], text=True, timeout=60
    )
    return json.loads(data)
