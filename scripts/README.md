# Circle3 paper builds and releases

Both editions use the same approved manuscript and citation configuration. The illustrated
Author edition uses the existing XeLaTeX template and Noto fonts. The text-focused Academic
edition uses pdfLaTeX and the native single-column `acmlarge` format from modern ACM `acmart`.

## Prerequisites and local build

On Debian/Ubuntu, install the dependencies and build both editions from the repository root.

```sh
bash scripts/build-paper-pdf.sh --install-deps
```

With Pandoc, TeX Live (including XeLaTeX, pdfLaTeX, Libertine, NewTX, Inconsolata, and
Kastrup), Noto Sans/Serif, and Poppler already installed, run `bash scripts/build-paper-pdf.sh`.
On macOS use Pandoc, MacTeX, Noto fonts, and Poppler.

The Academic build generates the class from the [vendored acmart 2.22 sources](paper/third_party/acmart/README.md)
and verifies the source and class hashes. It downloads the organizer's
[Hillside DOI patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing)
and verifies its pinned SHA-256 before use. TODO: confirm permission to redistribute the
Hillside patch before any future vendoring.
[SugarLoaf PLoP 2022](https://www.plopcon.org/pastplops/2022/index.php?nav=sl-ploppaperscfp)
provides the single-column ACM precedent. The build checks proceedings metadata,
US Letter page size, and embedded Type 1 fonts.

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

### First two-edition release and Paper page cutover

The single `/paper/` download targets the published v0.3.4 PDF by tag so it remains
available after the first two-edition release becomes latest. Before authorizing
that release, verify that the live Paper page uses the pinned link. Release
Publish can then run through its normal Quality Gate on the changelog-only PR.

After the first authorized two-edition release is public, use a website PR to
replace the single download with the stable GitHub Release URLs listed above.
Use **Author edition — illustrated** and **Academic edition — proceedings format**
as the link labels. Indicate the Academic edition is a draft until proceedings
publication. Verify both destinations with Site Link Integrity and verify the
rendered links with Site Rendering Integrity before closing Issue #85.
When the proceedings are published, remove the draft label and the prepublication
DOI advisory in the Paper Link auditor.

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
- `metadata`: `title`, `author`, `date`, `url`, `email`, `keywords`
- `framing`: cover/abstract/TOC labels + cover images + `abstract_file` and optional `copyright_notice`
- `body`: `introduction_file` + `back_matter_file` (+ labels/anchors/include flags)
- `sections`: ordered pattern sections with `intro_image` and `patterns[]` entries
- `conclusion`: final page (image + main text file + CTA)
- `citations` (optional): PDF-only in-text citation markers appended after a matched link `url` or literal `text` in pattern/lens bodies (see below)

Inline markdown in YAML is not supported; use `*_file` keys.

### In-text citation markers (`citations`)

`_moves/*.md` and `_lenses/*.md` are shared between the website and the PDF, so
they should stay free of paper-specific citation formatting. To satisfy academic
citation requirements in the PDF only, add rules under top-level `citations` in
`plop.paper.config.yaml`:

```yaml
citations:
  - url: https://fearlesschangepatterns.com   # matches a markdown link target
    annotation: "[3]"                          # appended right after the match; must match the numbered References entry
  - text: "**affect labeling**"                # or match literal text instead
    annotation: "[2]"
    first_only: true                           # only annotate the first occurrence
```

Each rule matches either `url` (a link target, trailing slash-insensitive) or
`text` (literal, matched as-is — include markdown emphasis like `**...**` if
needed), and appends `annotation` immediately after the match. `first_only`
(default `false`) limits annotation to the first match only. Annotations use
ACM-style bracketed numeric citations (e.g. `[3]`) matching the numbered
References list. Keep this list in sync with `content/plop.paper.back-matter.md`,
including citation numbers if the reference order changes.
