# Academic Type 1 and PDF accessibility

The isolated Academic probe satisfies the existing Type 1 check and passes the explicit PDF/UA-2 profile in both tested veraPDF versions. The Academic build uses current pdfLaTeX. The illustrated Author can retain its previously verified LuaLaTeX direction. These proofs share the reviewed manuscript and BibTeX source. The original PR head is still 3f647ad.

## Root causes and controlled results

| Original veraPDF rule | Located failure | Evidence and correction |
| --- | --- | --- |
| ISO 14289-2 §8.2.2 test 1 | PDF p. 1, page object 21, stream 98, content items 22 and 32. Neither stroked footnote separator was marked as an artifact. | Mark only the two drawn rules as layout artifacts at the source. Correspondence and rights still carry their own text tags. The rule-only control removed both failures. |
| ISO 14289-2 §8.4.5.5.1 test 2 and §8.4.5.6 test 1 | PDF p. 3, page object 239, stream 350, TJ operator 1467, font object 355. Character code 52 in the number 2.1.4 maps to /four in LinBiolinumTI. veraPDF reports missing glyph and a 0 versus 444 width. | The embedded glyph is present. Both the original and embedded Type 1 charstrings call subroutine 1114, which executes hsbw using the glyph's 0/444 operands. The rule-only control reproduced both diagnostics in stable and development veraPDF. Independently interpreting the glyph produced advance 444 and a drawable outline. A lossless font preparation control inlined that subroutine, passed, and gave identical page rasters. The review probe uses the original fonts and sets only third-level heading numerals upright via the heading instance interface. Titles remain italic. |

| Experiment | Result |
| --- | --- |
| Initial current pdfLaTeX control, PDF/UA-2 | Three failed rules, four checks, and 12 first-page nested MCID warnings. Ten Type 1 font entries, all embedded and Unicode-mapped. |
| Source-level layout artifacts only | Two font rules still fail on stable 1.30.4 and development 1.31.253. |
| Layout artifacts and upright heading numerals | Zero failed rules/checks in both. First-page nested MCID warnings still present. |
| Prevent an extra paragraph from enclosing the already-tagged title box | Zero rules/checks failed, and the nested MCID warnings disappear. |
| Final source-level title, named Abstract section and proceedings-rights Aside | PDF/UA-2 passes 1.30.4 and 1.31.253 with zero failed rules/checks and no validator warnings. Same page rasters as the upright-numeral control. Ten embedded Type 1 entries, all Unicode-mapped. |
| Same final source, PDF 1.7 and explicit PDF/UA-1 profile | Passes stable 1.30.4 with zero failed rules/checks and no validator warnings. Title and Aside map to the legacy P and Note roles. Ten embedded Type 1 entries, all Unicode-mapped. |

No PDF post-processing or validator exception is used. The font preparation control is diagnostic only. The output with upright numbers avoids maintaining or redistributing font changes. It uses the same native single-column class and preserves the original manuscript. All three structure-only changes after the upright-numeral control are raster-identical to that control.

## Evidence from the review PDF

- All 20 pages are US Letter. The unchanged repository font/format and proceedings checks pass. Embedding is 10/10 Type 1 with 10/10 Unicode maps and no Type 3. Both the Info and XMP CCS subjects are readable, and the XMP retains Michael Basil, DOI 10.64346/PLoP2026p05, ISBN 978-1-941652-24-4 and the approved rights. The printed first page retains affiliation, clickable correspondence, ACM reference format, venue and dates, and the Hillside notice.
- The sorted, normalized manuscript matches the preserved draft at 49,240 characters. All 10 external URI targets, 17 bookmarks and six keyed citation links were retained. Academic still reads acknowledgements, bibliography and Leadership Lenses in sequence. The current build reflows some lines and moves the beginning of Acknowledgements to the end of p. 13. The appendix opens on p. 14. I reviewed the first page and pages 2–3 and 13–15 in comparison with the current Type 1 control and the draft.
- The 40 link annotations have structure parents, and the 21 internal annotations have explicit structure destinations. Link-bearing pages use structure tab order. A top-level content-stream scan counted 15,877 real-text operations, 477 artifact-text operations and two artifact strokes, with zero unmarked paint, nested sequences or unmatched markers. The first page has a Title, a named Abstract section and a rights Aside. In PDF.js 6.5.438 I traced the title, author and correspondence, abstract, CCS/keywords, citation, rights and introduction in order, plus representative citation, back-matter and appendix pages.
- Academic Content and Rendering Integrity passed locally. The Paper suite passed 106 tests with one Author-only skip. Link Integrity found zero internal defects or likely broken destinations. The pending DOI and two YouTube URLs received the existing advisories. The 12 required hosted PR checks remain green at 3f647ad. The independent experimental preview has its own run and never replaces those checks.

## Alignment

Recommend PDF/UA-2 for both editions. Keep modern pdfLaTeX with the original embedded Type 1 fonts for Academic and LuaLaTeX for Author. The PDF/UA-1 Academic file is a demonstrated fallback if reader interoperability requires it. Preserve Issue #85 AC3 and the existing font assertion. Keep the verified Hillside patch and the working proceedings settings. A later implementation should pin the toolchain, isolate and version-test the hooks on ACM title-box assembly, abstract and footnote commands, and test the generated artifacts in the production path. The prior successful Author probe, its draft illustration descriptions and its folio-boundary finding remain available.

Review the new numeral styling and minor reflow before settling the production layout. Live screen-reader and keyboard sign-off remain open. The upload's structure and tab-order metadata are verified. The managed Chromium local-file policy blocked a built-in viewer check, so the reader evidence here is the independently inspected PDF.js structure/text model. Confirm behavior on a real keyboard and assistive setup in the agreed readers before declaring full accessibility. No alignment decision, replacement issue, or production change is implied by this experiment.
