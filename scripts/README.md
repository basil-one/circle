# Circle3 paper builds and releases

Both editions use the shared manuscript, metadata and BibTeX records. The illustrated
Author edition uses LuaLaTeX and Noto fonts. The Academic edition uses pdfLaTeX and the
single-column `acmlarge` proceedings format with embedded Unicode-mapped Type 1 fonts.

## Build and verify

From the repository root on Debian or Ubuntu (x86-64), run one of these commands.

```sh
bash scripts/build-paper-pdf.sh                   # Author, as used by Release Publish
bash scripts/build-paper-pdf.sh --edition academic # Academic
bash scripts/build-paper-pdf.sh --edition both     # Quality Gate and editorial preview
```

The bootstrap verifies the installer, TeX Live index, Pandoc, fonts, veraPDF
and Python wheel against pinned hashes. TeX Live verifies the index signature
and fetches packages in parallel, checking their hashes against that index.
The bootstrap checks prerequisites before reusing a fingerprinted installation
under `CIRCLE_PAPER_TOOLS` or the runner/user cache. Build provenance records the
snapshot stamped by that verified bootstrap. Java, Poppler and GPG come
from the runner or OS package repository. Both editions must pass veraPDF's
PDF/UA-2 + Tagged PDF profile and the PDF structure audit before output.

Dependency Review and Dependabot cover dependencies visible to the repository's
dependency graph. Check upstream security and licensing information when
refreshing the shell-pinned tools or the vendored ACM sources.

| Edition | Verified output | Distribution |
| --- | --- | --- |
| Author | `assets/pdfs/circle3-paper.pdf` | Public Paper download through GitHub Releases |
| Academic | `assets/pdfs/5-basil.pdf` | On-demand preview artifact for review and approval |

[Paper Preview](../.github/workflows/paper-preview.yml) uses the branch or tag
selected when you choose **Run workflow** in GitHub Actions. Select a ref that
contains this version of the workflow. If a release tag is unavailable in the
picker, use `gh workflow run paper-preview.yml --ref <release-tag>`.
GitHub records the commit SHA at dispatch. The workflow checks out that SHA and
verifies it before building, so later changes to the branch or tag cannot change
the preview's source. It runs Content, Link and Rendering Integrity on the exact
verified outputs before uploading the
`circle3-paper-preview` artifact. The artifact contains both PDFs, the detailed
reports and `evidence/paper-review-report.json`, which ties the checks to the
source SHA and each PDF's SHA-256. A link advisory remains visible in the report.

For a submission handoff, confirm the report records a clean checkout, check its
source SHA against the revision approved for submission, and review its Quality Gate
results. Compare `sha256sum 5-basil.pdf`
with the Academic entry in `paper-review-report.json`, review the exact PDF and
its check results, and record the source SHA, checksum and preview run link with
the editorial approval. Use those approved bytes for human submission. The
submission filename uses Pasture 5 and the DOI retains the zero in
`10.64346/PLoP2026p05`.

