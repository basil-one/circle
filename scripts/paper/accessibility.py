"""Verify the PDF/UA-2 report and edition-specific PDF structure."""

import json
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject

ILLUSTRATIONS = Path(__file__).parents[1] / "content/author-illustrations.json"
PROFILE = "PDF/UA-2 + Tagged PDF validation profile"
PAINT = frozenset(
    (
        b"Tj",
        b"TJ",
        b"'",
        b'"',
        b"Do",
        b"INLINE IMAGE",
        b"S",
        b"s",
        b"f",
        b"F",
        b"f*",
        b"B",
        b"B*",
        b"b",
        b"b*",
        b"sh",
    )
)


def check_verapdf(pdf, report):
    with report.open("w", encoding="utf-8") as stream:
        result = subprocess.run(
            ["verapdf", "--format", "json", "--flavour", "ua2", pdf],
            stdout=stream,
            check=False,
            timeout=150,
        )
    data = json.loads(report.read_text(encoding="utf-8"))
    (validation,) = data["report"]["jobs"][0]["validationResult"]
    details = validation["details"]
    if (
        result.returncode
        or validation["profileName"] != PROFILE
        or validation["compliant"] is not True
        or details["failedRules"] != 0
        or details["failedChecks"] != 0
    ):
        raise ValueError(f"PDF/UA-2 validation failed for {pdf.name}; see {report}")
    print(f"{pdf.name}: {PROFILE}, zero failed rules or checks")


def structure_nodes(reference):
    if reference is None:
        return
    node = reference.get_object()
    if isinstance(node, ArrayObject):
        for item in node:
            yield from structure_nodes(item)
    elif isinstance(node, DictionaryObject) and "/S" in node:
        yield node
        yield from structure_nodes(node.get("/K"))


def marked_content_kind(operands, stack, number):
    if operands[0] == "/Artifact":
        return "artifact"
    if "real" in stack:
        raise ValueError(f"Nested real marked content on page {number}")
    return "real" if len(operands) == 2 and "/MCID" in operands[1] else "other"


def scan_page_content(page, number):
    counts = Counter()
    stack = []
    contents = page.get_contents()
    if contents is None:
        raise ValueError(f"Page {number} has no content stream")
    for operands, operator in contents.operations:
        if operator in (b"BDC", b"BMC"):
            stack.append(marked_content_kind(operands, stack, number))
        elif operator == b"EMC":
            if not stack:
                raise ValueError(f"Unmatched end of marked content on page {number}")
            stack.pop()
        elif operator in PAINT:
            if not stack or stack[-1] == "other":
                raise ValueError(
                    f"Unmarked drawing operation {operator!r} on page {number}"
                )
            counts[stack[-1]] += 1
    if stack:
        raise ValueError(f"Unclosed marked content on page {number}")
    return counts


def scan_page_links(page, number):
    links = [
        annotation.get_object()
        for annotation in page.get("/Annots", [])
        if annotation.get_object().get("/Subtype") == "/Link"
    ]
    if links and page.get("/Tabs") != "/S":
        raise ValueError(f"Links lack structure tab order on page {number}")
    for link in links:
        action = link.get("/A", {})
        if "/StructParent" not in link or (
            action.get("/S") == "/GoTo" and "/SD" not in action
        ):
            raise ValueError(
                f"Link lacks a structural parent or destination on page {number}"
            )
    return len(links)


def check_semantics(nodes, edition):
    roles = Counter(str(node["/S"]) for node in nodes)
    required = {"/Title", "/section-heading", "/item", "/Link", "/Reference"}
    if edition == "academic":
        required |= {"/description", "/Aside", "/footnote"}
        names = {str(node.get("/T")) for node in nodes}
        if not {"Abstract", "Proceedings rights"} <= names:
            raise ValueError(
                "Academic abstract or rights lack a named structure element"
            )
    if required - roles.keys():
        raise ValueError(
            f"Missing {edition} structure roles: {sorted(required - roles.keys())}"
        )
    if edition == "author":
        expected = json.loads(ILLUSTRATIONS.read_text(encoding="utf-8")).values()
        descriptions = [
            str(node.get("/Alt", "")) for node in nodes if node["/S"] == "/Figure"
        ]
        if Counter(map(description_key, expected)) != Counter(
            map(description_key, descriptions)
        ):
            raise ValueError(
                "Author figure descriptions differ from the reviewed source collection"
            )
        if not roles["/TOCI"] or roles["/Table"]:
            raise ValueError(
                "Author contents or other layout blocks lack appropriate semantics"
            )
    return roles


def description_key(text):
    normalized = unicodedata.normalize("NFKC", text).replace("’", "'")
    return " ".join(normalized.split())


def check_metadata(reader, config, edition):
    metadata = config["metadata"]
    xmp = ElementTree.fromstring(reader.root_object["/Metadata"].get_data())
    values = {" ".join(element.text.split()) for element in xmp.iter() if element.text}
    expected = {
        metadata["title"],
        metadata["author"],
        metadata["language"],
        *metadata["keywords"],
    }
    if edition == "academic":
        proceedings = config["proceedings"]
        expected |= {
            proceedings["doi"],
            proceedings["isbn"],
            f"{proceedings['ccs_domain']} / {proceedings['ccs_topic']}",
            f"© {proceedings['year']} Copyright held by the owner/author(s).",
        }
    else:
        notice = config["framing"]["copyright_notice"]
        rights = (
            f"© {notice['year']} {notice['holder']}. Original content licensed under "
            f"{notice['license_name']}. {notice.get('additional_text', '')}"
        ).strip()
        expected.add(rights)
        attributes = {
            value for element in xmp.iter() for value in element.attrib.values()
        }
        if notice["license_url"] not in attributes | values:
            raise ValueError("Author XMP license link missing")
    if expected - values:
        raise ValueError(f"{edition} XMP fields missing: {sorted(expected - values)}")


def inspect_pdf(pdf, config, edition):
    reader = PdfReader(pdf, strict=True)
    root = reader.root_object
    if reader.pdf_header != "%PDF-2.0" or not root["/MarkInfo"]["/Marked"]:
        raise ValueError(f"{pdf.name} must be a marked PDF 2.0 document")
    if root["/Lang"] != config["metadata"]["language"]:
        raise ValueError(f"{pdf.name} has an incorrect document language")
    if not reader.outline or not reader.pages:
        raise ValueError(f"{pdf.name} must have pages and an outline")
    roles = check_semantics(
        list(structure_nodes(root["/StructTreeRoot"]["/K"])), edition
    )
    check_metadata(reader, config, edition)
    counts = Counter()
    for number, page in enumerate(reader.pages, 1):
        counts.update(scan_page_content(page, number))
        counts["links"] += scan_page_links(page, number)
    if not counts["links"] or not counts["real"] or not counts["artifact"]:
        raise ValueError("Expected tagged content, links and layout artifacts")
    fonts = subprocess.check_output(
        ["pdffonts", pdf], text=True, timeout=60
    ).splitlines()[2:]
    if not fonts or any(row.split()[-5:-2:2] != ["yes", "yes"] for row in fonts):
        raise ValueError(f"{pdf.name} must have embedded fonts with Unicode maps")
    extracted = subprocess.check_output(
        ["pdftotext", "-enc", "UTF-8", pdf, "-"], timeout=60
    )
    if "\ufffd" in extracted.decode("utf-8"):
        raise ValueError(f"{pdf.name} has replacement characters in its text")
    return {
        "pages": len(reader.pages),
        "fonts": len(fonts),
        "roles": dict(roles),
        "paint_and_links": dict(counts),
    }
