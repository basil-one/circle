Refs #85.

Candidate `3f647ad` implements the [scholarly-source integrity review](https://github.com/basil-one/circle/pull/86#issuecomment-7502561806).

## Review PDFs

[Author PDF, 49 pages](https://raw.githubusercontent.com/basil-one/circle/bc901c7020e886daa98d2453710af031b92bac77/scholarship/circle3-paper-author.pdf) · [Academic PDF, 20 pages](https://raw.githubusercontent.com/basil-one/circle/bc901c7020e886daa98d2453710af031b92bac77/scholarship/circle3-paper-academic.pdf) · [References before and after](https://raw.githubusercontent.com/basil-one/circle/bc901c7020e886daa98d2453710af031b92bac77/scholarship/references-before-after.png) · [Author TOC](https://raw.githubusercontent.com/basil-one/circle/bc901c7020e886daa98d2453710af031b92bac77/scholarship/author-toc.png) · [Academic first page](https://raw.githubusercontent.com/basil-one/circle/bc901c7020e886daa98d2453710af031b92bac77/scholarship/academic-first-page.png)

## Source and structure audit

| Area | Result and evidence |
| --- | --- |
| Citations and references | One BibTeX file and stable keys at the six points of citation replace URL matching and hand-numbered lists. Both editions use native Natbib citations and the pinned upstream ACM Reference Format style. In each PDF, three [1] links resolve to Manns and Rising, one [2] to Snowden and Boone, and two [3] to Whitelaw. All three reference records retain their original bibliographic meaning and numbering. |
| Publication metadata | The shared configuration supplies author, email, language and keywords. The proceedings block centralizes the approved affiliation, CCS ID and label, event, year, ISBN and DOI. Academic uses native ACM author, abstract, CCS and citation metadata, with matching CCS XML in the LaTeX source. Its XMP contains Michael Basil, Hillside ISBN `978-1-941652-24-4` and DOI `10.64346/PLoP2026p05`. The Author PDF now has title, author and keywords in its document information. |
| Semantic structure | Academic uses native sections, appendix, description lists and the `acks` environment. Both PDFs place Acknowledgements and References after Conclusion and before the Leadership Lenses. The Author TOC links both entries to separate headings on p. 32. An output regression test checks their destinations. |
| Retained exceptions | The checksum-verified external Hillside patch remains, with its redistribution TODO. The one internal Academic running-header switch is still needed to suppress journal furniture. ACM's `authornote` gives the visible Academic contact while the native byline renders “Self, USA.” Local break guards keep exercises and headings together. Author keeps its illustrated composition and custom linked TOC. PDF-only Markdown citation comments leave the website presentation intact, and inline LaTeX keeps raw keys out of bookmarks. Both templates use Natbib's public heading hook to retain distinct named References destinations. |
| PDF accessibility | Both PDFs declare English and have searchable text, working destinations and bookmarks (125 Author, 17 Academic). Neither contains a PDF structure tree. The documented tagging option failed on the pinned TeX installation. Full ACM tagging would require evaluating the LuaLaTeX font path. Author illustrations lack PDF alternative text. PDF/UA and assistive reading order remain unverified. |

[Build notes and exceptions](https://github.com/basil-one/circle/blob/3f647ad8fffc74502519a56940f147c4adc80a5d/scripts/README.md#scholarly-sources-and-pdf-structure)

## Verification

- Compared both PDFs with the approved prior candidate. The normalized manuscript, back matter, and appendix text match in continuous extraction order, as do all 11 Author and 10 Academic external link targets and all 12 Author illustrations. The five edited site pages produce the same HTML after stripping the invisible citation comments.
- Reviewed Academic pp. 1–3, 5–10 and 12–16, and Author pp. 1–3, 12–14, 18–20, 26–28, 31–33, 35–37 and 40–42. The Academic first page retains the clickable correspondence address, native publisher citation, full PLoP proceedings notice and rights. Both editions remain US Letter with embedded fonts. All nine Academic font entries are Type 1.
- Local Paper suite passed 107 tests against Author and 106 against Academic, with the Author-only pagination test skipped in the Academic run. Local Content and Rendering Integrity passed for both editions, along with three Coherence and eight required-check and publication contract tests, 31 local Pulse tests, seven site route and rendering summary tests, and 17 release contract tests. Link Integrity reported zero internal defects or likely broken destinations. Local advisories cover the pending DOI registration and two YouTube URLs the workspace proxy could not verify.
- All **12 required hosted Quality Gate checks passed** for `3f647ad`. The earlier Coherence and Paper Build fixture failures were corrected and both checks passed on the final run, including configuration tests before installing build tools. GitHub Actions uploaded both PDFs. The workspace could not download the hosted ZIP (HTTP 403), so the visual and structural findings above refer to the rebuilt review PDFs, whose download bytes were verified. [Quality Gate](https://github.com/basil-one/circle/pull/86/checks) · [Hosted build artifact](https://github.com/basil-one/circle/actions/runs/48049747328/artifacts/16161393688)

## First-release sequence

1. This candidate keeps the public Paper download pinned to the published v0.3.4 PDF. Site Link Integrity checks that live URL.
2. After approval and merge, confirm the live Paper page uses the pinned link before authorizing Release Publish. The changelog-only release PR uses the ordinary Quality Gate. The first release contains all four canonical edition assets.
3. Once that release is public, use a small website PR to add the two edition downloads and the Academic draft label. Verify both destinations and their rendering before closing Issue #85.

## Issue #85 acceptance evidence

| Criteria | Verification |
| --- | --- |
| AC1–AC2 | Shared manuscript, acknowledgements, linked citations and references verified against the prior candidate. Author CC BY-SA 4.0 notice and Academic retained rights are visible. |
| AC3 | Native `acmlarge` with embedded Type 1 fonts and the verified Hillside patch. First-page evidence shows CCS, the publisher citation, venue and dates, 2027 citation year, ISBN and DOI. |
| AC4–AC5 | Release tests cover four canonical filenames, matching bytes within each edition, and recovery of a partial draft release. |
| AC6–AC7 | See current Quality Gate status above. The earlier read-only [Quality Pulse](https://github.com/basil-one/circle/actions/runs/47882329139) covered the two-edition release transition. |
| AC8–AC9 | Release documentation and the Unreleased changelog describe the staged download change. The public download still points to v0.3.4. |
| AC10 | Both PDFs are available above, with the bibliography comparison, Academic first page and Author TOC. |

Draft candidate for editorial approval.

