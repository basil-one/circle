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

The bootstrap supplies the SHA-256-pinned TeX Live index to both TeX Live
commands. TeX Live fetches packages in parallel, verifies the repository
signature and checks the package containers against the index. The bootstrap also verifies the installer,
Pandoc, Author fonts, veraPDF 1.30.4 and the hash-locked Python wheel. It caches
installations under a fingerprint of the bootstrap and Python requirements
in `CIRCLE_PAPER_TOOLS` when set, or the runner/user cache otherwise. It checks
prerequisites on reuse and reinstalls an interrupted or invalid installation.
Java, Poppler and GPG come from the runner or the OS package repository.
Both editions must pass the veraPDF
PDF/UA-2 + Tagged PDF profile with zero failed rules or checks and the PDF
structure audit before the build exposes their output.

Dependency Review and Dependabot cover dependencies visible to the repository's
dependency graph. Check upstream security and licensing information when
refreshing the shell-pinned tools or the vendored ACM sources.

| Edition | Verified output | Distribution |
| --- | --- | --- |
| Author | `assets/pdfs/circle3-paper.pdf` | Public Paper download through GitHub Releases |
| Academic | `assets/pdfs/5-basil.pdf` | On-demand preview artifact for review and approval |

[Paper Preview](../.github/workflows/paper-preview.yml) requires the full source
commit SHA and verifies the checkout before building. Select a workflow ref that
contains the current preview workflow. It runs Content, Link and Rendering
Integrity on the exact verified outputs before uploading the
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
reference and inspect the Leadership Lenses lists. Check that rules and repeated
folios do not interrupt reading. Review reflow and page breaks visually in both PDFs.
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

- `scripts/plop.paper.config.yaml` — build config (strict)
- `scripts/template.tex` and `scripts/paper/academic.tex` — edition templates
- `scripts/paper/` — content, link, rendering, and publication integrity validators
- `tests/paper/` — paper build, release helper, and validator tests
- `scripts/content/*.md` — longform markdown blocks referenced by the config
- `_moves/*.md`, `_lenses/*.md` — pattern sources (web + PDF share these)

## Config shape (top-level)

- `output`: `filename`, `directory`
- `metadata`: `title`, `author`, `date`, `url`, `email`, `language`, `keywords`
- `proceedings`: Academic affiliation, CCS code and descriptor, conference, year, ISBN, DOI, and registration status
- `framing`: cover/abstract/TOC labels + cover images + `abstract_file` and optional `copyright_notice`
- `body`: `introduction_file` + `back_matter_file` (+ labels/anchors/include flags)
- `sections`: ordered pattern sections with `intro_image` and `patterns[]` entries
- `conclusion`: final page (image + main text file + CTA)

Inline markdown in YAML is not supported; use `*_file` keys.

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

Shared title, author, email, language and keywords come from `metadata`.
`proceedings` supplies the Academic affiliation, CCS, event, year, ISBN and DOI.
The templates publish edition-specific rights in the PDF and XMP. The Academic
template uses native ACM title, affiliation, corresponding author, abstract, CCS,
acknowledgements, sections, appendix and lists. Bibliography records format
through the ACM style both editions use.

### Template compatibility

The Academic build generates `acmart` from the
[vendored and checksum-verified ACM 2.22 sources](paper/third_party/acmart/README.md).
The organizer's [Hillside DOI patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing)
is fetched separately with a pinned SHA-256. TODO: confirm redistribution
permission for the Hillside patch before vendoring. The class keeps the native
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
