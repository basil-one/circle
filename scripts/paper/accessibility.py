"""Verify the PDF/UA-2 report and edition-specific PDF structure."""

import json
import re
import subprocess
import unicodedata
from collections import Counter
from copy import copy
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject, NameObject

from scripts.paper.scholarly import full_title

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
                raise ValueError(f"Unmarked drawing operation {operator!r} on page {number}")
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
        if "/StructParent" not in link or (action.get("/S") == "/GoTo" and "/SD" not in action):
            raise ValueError(f"Link lacks a structural parent or destination on page {number}")
    return len(links)


def check_author_orcid(page, orcid, edition):
    expected = f"https://orcid.org/{orcid}"
    urls = {
        annotation.get_object().get("/A", {}).get("/URI")
        for annotation in page.get("/Annots", [])
        if annotation.get_object().get("/Subtype") == "/Link"
    }
    if (expected in urls) != (edition == "academic"):
        raise ValueError(f"Incorrect {edition} first-page ORCID link: {expected}")


def check_proceedings_furniture(page, number):
    # LaTeX marks running heads and footers as artifacts. Leave the text positioning
    # and font operators intact so pypdf can decode the selected text normally.
    contents = page.get_contents()
    scopes, operations = [], []
    for operands, operator in contents.operations:
        if operator in (b"BDC", b"BMC"):
            scopes.append(str(operands[0]) == "/Artifact")
        elif operator == b"EMC":
            scopes.pop()
        if operator not in (b"Tj", b"TJ", b"'", b'"', b"Do") or any(scopes):
            operations.append((operands, operator))
    furniture = copy(page)
    contents.operations = operations
    furniture[NameObject("/Contents")] = contents
    if re.search(
        r"\b(?:Publication\s+date\s*:|(?:Vol\.|Volume)\s*\d+\s*,\s*(?:No\.|Issue)\s*\d+)",
        furniture.extract_text(),
        re.I,
    ):
        raise ValueError(f"Academic page {number} contains ACM journal furniture")


def check_semantics(nodes, edition):
    roles = Counter(str(node["/S"]) for node in nodes)
    required = {"/Title", "/section-heading", "/item", "/Link", "/Reference"}
    if edition == "academic":
        required |= {"/description", "/Aside", "/footnote"}
        names = {str(node.get("/T")) for node in nodes}
        if not {"Abstract", "Proceedings rights"} <= names:
            raise ValueError("Academic abstract or rights lack a named structure element")
    if required - roles.keys():
        raise ValueError(f"Missing {edition} structure roles: {sorted(required - roles.keys())}")
    if edition == "author":
        expected = json.loads(ILLUSTRATIONS.read_text(encoding="utf-8")).values()
        descriptions = [str(node.get("/Alt", "")) for node in nodes if node["/S"] == "/Figure"]
        if Counter(map(description_key, expected)) != Counter(map(description_key, descriptions)):
            raise ValueError(
                "Author figure descriptions differ from the reviewed source collection"
            )
        if not roles["/TOCI"] or roles["/Table"]:
            raise ValueError("Author contents or other layout blocks lack appropriate semantics")
    return roles


def description_key(text):
    normalized = unicodedata.normalize("NFKC", text).replace("’", "'")
    return " ".join(normalized.split())


XMP = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "dc": "http://purl.org/dc/elements/1.1/",
    "prism": "http://prismstandard.org/namespaces/basic/3.0/",
    "rights": "http://ns.adobe.com/xap/1.0/rights/",
    "xml": "http://www.w3.org/XML/1998/namespace",
}
DEFAULT_TEXT = "/rdf:Alt/rdf:li[@xml:lang='x-default']"


