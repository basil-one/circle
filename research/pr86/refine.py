"""Apply deliberately narrow discovery probes to the exported LaTeX."""
import json
import re
import sys
from pathlib import Path

edition, variant, filename = sys.argv[1:]
experiment = variant
if variant.startswith("type1-"):
    variant = "clean-metadata"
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
    if variant in {"tagged-note", "clean-metadata"}:
        # acmart copies its footnote handler before the kernel installs tagging.
        # Rebind the copy after installation, keeping the verified Hillside title.
        note = r"""
\makeatletter
\AddToHook{begindocument/end}{\let\@footnotetext@nolink\@footnotetext}
\makeatother
"""
        text = text.replace(r"\begin{document}", note + r"\begin{document}", 1)
    if variant == "clean-metadata":
        classification, = re.findall(r"\\ccsdesc\[500\]\{([^{}]+)\}", text)
        subject = classification.replace("~", " / ", 1)
        text = text.replace(r"\maketitle" + "\n",
                            r"\maketitle" + "\n"
                            + rf"\hypersetup{{pdfsubject={{{{{subject}}}}}}}" + "\n", 1)
    if experiment.startswith("type1-"):
        # Only the drawn separators are decoration; the note and rights remain tagged.
        rules = r"""
\AddToHook{cmd/footnoterule/before}{\tagmcbegin{artifact=layout}}
\AddToHook{cmd/footnoterule/after}{\tagmcend}
\AddToHook{cmd/copyrightpermissionfootnoterule/before}{\tagmcbegin{artifact=layout}}
\AddToHook{cmd/copyrightpermissionfootnoterule/after}{\tagmcend}
"""
        text = text.replace(r"\begin{document}", rules + r"\begin{document}", 1)
    if experiment in {"type1-heading", "type1-topmatter", "type1-roles", "type1-structure", "type1-aside"}:
        number_style = r"""
\AddToHook{cmd/ParseLaTeXeHeading/before}{%
  \IfInstanceExistsT{heading}{subsubsection-@startsection}{%
    \EditInstance{heading}{subsubsection-@startsection}{number-decls=\upshape}}}
"""
        text = text.replace(r"\begin{document}", number_style + r"\begin{document}", 1)
    if experiment in {"type1-topmatter", "type1-roles", "type1-structure", "type1-aside"}:
        # This class command delivers an already-tagged box. Do not begin an
        # extra paragraph that wraps its marked-content sequences.
        box = r"""
\AddToHook{cmd/@printtopmatter/before}{\tagpdfparaOff}
\AddToHook{cmd/@printtopmatter/after}{\tagpdfparaOn}
"""
        text = text.replace(r"\begin{document}", box + r"\begin{document}", 1)
    if experiment == "type1-roles":
        # Tag title text when rendering it, independently of its XMP and
        # citation use. Wrap the abstract without adding a visible heading.
        roles = r"""
\NewDocumentCommand{\CircleTitle}{m}{%
  \texorpdfstring{\tagpdfparaOff\tagstructbegin{tag=Title}%
    \tagmcbegin{}\leavevmode#1\par\tagmcend\tagstructend\tagpdfparaOn}{#1}}
\AddToHook{cmd/@mkabstract/before}{\tagstructbegin{tag=Sect,title={Abstract}}}
\AddToHook{cmd/@mkabstract/after}{\tagstructend}
"""
        # The class copies the title variable into the publisher citation, so
        # enable the semantic title macro only during actual title-box assembly.
        roles += r"""
\makeatletter
\NewCommandCopy{\CirclePlainTitle}\@title
\AddToHook{cmd/@mktitle/before}{\let\@title\CircleTaggedTitle}
\AddToHook{cmd/@mktitle/after}{\let\@title\CirclePlainTitle}
\newcommand\CircleTaggedTitle{\CircleTitle{\CirclePlainTitle}}
\makeatother
"""
        text = text.replace(r"\begin{document}", roles + r"\begin{document}", 1)
    if experiment in {"type1-structure", "type1-aside"}:
        structure = r"""
\makeatletter
\newcommand\CircleTypesetTitle[1]{%
  \begingroup\tagpdfparaOff
    \tagstructbegin{tag=Title}\tagmcbegin{}\noindent#1\par
    \tagmcend\tagstructend
  \endgroup}
\patchcmd{\@mktitle@i}{\@titlefont\noindent\@title\@translatedtitle}
  {\@titlefont\CircleTypesetTitle{\@title\@translatedtitle}}
  {}{\PackageError{circle-probe}{Cannot locate native ACM title text}{}}
\makeatother
\AddToHook{cmd/@mkabstract/before}{\tagstructbegin{tag=Sect,title={Abstract}}}
\AddToHook{cmd/@mkabstract/after}{\tagstructend}
"""
        text = text.replace(r"\begin{document}", structure + r"\begin{document}", 1)
    if experiment == "type1-aside":
        aside = r"""
\NewCommandCopy{\CircleCopyrightText}{\footnotetextcopyrightpermission}
\RenewDocumentCommand{\footnotetextcopyrightpermission}{+m}{%
  \tagstructbegin{tag=Aside,title={Proceedings rights},stash,label=circle-proceedings-rights}%
  \CircleCopyrightText{#1}%
  \tagstructend}
"""
        text = text.replace(r"\begin{document}", aside + r"\begin{document}", 1)
        text = text.replace(r"\maketitle" + "\n",
                            r"\maketitle" + "\n" + r"\tagstructuse{circle-proceedings-rights}" + "\n", 1)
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
    if variant in {"refined", "checked", "aligned", "anchors"}:
        # Use the native tagged contentsline machinery for the existing compact,
        # curated TOC. The two columns still align visually within a single block.
        start = text.index(r"\begin{tabular}{@{}l@{\hspace{2.5em}}r@{}}")
        end = text.index(r"\end{tabular}", start) + len(r"\end{tabular}")
        rows = re.findall(r"\\hyperlink\{([^{}]+)\}\{([^\n]+?)\} & ", text[start:end])
        assert len(rows) == 14
        toc = ["\\begin{minipage}{0.52\\textwidth}",
               "\\setcounter{tocdepth}{2}",
               "\\UseTaggingSocket{toc/starttoc/before}{Table of Contents}"]
        if variant in {"aligned", "anchors"}:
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
        if variant in {"aligned", "anchors"}:
            # LaTeX counters are otherwise global even inside this minipage.
            toc.append(r"\setcounter{tocdepth}{3}")
        text = text[:start] + "\n".join(toc) + text[end:]
    if variant == "anchors":
        # Put each named navigation target inside the relevant heading
        # or the structural group containing its illustrated cover.
        text = text.replace(r"\hypertarget{abstract}{}\phantomsection\label{abstract}", "", 1)
        text = text.replace(r"\tagstructbegin{tag=H1}\tagmcbegin{}\leavevmode" + "\n"
                            + r"{\Large \headingfont\bfseries\color{headingcolor} Abstract}",
                            r"\tagstructbegin{tag=H1}\MakeLinkTarget*{abstract}\label{abstract}"
                            + r"\tagmcbegin{}\leavevmode" + "\n"
                            + r"{\Large \headingfont\bfseries\color{headingcolor} Abstract}", 1)
        text = re.sub(r"\\hypertarget\{introduction\}\{\}\s*\\phantomsection\s*\\label\{introduction\}\s*",
                      "", text, count=1)
        text = text.replace(r"\section{Introduction}",
                            r"\NextLinkTarget{introduction}\section{Introduction}\label{introduction}", 1)
        for title in ("Acknowledgements", "References"):
            name = title.lower()
            old = rf"\section[{title}]{{\phantomsection\hypertarget{{{name}}}{{}}{title}}}\label{{{name}}}"
            new = rf"\NextLinkTarget{{{name}}}\section{{{title}}}\label{{{name}}}"
            assert old in text
            text = text.replace(old, new, 1)
        image_cover = re.compile(
            r"\\hypertarget\{((?:section-|pattern-)[^{}]+|discussion|conclusion)\}\{\}"
            r"\s*\\phantomsection\s*\\label\{\1\}"
            r"(\s*\\vspace\*\{\\fill\}\s*\\begin\{center\}\s*"
            r"\\CircleThreeImage[^\n]+\s*\\end\{center\})"
        )
        def cover(match):
            name, image = match.groups()
            return (rf"\tagstructbegin{{tag=Div}}\MakeLinkTarget*{{{name}}}\label{{{name}}}"
                    + image + "\n" + r"\tagstructend")
        text, count = image_cover.subn(cover, text)
        assert count == 10, count
    return text

path.write_text(academic(source) if edition == "academic" else author(source))
