"""Canonical names for the Circle3 paper deliverables."""

EDITIONS = ("author", "academic")
LEGACY_LAST_TAG = "v0.3.4"


def filename(edition):
    return f"circle3-paper-{edition}.pdf"


def asset_pairs(tag):
    """Names for a new, two-edition release."""
    return {
        edition: (filename(edition), f"circle3-paper-{edition}-{tag}.pdf")
        for edition in EDITIONS
    }


def published_pairs(tag):
    """The last single-edition release remains valid during the transition."""
    if version_tuple(tag) <= version_tuple(LEGACY_LAST_TAG):
        return {"author": ("circle3-paper.pdf", f"circle3-paper-{tag}.pdf")}
    return asset_pairs(tag)



def version_tuple(tag):
    return tuple(map(int, tag.removeprefix("v").split(".")))
