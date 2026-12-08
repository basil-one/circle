"""Apply deliberately narrow discovery probes to the exported LaTeX."""
import json
import re
import sys
from pathlib import Path

edition, variant, filename = sys.argv[1:]
path = Path(filename)
source = path.read_text()

def academic(text):
    isbn, = re.findall(r"\\hillsideISBN\{([^{}]+)\}", text)
    doi, = re.findall(r"\\hillsideDOI\{([^{}]+)\}", text)
    year, = re.findall(r"\\copyrightyear\{(\d+)\}", text)
    short, name = re.search(r"\\acmConference\[([^]]+)\]\{([^{}]+)\}", text).groups()
    # Current PDF management disables hyperxmp. Supply the same canonical fields
    # using public Hyperref keys and the XMP extension API for ISBN.
    metadata = (
        "\\hypersetup{\n"
        f"  pdfdoi={{{doi}}},\n"
        f"  pdfpublication={{Proceedings of {name} ({short})}},\n"
        "  pdfpubtype={book},\n"
        f"  pdfcopyright={{© {year} Copyright held by the owner/author(s).}}\n"
        "}\n"
        f"\\ExplSyntaxOn\n\\pdfmeta_xmp_add:n {{<prism:isbn>{isbn}</prism:isbn>}}\n\\ExplSyntaxOff\n"
    )
    text = text.replace(r"\begin{document}", metadata + r"\begin{document}", 1)
    if variant == "tagged-note":
        # acmart copies its footnote handler before the kernel installs tagging.
        # Rebind the copy after installation, keeping the verified Hillside title.
        note = r"""
\makeatletter
\AddToHook{begindocument/end}{\let\@footnotetext@nolink\@footnotetext}
\makeatother
"""
        text = text.replace(r"\begin{document}", note + r"\begin{document}", 1)
    if variant == "native-title":
        # Controlled probe only. Load the exact patch but preserve the current
        # class's accessible title implementation. Compare visible branding.
        text = text.replace(r"\input{HillsidePatch-doi.tex}",
            "\\NewCommandCopy{\\CircleNativeMaketitle}{\\maketitle}\n"
            "\\input{HillsidePatch-doi.tex}\n"
            "\\RenewCommandCopy{\\maketitle}{\\CircleNativeMaketitle}")
    return text

def author(text):
    alt = json.loads(Path(__file__).with_name("illustrations.json").read_text())
    def describe(match):
        width, filename = match.groups()
        return rf"\CircleThreeImage[alt={{{alt[filename]}}}]{{{width}}}{{{filename}}}"
    text, count = re.subn(r"\\CircleThreeImage\{((?:[^{}])+?)\}\{(images/[^{}]+)\}", describe, text)
    assert count == len(alt)
    text = text.replace("\\usepackage[utf8]{inputenc}\n", "")
    text = text.replace("\\usepackage{titlesec}\n", "")
    text = re.sub(r"(?m)^\\title(?:format|spacing)[^\n]+\n", "", text)
    style = r"""
\EditInstance{heading}{section}{before-vspace=22pt,after-vspace=10pt,
  heading-decls=\headingfont\LARGE\bfseries\color{headingcolor}}
\EditInstance{heading}{subsection}{before-vspace=16pt,after-vspace=8pt,
  heading-decls=\headingfont\Large\bfseries\color{headingcolor}}
\EditInstance{heading}{subsubsection}{before-vspace=12pt,after-vspace=4pt,
  heading-decls=\headingfont\large\bfseries\itshape\color{headingcolor}}
"""
    text = text.replace(r"\setcounter{secnumdepth}{0}", r"\setcounter{secnumdepth}{0}"+style, 1)
    text = text.replace(r"\(\circ\)", r"{\circlebulletfont ○}")
    text = text.replace(r"\setmainfont{Noto Sans}", r"\setmainfont{Noto Sans}"
                        + "\n" + r"\newfontfamily\circlebulletfont{DejaVu Sans}")
    text = text.replace("colorlinks=true,", """colorlinks=true,
  pdfdisplaydoctitle=true,
  pdfcopyright={© 2026 Michael Basil. Original content licensed under CC BY-SA 4.0. Third-party rights are not covered by this license.},
  pdflicenseurl={https://creativecommons.org/licenses/by-sa/4.0/},
  linktoc=all,""", 1)
    text = text.replace(r"\begin{tabular}{l}", r"\tagpdfsetup{table/tagging=div}\begin{tabular}{l}", 1)
    for label in ("Introduction", "Discussion", "Conclusion"):
        text = text.replace(rf"\subsection{{{label}}}\label{{{label.lower()}}}",
                            rf"\section{{{label}}}", 1)
    for title in ("Abstract", "Table of Contents", "Keywords"):
        old = r"{\Large \headingfont\bfseries\color{headingcolor} " + title + "}"
        new = (r"\tagpdfparaOff\tagstructbegin{tag=H1}\tagmcbegin{}\leavevmode" + "\n"
               + old + "\n" + r"\par\tagmcend\tagstructend\tagpdfparaOn")
        text = text.replace(old, new, 1)
    if variant in {"refined", "checked", "aligned"}:
        # Use the native tagged contentsline machinery for the existing compact,
        # curated TOC. The two columns still align visually within a single block.
        start = text.index(r"\begin{tabular}{@{}l@{\hspace{2.5em}}r@{}}")
        end = text.index(r"\end{tabular}", start) + len(r"\end{tabular}")
        rows = re.findall(r"\\hyperlink\{([^{}]+)\}\{([^\n]+?)\} & ", text[start:end])
        assert len(rows) == 14
        toc = ["\\begin{minipage}{0.52\\textwidth}",
               "\\setcounter{tocdepth}{2}",
               "\\UseTaggingSocket{toc/starttoc/before}{Table of Contents}"]
        if variant == "aligned":
            # Reuse LaTeX's tagged TOC row rendering without the default
            # section-row vertical gap, dotted leaders or forced bold.
            toc.insert(1, r"""
\makeatletter
\def\@dotsep{10000}
\renewcommand*\l@section{\@dottedtocline{1}{0pt}{0pt}}
\renewcommand*\l@subsection{\@dottedtocline{2}{1em}{0pt}}
\makeatother""")
        for destination, label in rows:
            level = "subsection" if label.startswith(r"\hspace{1em}") else "section"
            label = label.removeprefix(r"\hspace{1em}")
            toc.append(rf"\contentsline{{{level}}}{{{label}}}{{\pageref*{{{destination}}}}}{{{destination}}}")
        toc.extend(["\\UseTaggingSocket{toc/starttoc/after}{Table of Contents}", "\\end{minipage}"])
        if variant == "aligned":
            # LaTeX counters are otherwise global even inside this minipage.
            toc.append(r"\setcounter{tocdepth}{3}")
        text = text[:start] + "\n".join(toc) + text[end:]
    return text

path.write_text(academic(source) if edition == "academic" else author(source))