def expected_metadata(config, edition):
    metadata = config["metadata"]
    fields = {
        "dc:title" + DEFAULT_TEXT: {full_title(metadata)},
        "dc:creator/rdf:Seq/rdf:li": {metadata["author"]},
        "dc:language/rdf:Bag/rdf:li": {metadata["language"]},
        "dc:subject/rdf:Bag/rdf:li": set(metadata["keywords"]),
    }
    if edition == "academic":
        proceedings = config["proceedings"]
        fields.update(
            {
                "prism:doi": {proceedings["doi"]},
                "prism:isbn": {proceedings["isbn"]},
                "prism:aggregationType": {"book"},
                "prism:publicationName": {
                    f"Proceedings of {proceedings['conference']} ({proceedings['conference_short']})"
                },
                "dc:description" + DEFAULT_TEXT: {
                    f"{proceedings['ccs_domain']} / {proceedings['ccs_topic']}"
                },
                "dc:rights" + DEFAULT_TEXT: {
                    f"© {proceedings['year']} Copyright held by the owner/author(s)."
                },
            }
        )
    else:
        notice = config["framing"]["copyright_notice"]
        rights = (
            f"© {notice['year']} {notice['holder']}. Original content licensed under "
            f"{notice['license_name']}. {notice.get('additional_text', '')}"
        ).strip()
        fields["dc:rights" + DEFAULT_TEXT] = {rights}
        fields["rights:WebStatement"] = {notice["license_url"]}
    return fields


def check_metadata(reader, config, edition):
    xmp = ElementTree.fromstring(reader.root_object["/Metadata"].get_data())
    fields = expected_metadata(config, edition)
    for field, expected in fields.items():
        elements = xmp.findall("rdf:RDF/rdf:Description/" + field, XMP)
        values = {" ".join((element.text or "").split()) for element in elements}
        if values != expected:
            raise ValueError(f"Incorrect {edition} XMP property {field.split('/')[0]}")
    if edition == "academic":
        check_proceedings_properties(reader.metadata, xmp, fields)


def check_proceedings_properties(info, xmp, fields):
    for field in ("prism:volume", "prism:number"):
        if xmp.find("rdf:RDF/rdf:Description/" + field, XMP) is not None:
            raise ValueError(f"Unexpected Academic journal XMP property {field}")
    for key, field in (
        ("/Title", "dc:title" + DEFAULT_TEXT),
        ("/Author", "dc:creator/rdf:Seq/rdf:li"),
        ("/Subject", "dc:description" + DEFAULT_TEXT),
    ):
        if str((info or {}).get(key, "")) not in fields[field]:
            raise ValueError(f"Academic PDF Info {key} disagrees with XMP")


def check_fonts(report, filename):
    rows = report.splitlines()[2:]
    if not rows or any(row.split()[-5:-2:2] != ["yes", "yes"] for row in rows):
        raise ValueError(f"{filename} must have embedded fonts with Unicode maps")
    if any(row.split(maxsplit=3)[1:3] == ["Type", "3"] for row in rows):
        raise ValueError(f"{filename} uses a Type 3 font")
    return len(rows)


def inspect_pdf(pdf, config, edition):
    reader = PdfReader(pdf, strict=True)
    root = reader.root_object
    if reader.pdf_header != "%PDF-2.0" or not root["/MarkInfo"]["/Marked"]:
        raise ValueError(f"{pdf.name} must be a marked PDF 2.0 document")
    if root["/Lang"] != config["metadata"]["language"]:
        raise ValueError(f"{pdf.name} has an incorrect document language")
    if not reader.outline or not reader.pages:
        raise ValueError(f"{pdf.name} must have pages and an outline")
    roles = check_semantics(list(structure_nodes(root["/StructTreeRoot"]["/K"])), edition)
    check_metadata(reader, config, edition)
    check_author_orcid(reader.pages[0], config["proceedings"]["orcid"], edition)
    counts = Counter()
    for number, page in enumerate(reader.pages, 1):
        counts.update(scan_page_content(page, number))
        counts["links"] += scan_page_links(page, number)
        if edition == "academic":
            check_proceedings_furniture(page, number)
    if not counts["links"] or not counts["real"] or not counts["artifact"]:
        raise ValueError("Expected tagged content, links and layout artifacts")
    fonts = check_fonts(subprocess.check_output(["pdffonts", pdf], text=True, timeout=60), pdf.name)
    extracted = subprocess.check_output(["pdftotext", "-enc", "UTF-8", pdf, "-"], timeout=60)
    if "\ufffd" in extracted.decode("utf-8"):
        raise ValueError(f"{pdf.name} has replacement characters in its text")
    return {
        "pages": len(reader.pages),
        "fonts": fonts,
        "roles": dict(roles),
        "paint_and_links": dict(counts),
    }