[Paper Build Integrity](../.github/workflows/paper-build-integrity.yml) also
uploads both verified outputs. Paper Content, Link and Rendering Integrity
independently build both editions. Quality Pulse reports their results.
[The quality capability inventory](../.github/QUALITY.md#capabilities-in-operation)

### Editorial accessibility review

Review the [12 Author illustration descriptions](content/author-illustrations.json)
against the image paths and their context in the PDF. In a PDF 2.0 reader with a
screen reader, navigate by heading and link. Check that Author cover, abstract,
both rights notices, contents and illustrations are announced in order. Tab through
the contents and follow Acknowledgements and References, which have separate
destinations. In the Academic PDF, read the title, author, abstract, classification,
citation, correspondence and proceedings rights, then follow a citation to its
reference. Review any other printed publication text for stray escapes or journal
furniture. The build checks the configured metadata and tagged running furniture.
Listen for the right arrows in the classification and in both editions’
Leadership Lenses. Check that rules and repeated folios do not interrupt reading.
Review reflow and page breaks visually in both PDFs.
Machine validation covers PDF structure and automated PDF/UA requirements. Reader
behavior, readability and description accuracy require editorial verification.

## Reviewed release and recovery

Follow [the repository release conventions](../.github/CONVENTIONS.md#changelog-and-releases)
and use [Release Publish](../.github/workflows/release-publish.yml) for an authorized
version. The existing changelog-only PR goes through the Quality Gate before
publication. GitHub Releases serves the stable Author file `circle3-paper.pdf`
and versioned `circle3-paper-vX.Y.Z.pdf` with byte-identical content.
[The public Paper download](https://github.com/basil-one/circle/releases/latest/download/circle3-paper.pdf)

Rerun Release Publish with the same version to resume an interrupted draft.
When a verified asset survives, the workflow uses those exact bytes to restore
the pair. Otherwise it rebuilds from the approved revision. A conflicting draft
or published defect requires human review.
[Paper Publication Integrity](../.github/workflows/paper-publication-integrity.yml)
and Quality Pulse verify the public Author release identity, downloads and parity.

## Inputs

[The paper configuration](plop.paper.config.yaml) points to shared Markdown
in `scripts/content/`, `_moves/` and `_lenses/`. Its title and subtitle
appear separately on the illustrated cover and together in the document title.
The title alone is the ACM running title. `framing` describes the Author
presentation and `proceedings` supplies Academic publication metadata, including the author's ORCID iD. The
Academic build uses ACM's native author-name ORCID link and verifies its PDF target.
The Author TOC flags control printed entries and preserve section destinations.
The YAML subset reader handles both this configuration and Markdown front matter.

The edition determines its engine and filename. The low-level
`scripts/build-pdf.py CONFIG` command accepts `--edition` and an optional
`--output-directory`. Use the build script above for verified outputs.

### Scholarly sources and PDF structure

The shared pattern and lens Markdown puts citation keys at their points of use, for
example `<!-- [@manns-rising-2005] -->`. The web build treats these as HTML comments.
The paper generator reveals the keys and emits native Natbib citation commands. Raw
inline LaTeX keeps keys out of bookmarks for citations that appear in headings.
[One BibTeX file](content/circle3-references.bib) holds the records. Both editions run
BibTeX through Latexmk with the pinned ACM reference style for numeric labels and
active bibliography links. Back-matter headings come from the shared Markdown.
The templates use Natbib's public bibliography-heading hook to keep a single
References heading and preserve its distinct navigation target.
Right arrows use the existing edition-specific glyphs as text, including ACM's
classification separator, so they retain their Unicode value without math tags.

### Template compatibility

The Academic build generates `acmart` from the
[vendored and checksum-verified ACM 2.22 sources](paper/third_party/acmart/README.md).
The organizer's [Hillside DOI patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing)
is fetched separately with a pinned SHA-256 rather than vendored. The class keeps the native
ACM publisher citation and uses the existing header adjustment to select the
ACM proceedings furniture in `acmlarge` and suppress the journal footer.
[Modern single-column PLoP-family precedent](https://www.plopcon.org/pastplops/2022/index.php?nav=sl-ploppaperscfp)

The isolated [Academic tagging adapter](paper/academic-tagging.tex) connects
ACM's custom front matter to LaTeX tagging: it exposes Title and Abstract,
uses the tagged footnote writer, marks decorative rules as artifacts and
puts proceedings rights after the citation in reading order. It preserves the
upright third-level heading numerals using the native heading instance.
The [Author template](template.tex) marks the illustrated cover and rights
layout with semantic roles and uses LaTeX contents-line tagging for the
custom short TOC. The Author title, abstract and appendix headings are tagged
where the cover design places them. The dated LaTeX snapshot pins the tagging
interfaces used by both adapters.
