"""Independently gate the font and the rendered tagging on the PDF being reviewed."""
from collections import Counter
from pathlib import Path
import subprocess
import sys

import pikepdf

pdf_path = Path(sys.argv[1])
fonts = subprocess.check_output(["pdffonts", pdf_path], text=True).splitlines()[2:]
assert fonts
for record in fonts:
    fields = record.split()
    assert fields[1:3] == ["Type", "1"] and fields[-5] == fields[-3] == "yes", record

def walk(node):
    if isinstance(node, pikepdf.Array):
        for item in node:
            yield from walk(item)
    elif isinstance(node, pikepdf.Dictionary) and "/S" in node:
        yield node
        yield from walk(node.get("/K"))

with pikepdf.open(pdf_path) as pdf:
    assert pdf.pdf_version == "2.0"
    assert pdf.Root.MarkInfo.Marked and str(pdf.Root.Lang) == "en"
    roles = Counter(str(item.S) for item in walk(pdf.Root.StructTreeRoot.K))
    for role in ("/Title", "/footnote", "/section-heading", "/list", "/description", "/Reference"):
        assert roles[role], role
    assert any(item.get("/T") == "Abstract" for item in walk(pdf.Root.StructTreeRoot.K))
    assert any(str(item.S) == "/Aside" and item.get("/T") == "Proceedings rights"
               for item in walk(pdf.Root.StructTreeRoot.K))
    painted = Counter()
    for number, page in enumerate(pdf.pages, 1):
        stack = []
        for args, operator in pikepdf.parse_content_stream(page):
            op = str(operator)
            if op in ("BDC", "BMC"):
                assert not stack, (number, "Nested marked content", args)
                stack.append(str(args[0]))
            elif op == "EMC":
                assert stack, (number, "Unmatched EMC")
                stack.pop()
            elif op in {"Tj", "TJ", "'", '"', "Do", "S", "s", "f", "F", "f*", "B", "B*", "b", "b*", "INLINE IMAGE"}:
                assert stack, (number, "Unmarked paint", op)
                painted[("artifact" if stack[-1] == "/Artifact" else "real", op)] += 1
        assert not stack, (number, "Unclosed mark")
        links = [item for item in page.obj.get("/Annots", [])
                 if str(item.get("/Subtype")) == "/Link"]
        if links:
            assert str(page.obj.Tabs) == "/S", number
        for link in links:
            assert "/StructParent" in link, number
            if str(link.A.S) == "/GoTo":
                assert "/SD" in link.A, number
    assert painted["artifact", "S"] == 2
    print(f"{len(pdf.pages)} PDF 2.0 pages, {len(fonts)} embedded Type 1 font entries with Unicode maps")
    print(f"{roles['/Title']} Title, named Abstract section and Proceedings rights aside, {roles['/Link']} Link elements")
    print("Top-level paint operators", dict(painted))
    print("All scanned paint marked; no overlapping marked-content sequences or unmatched markers")
