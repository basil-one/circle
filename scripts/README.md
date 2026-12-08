# Circle3 paper builds and releases

Both editions use the same approved manuscript and BibTeX bibliography. The illustrated
Author edition uses the existing XeLaTeX template and Noto fonts. The text-focused Academic
edition uses pdfLaTeX and the native single-column `acmlarge` format from modern ACM `acmart`.

## Prerequisites and local build

On Debian/Ubuntu, install the dependencies and build both editions from the repository root.

```sh
bash scripts/build-paper-pdf.sh --install-deps
```

With Pandoc, Latexmk, TeX Live (including BibTeX, XeLaTeX, pdfLaTeX, Libertine, NewTX,
Inconsolata, and Kastrup), Noto Sans/Serif, and Poppler already installed, run
`bash scripts/build-paper-pdf.sh`. On macOS use Pandoc, MacTeX, Noto fonts, and Poppler.

The Academic build generates the class from the [vendored acmart 2.22 sources](paper/third_party/acmart/README.md)
and verifies the source and class hashes. It downloads the organizer's
[Hillside DOI patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing)
and verifies its pinned SHA-256 before use. TODO: confirm permission to redistribute the
Hillside patch before any future vendoring.

The supplied 2014–2016 PLoP template produced 630 × 810 pt pages in [PR #84](https://github.com/basil-one/circle/pull/84).
Its legacy class lacks the title hook used by the 2026 Hillside patch. The maintained
`acmart` class with `acmlarge` accepts that patch and produces the intended US Letter
layout with embedded Type 1 fonts.
[SugarLoaf PLoP 2022](https://www.plopcon.org/pastplops/2022/index.php?nav=sl-ploppaperscfp)
linked to ACM's modern single-column template, providing PLoP-family precedent for the approach.

The Academic template keeps one necessary internal adjustment: `acmlarge` leaves a
journal footer enabled even when `\acmConference` supplies conference metadata, so the
build selects the native proceedings headers and folios. Controlled tests in PR #86
showed the journal footer returning without this switch. The citation publisher remains
the unmodified ACM default, consistent with published PLoP examples; Hillside's
prescribed ISBN, DOI, and retained-rights notice stay unchanged. The ACM affiliation
uses `Self`, Chicago, Illinois, USA, without asserting an institutional employer.
The build checks the proceedings metadata, US Letter paper size, and Type 1 fonts.

The two outputs are `assets/pdfs/circle3-paper-author.pdf` and
`assets/pdfs/circle3-paper-academic.pdf`. To build just one locally, run
`python3 scripts/build-pdf.py scripts/plop.paper.config.yaml --edition author` or
use `--edition academic`. Intermediate Markdown is written to the system temporary
directory as `plop.paper.config.EDITION.debug-intermediate.md`. To export Pasture submission
5, copy the Academic PDF to `5-basil.pdf`. Keep that submission name out of the release.

## Preview and verification

See the [quality capability inventory](../.github/QUALITY.md#capabilities-in-operation).

[Paper: Build Integrity](../.github/workflows/paper-build-integrity.yml) and
[Paper: Preview](../.github/workflows/paper-preview.yml) upload both PDFs in the
`circle3-paper-preview` artifact. Build Integrity runs in the Quality Gate and Quality Pulse.
Content, Link, and Rendering Integrity independently build both editions and report each
edition's findings. Open both PDFs for visual review, including the rights notices, page
breaks, all three Leadership Lenses, and the Academic proceedings details.

## Reviewed release and recovery

Follow the [release conventions](../.github/CONVENTIONS.md#changelog-and-releases).
For an authorized version, use [Release Publish](../.github/workflows/release-publish.yml)
and review its changelog-only PR through the Quality Gate. The workflow builds from the
approved revision and publishes the four assets together.

| Edition | Reader download | Versioned download | Rights |
| --- | --- | --- | --- |
| Author | `circle3-paper-author.pdf` | `circle3-paper-author-vX.Y.Z.pdf` | CC BY-SA 4.0 for original content |
| Academic | `circle3-paper-academic.pdf` | `circle3-paper-academic-vX.Y.Z.pdf` | Proceedings rights retained |

Stable and versioned files must be byte-identical within each edition.

### Reader links and first cutover

After the first two-edition release, the Paper page should offer
[Author edition — illustrated](https://github.com/basil-one/circle/releases/latest/download/circle3-paper-author.pdf)
and [Academic edition — proceedings format](https://github.com/basil-one/circle/releases/latest/download/circle3-paper-academic.pdf).
Mark the Academic edition as a draft until proceedings publication.

For the one-time cutover, follow [Issue #85](https://github.com/basil-one/circle/issues/85):
keep the existing v0.3.4 download pinned until both new assets are published,
then activate and verify the two reader links in a separate website PR.
Verify the live links and rendering before closing the issue.
After proceedings publication, remove the draft label and set
`proceedings.doi_registration_pending` to `false`.

### Recover an interrupted release

Rerun Release Publish with the same version to resume an interrupted draft. For each
edition, if either verified asset survives, use those exact bytes to complete the pair.
If an edition has no surviving asset, rebuild from the approved revision and use the
fresh PDF for that edition. Release Publish checks each pair and the draft identity before
making the release public. Conflicting draft evidence requires human review.

Use [Paper: Publication Integrity](../.github/workflows/paper-publication-integrity.yml)
or Quality Pulse to verify release identity, the stable and versioned public downloads,
and pairwise parity. The validator can still verify the legacy release while the first
two-edition release is pending. A defect in a published release requires a human repair decision.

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

Shared title, author, email, language, and keywords come from `metadata`.
`proceedings` supplies the approved Academic affiliation, CCS, event, year, ISBN, and
DOI. The abstract and acknowledgements remain shared Markdown. The Academic build
uses native `acmart` title, affiliation, correspondence, abstract, CCS, and `acks`
commands and emits the matching `CCSXML` in the LaTeX source. ACM/HyperXMP supplies
Academic XMP, including the DOI and ISBN from the checksum-verified Hillside
patch. The Author template supplies title, author, and keywords with Hyperref in
its PDF document information. Both PDFs declare their language in the catalog.

The Academic template uses native sections, an appendix, and lists. It translates
standalone exercise labels into ACM description lists. Local page-break guards keep
lens openings and prompt choices together. The template keeps the proceedings
running-header switch described above. The Author template keeps its illustrated
section covers, abstract and rights page, and linked TOC for its distinct layout.

Both PDFs have searchable text, bookmarks, and link destinations. The verified
PDFs lack a structure tree. The current TeX installation rejects the modern
`DocumentMetadata` tagging key in a test build, and ACM's documented full-tagging
path uses LuaLaTeX with a different font path from the verified pdfLaTeX Type 1
build. The Author illustrations have no PDF alternative text. These builds do not
claim PDF/UA conformance or a validated assistive-technology reading order.
