"""Build settings shared by the two paper editions and their checks."""

from pathlib import Path

OUTPUT_DIRECTORY = Path("assets/pdfs")
FILENAMES = {"author": "circle3-paper.pdf", "academic": "5-basil.pdf"}
ENGINES = {"author": "lualatex", "academic": "pdflatex"}
EDITIONS = tuple(FILENAMES)


def filename(edition):
    return FILENAMES[edition]
