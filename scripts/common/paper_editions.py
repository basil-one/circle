"""Output names shared by the paper build and quality checks."""

FILENAMES = {"author": "circle3-paper.pdf", "academic": "5-basil.pdf"}
EDITIONS = tuple(FILENAMES)


def filename(edition):
    return FILENAMES[edition]
