# PLoP 2025 proceedings: what publication-quality PDFs look like, and what that means for Circle3

Findings for [basil-one/circle#88](https://github.com/basil-one/circle/issues/88), which supports #85 and #86. This is read-only research. Nothing here changes production code, workflows, the manuscript, a release, repository settings or PR #86. It stops for human/Lumen review.

- **Corpus state:** the official proceedings as served by `plopcon.org` on 2026-12-09.
- **Notation:** **[O]** observation (tool output or a direct reading), **[I]** inference, **[R]** recommendation. `P<n>` means paper number `n` in the official index (file `papers/<nn>-<stem>.pdf`). "IRW" means an Imagination Run Wild report. "UA-1" and "UA-2" are the veraPDF profiles `ua1` and `ua2`.
- **Third-party material:** no PDFs are redistributed. Author, editor and group-leader names and e-mail addresses are deliberately omitted everywhere; papers are identified by number, official title and official URL.

> **Correction.** Earlier provisional comments on this issue (comment 7549462130) and on PR #89 (comment 7549464392) said the official PDFs "could not be inspected". That was wrong. The sandbox shell, `curl` and the fetch tool cannot resolve `plopcon.org`, but the Playwright browser tool can. All 32 official PDFs (31 papers plus the proceedings front matter) were fetched through the browser, moved into the sandbox as base64 and re-hashed; 32 of 32 SHA-256 values equal the browser-side values. This report and its issue comments replace the earlier text.

**Contents**

- [1. Summary](#1-summary)
- [2. Corpus inventory and retrieval ledger](#2-corpus-inventory-and-retrieval-ledger)
- [3. Method, tools and evidence rules](#3-method-tools-and-evidence-rules)
- [4. One row per paper](#4-one-row-per-paper)
- [5. Per-paper detail tables](#5-per-paper-detail-tables)
- [6. Counts, with denominators](#6-counts-with-denominators)
- [7. Strongest exemplars by quality dimension](#7-strongest-exemplars-by-quality-dimension)
- [8. Comparison with the Circle3 Academic candidate](#8-comparison-with-the-circle3-academic-candidate)
- [9. Implications for Circle3's quality standard and definition of done](#9-implications-for-circle3s-quality-standard-and-definition-of-done)
- [10. Reproduction, restrictions and limitations](#10-reproduction-restrictions-and-limitations)
- [Appendix A. Failed veraPDF rule IDs per paper](#appendix-a-failed-verapdf-rule-ids-per-paper)
- [Appendix B. Rule dictionaries](#appendix-b-rule-dictionaries)
- [Appendix C. Creator and Producer, verbatim](#appendix-c-creator-and-producer-verbatim)
- [Appendix D. Scratch scripts used](#appendix-d-scratch-scripts-used)

## 1. Summary

**Denominators.** 31 official PDFs were retrieved and inspected: 25 Writers' Workshop papers (five working groups) plus 6 IRW reports, 423 pages and 84,004,241 bytes in total, all HTTP 200, no retrieval failures. The index also lists 11 IRW session entries that have no document; they were not audited. The proceedings front matter (a separate 9-page PDF) was audited separately and is not in the 31. [O]

**What the corpus shows** (details and denominators in §6). [O]

- **Production:** LaTeX 14 (pdfTeX 10, MiKTeX-pdfTeX 2, LuaHBTeX 2), Word 9, macOS Quartz 7, Google Docs 1.
- **Template family:** acmart single-column 4, acmart two-column 6, LaTeX hyperref-only 4, Word-style 15, custom/unknown 2. Source-level confirmation: **0 of 31**. Ten LaTeX files declare acmart plus a version in their Creator string (declared, "D"); 19 are plausible ("P") from engine, fonts, geometry and furniture; 2 are unknown ("U").
- **Fonts:** 371 font objects, **0 Type 3**, 1 non-embedded font (P43). Twelve papers, all LaTeX, use only Type 1 fonts; nine of them are also fully embedded, fully Unicode-mapped and extract cleanly. Fifteen papers contain fonts with no ToUnicode map (103 objects).
- **PDF version and tagging:** versions 1.3 to 1.7, **none is PDF 2.0**. Tagged: 12 of 31 (Word 9/9, Quartz 2/7, Google Docs 1/1, **LaTeX 0/14**). No file declares `pdfuaid:part`.
- **Validation:** with veraPDF 1.30.4, **0 of 31 pass PDF/UA-1 and 0 of 31 pass PDF/UA-2**. All 31 fail UA-2 §6.1-1 (file version must be 2.0), and none fails only that rule.
- **Furniture:** the permission notice and the Hillside ISBN `978-1-941652-22-0` are printed on page 1 of 31/31 papers; the printed DOI matches the expected `…/PLoP2025p<nn>` form in 27/31; an ACM Reference Format line appears in 30/31, with year 2025 in 16 papers and 2026 in 13; the copyright year is 2026 in 30/31.
- **Navigation:** bookmarks in 16/31, named destinations in 15/31, links in 28/31 (1,486 links); **no link in any paper has `/Contents`**.

**Strongest exemplars** (§7). [I]

- Native single-column scholarly presentation with Type 1 fonts, Unicode, navigation and metadata: **P16** (pp. 1 and 4), with **P13** as a second single-column acmart (but avoid its journal-style footer and `&amp;` metadata defect).
- Legacy LaTeX without acmart, Type 1 only and clean extraction: **P25** and **P33**.
- Bookmarks, destinations and links: **P28** and **P22**.
- Tagging by design, as an illustration only: the Word papers **P04**, **P38** and **P39**. All three still fail both validators.
- **No 2025 paper is a model for tagged LaTeX, PDF 2.0 or UA-2.** The corpus gives no calibration for the tagging and PDF/UA-2 goals, so those goals cannot be justified or relaxed by 2025 practice.

**Circle3 comparison** (§8). [O] The Academic prototype built at source commit `0efef64` is PDF 2.0, uses 10 Type 1 fonts (all embedded, all Unicode-mapped, no Type 3), is tagged (2,074 structure elements, 127 headings, no skips), has the same single-column geometry as P16, and passes veraPDF UA-2 (0 failed rules, exit status 0; the hosted run on the same bytes reports the same rule and check counts) while failing UA-1 (5 rules, 93 checks). The PR #86 head is now `609b424`; **no PDF evidence exists for it and it was not built here**, so these results describe the earlier snapshot only.

**Main implications** (§9). [R] Keep the Type 1 / no Type 3 requirement and define "Type 1" operationally (CID-keyed Type 0C output exists in 2025). Keep recording validator version, profile and rule IDs (the hosted evidence already does). Decide whether to add checks for Formula alternative text, Info/XMP title agreement, figure alternative text where figures exist, and text-less pages. Keep manual accessibility sign-off separate and open. Confirm the 2026 front-matter strings (year, ISBN, DOI, venue) against official PLoP 2026 sources. Treat 2025 as a list of defects to avoid (journal-style footers and `Vol./No./Article` placeholders, literal `&amp;`, inconsistent DOI and ISBN labels), not as a bar. There are also good reasons to change nothing yet (§9.4).

## 2. Corpus inventory and retrieval ledger

**Source.** Official index: <https://plopcon.org/proceedings/plop/2025/index.html> (32nd PLoP, 12–15 October 2025, Skamania Lodge; Hillside ISBN `978-1-941652-22-0`; proceedings DOI <https://doi.org/10.64346/PLoP2025>; ACM DL <https://dl.acm.org/doi/proceedings/10.5555/3849627>). As served on 2026-12-09 the index had `Last-Modified: Mon, 05 Oct 2026 19:18:45 GMT`, 28,854 bytes, SHA-256 `0fa8a023206e5559e680132ff02bfb8059ba9e120287e829d07b3da2c4518a7d`. The index itself carries no PDF links; each paper's page links `papers/<stem>.pdf`, and every PDF URL has the form `https://plopcon.org/proceedings/plop/2025/papers/<stem>.pdf`. [O]

### 2.1 Reconciliation of index entries to retrieved PDFs [O]

| Index section | Entries | PDFs retrieved and inspected | Retrieval failures |
|---|---|---|---|
| Writers' Workshop group: Wahkeena Falls | 6 | 6 | 0 |
| Writers' Workshop group: Wahclella Falls | 5 | 5 | 0 |
| Writers' Workshop group: Multnomah Falls | 5 | 5 | 0 |
| Writers' Workshop group: Elowah Falls | 5 | 5 | 0 |
| Writers' Workshop group: Metlako Falls | 4 | 4 | 0 |
| **Writers' Workshop total** | **25** | **25** | **0** |
| Imagination Run Wild (IRW) reports | 6 | 6 | 0 |
| **Papers in scope** | **31** | **31** | **0** |
| IRW sessions (description-only entries) | 11 | not applicable: no document is linked | n/a |
| Proceedings front matter (separate PDF) | 1 | 1, audited separately (§2.3) | 0 |

All 32 PDF requests returned HTTP 200 with `Content-Type: application/pdf`. Totals for the 31 papers: 423 pages (3 to 30 per paper) and 84,004,241 bytes. `Last-Modified` dates fall between 11 April 2026 and 5 September 2026, that is after the conference; the files inspected are the post-conference versions. [O]

### 2.2 Inventory in index order, with retrieval ledger [O]

IRW reports are listed under the group name "Imagination Run Wild Reports". Titles are copied from the official index. "Pages" is the page count of the PDF.

| # | Group | Title (as listed in the official index) | PDF | HTTP | Bytes | Pages | Last-Modified (UTC) |
|---|---|---|---|---|---|---|---|
| 11 | Wahkeena Falls | Detecting Machine Learning Design Patterns from Code with Machine Learning Based Approach | `11-pan.pdf` | 200 | 322,346 | 10 | Sat, 11 Apr 2026 05:44:30 |
| 4 | Wahkeena Falls | Architecting Machine Learning and AI Systems: A Design Pattern Roadmap for Pre-Training and Model Selection | `04-reid.pdf` | 200 | 1,026,471 | 25 | Sat, 11 Apr 2026 05:32:50 |
| 6 | Wahkeena Falls | A Conversational Privacy Pattern Catalog | `06-leschanowsky.pdf` | 200 | 533,137 | 11 | Sat, 11 Apr 2026 05:36:20 |
| 7 | Wahkeena Falls | GenAI Content Management Patterns | `07-brown.pdf` | 200 | 1,164,373 | 30 | Fri, 03 Jul 2026 19:25:08 |
| 23 | Wahkeena Falls | The Multi-Persona Integration Pattern: Comparing Large Language Models Applied to Medical Advice | `23-schreiber.pdf` | 200 | 237,682 | 26 | Sat, 11 Apr 2026 05:51:16 |
| 2 | Wahkeena Falls | A Pattern Language for Knowledge Engineering with Large Language Models | `02-xiong.pdf` | 200 | 426,474 | 26 | Sat, 11 Apr 2026 05:24:06 |
| 27 | Wahclella Falls | What Aspects of the Idea of Pattern Languages Do People Value?: The Roots Mining Interview Approach | `27-hikino.pdf` | 200 | 1,748,237 | 10 | Sat, 11 Apr 2026 05:53:58 |
| 14 | Wahclella Falls | Patterns and their Umwelt: How to Make Patterns Come to Life | `14-wirfsbrock.pdf` | 200 | 437,396 | 15 | Sat, 11 Apr 2026 05:47:02 |
| 24 | Wahclella Falls | Patterns for a New Generation: AI and Agents | `24-corneli.pdf` | 200 | 414,477 | 15 | Sat, 11 Apr 2026 05:52:00 |
| 26 | Wahclella Falls | Towards Free and Libre Learning Objects, an E-Learning Pattern Language | `26-danoff.pdf` | 200 | 892,939 | 11 | Sat, 11 Apr 2026 05:53:22 |
| 28 | Wahclella Falls | Making Commissioned Work More Alive with Patterns | `28-vranic.pdf` | 200 | 1,175,782 | 8 | Sat, 11 Apr 2026 05:54:22 |
| 16 | Multnomah Falls | Mixing Educational Value and Entertainment Games through Patterns | `16-vranic.pdf` | 200 | 7,730,209 | 9 | Sun, 07 Jun 2026 18:09:09 |
| 20 | Multnomah Falls | Balancing Ethics and Crisis: Patterns for Media Companies | `20-tedeschi.pdf` | 200 | 394,723 | 16 | Sat, 11 Apr 2026 05:49:14 |
| 10 | Multnomah Falls | What and How Do Landscape Ecologists Observe?: Describing Professional Perspectives in the Form of Pattern Language | `10-nagai.pdf` | 200 | 598,019 | 8 | Sat, 11 Apr 2026 05:43:30 |
| 9 | Multnomah Falls | Animating Pattern Languages to Repair the World: Revisiting and Revising New Seeds for Social Change | `09-schuler.pdf` | 200 | 1,484,089 | 13 | Sat, 11 Apr 2026 05:43:00 |
| 17 | Multnomah Falls | Local Pattern Language: A Distinct Type of Pattern Language for Articulating the Essence of Practice within a Bounded Case | `17-iba.pdf` | 200 | 1,477,531 | 16 | Sat, 11 Apr 2026 05:48:48 |
| 38 | Elowah Falls | A Brief Review of Mathematical Design Patterns | `38-reid.pdf` | 200 | 581,705 | 15 | Sat, 11 Apr 2026 05:56:02 |
| 13 | Elowah Falls | WebTA: A Pattern-Driven Code Critiquer | `13-ureel.pdf` | 200 | 1,011,567 | 19 | Sat, 11 Apr 2026 05:45:54 |
| 33 | Elowah Falls | A Pedagogical Pattern-Based Approach to Effective Online Teaching of Software Engineering and Model Driven Engineering | `33-salah.pdf` | 200 | 104,977 | 9 | Sat, 11 Apr 2026 05:55:16 |
| 39 | Elowah Falls | Discovering Design Patterns in Mathematics | `39-reid.pdf` | 200 | 664,054 | 22 | Sat, 11 Apr 2026 05:56:28 |
| 21 | Elowah Falls | Proto-patterns for Data Preparation and Assaying | `21-sale.pdf` | 200 | 293,571 | 7 | Sat, 11 Apr 2026 05:49:36 |
| 12 | Metlako Falls | Don’t get burned! Cool down your hot wallet with the Shared-custody with Self pattern | `12-gindre.pdf` | 200 | 611,229 | 9 | Sat, 11 Apr 2026 05:45:14 |
| 15 | Metlako Falls | Flow Focused Testing Strategies: Working Towards a Pattern Language Alternative to the Test Pyramid | `15-evard.pdf` | 200 | 710,625 | 15 | Sat, 11 Apr 2026 05:47:46 |
| 25 | Metlako Falls | A Legacy System Modernization at The New York Times: Systems Approach | `25-arora.pdf` | 200 | 1,509,278 | 19 | Sat, 11 Apr 2026 05:52:32 |
| 22 | Metlako Falls | Assessing User Interface Design by Alexander’s Approach to Building Architecture | `22-vranic.pdf` | 200 | 16,056,265 | 19 | Wed, 27 May 2026 04:44:16 |
| 44 | Imagination Run Wild Reports | Interoperable Card Games and Combiner Transformers | `44-ayloo.pdf` | 200 | 5,856,302 | 9 | Sun, 19 Apr 2026 06:54:06 |
| 43 | Imagination Run Wild Reports | The Best of Both Worlds: In Pursuit of a Cost-effective and Rigorous Pattern Language Generation Paradigm | `43-lyman.pdf` | 200 | 584,233 | 7 | Sun, 19 Apr 2026 08:56:50 |
| 47 | Imagination Run Wild Reports | Pattern Languages Will Save the World! (Or at least substantially contribute) | `47-schuler.pdf` | 200 | 238,543 | 7 | Sun, 19 Apr 2026 09:03:52 |
| 36 | Imagination Run Wild Reports | Making Stories: Conflicts, Patterns, and Techniques | `36-vranic.pdf` | 200 | 20,006,428 | 6 | Sat, 05 Sep 2026 19:21:52 |
| 29 | Imagination Run Wild Reports | Creating User Interfaces with Alexander’s Fundamental Properties | `29-vranic.pdf` | 200 | 13,455,375 | 3 | Sun, 07 Jun 2026 18:09:42 |
| 45 | Imagination Run Wild Reports | Roots Mining Workshop for Unveiling Fascination with Pattern Languages: Workshop Report at PLoP2025 | `45-hikino.pdf` | 200 | 2,256,204 | 8 | Sun, 19 Apr 2026 09:46:34 |

### 2.3 SHA-256 of the bytes inspected [O]

Each hash equals the browser-side hash computed on the bytes as served; the table also lists the front-matter PDF.

| File | Bytes | SHA-256 (of the bytes inspected; equals the browser-side hash) |
|---|---|---|
| `02-xiong.pdf` | 426,474 | `46cf3701982e9afa3e652def4e8f5b711752634ec88fd13d2b50623726ba7a70` |
| `04-reid.pdf` | 1,026,471 | `9c96963ff2284b9f9fa34b5270c88c36b77376f5d350cfab00b89721da7d64a7` |
| `06-leschanowsky.pdf` | 533,137 | `2f3e5368d425f12858322208b22ac305184073ecdbd5d51740e5789866d0ecc6` |
| `07-brown.pdf` | 1,164,373 | `e29e3e388618f61c743f9296bbf51d3387dd0b3e42531df6c44ff1957364b6af` |
| `09-schuler.pdf` | 1,484,089 | `af7bc8b9b807c8b681a026884619f71edecfa40077a3cb77505ee34e659f2b91` |
| `10-nagai.pdf` | 598,019 | `9b5c9f0f0980acef7cfa21f1e1fba373524ca97e14aeb0ea88075c50d72b3f32` |
| `11-pan.pdf` | 322,346 | `1ea5de1edc773f6a4e603e8be2898366b9c54a223741b9b25ed4abb2b766c5fa` |
| `12-gindre.pdf` | 611,229 | `e6fb670a6efdb51002aa9723e18ca2dfdef21c37e914e6f1d67af0322edaf907` |
| `13-ureel.pdf` | 1,011,567 | `ca562c70fb4143d00ac4fea9fc7281090d04a4d58c0ef2be7992111b1ca89bf4` |
| `14-wirfsbrock.pdf` | 437,396 | `35c5fef6e83031ff0b61d76dbb3fdef23122d057dd76b018f8120ce9788bc5c3` |
| `15-evard.pdf` | 710,625 | `74218d5c1a2dbb294ad665c1c33569e9e19902748a3967bb32cab080cfda164d` |
| `16-vranic.pdf` | 7,730,209 | `7ba3250ac4b055e40ea19a2f2af81394ee77ce24dd6fb3dd8b80d69bdbdf1ca1` |
| `17-iba.pdf` | 1,477,531 | `ffa930675bc72d7df639fab41be0d6f5ffff874acb40116ae125ee153b64022c` |
| `20-tedeschi.pdf` | 394,723 | `3d9f55ba1f0cdc7e32276843971b43fc788ab0fad95288696347f075b142c3cb` |
| `21-sale.pdf` | 293,571 | `6e20a5398a968377f40c58286b8a54737a2fa7f4d164bb031df5719c03f34496` |
| `22-vranic.pdf` | 16,056,265 | `38cb74bca6c3c0b88873a4acb5ab1f9640438fec2eb1f7de7863857541fd2552` |
| `23-schreiber.pdf` | 237,682 | `ae9ff69a24c992ee154a5a4d8c2a5ef98e8982e26e455ac7f9a43d6a0d11a134` |
| `24-corneli.pdf` | 414,477 | `01f8724c3b32e2192c5d163ad78d0b73bf03ef4aa4c022bb0353fc542dd65708` |
| `25-arora.pdf` | 1,509,278 | `3edf2653326e8b5b171ec4f40e4b37f73c4a92a97480d04a46595efc6f4a7746` |
| `26-danoff.pdf` | 892,939 | `e7d9484612d248eb7ad311a5a8f81a4d1c8c253c9cf3db3d8803e1227fe43ae2` |
| `27-hikino.pdf` | 1,748,237 | `625642800b5c2196a70175a9338600f08f72057fd87aab577ddc7d1b652dab7f` |
| `28-vranic.pdf` | 1,175,782 | `db26e72f7a41515666d60d3e52092b297b5fd03f9ad06882b8f45fe2db222445` |
| `29-vranic.pdf` | 13,455,375 | `c7bf80ee3890604d94915c677459f5a80acfe08f02997b66977fb515859def18` |
| `33-salah.pdf` | 104,977 | `a545b59f978073b8e278ab00c152f6f06945372271ad4d8700095282297b05f6` |
| `36-vranic.pdf` | 20,006,428 | `bcaf5ce739c38de4097f250164f1e366f330f2f817d368a62749526536ed135c` |
| `38-reid.pdf` | 581,705 | `8d16dccea95116ba1f2090f1651b3e2f9f8e5d817421a47e683b2f63f3aa449d` |
| `39-reid.pdf` | 664,054 | `9c6d6ab361f087b63d37c25cbba223016007f0f09060e439f1cc6fe4d57a9224` |
| `43-lyman.pdf` | 584,233 | `0bfaa3e5ad8bb4b939e5d0b4ab0f373d2c925d2f57630c4bbcab5a2e2a1124dd` |
| `44-ayloo.pdf` | 5,856,302 | `ff8681381ed9bf5ef18066bc6fc5636b4217359bc796264ca9c54c4359da32a7` |
| `45-hikino.pdf` | 2,256,204 | `54ae17d14723f9458c5ba321dc4e6eb25f83df4557aba6f41735482f7b6ea01e` |
| `47-schuler.pdf` | 238,543 | `9f413259b21b2b940b139d99504de13890b58c8f6da83e38ec2e586b996bf0cb` |
| `PLoP2025ProceedingsFrontmatter.pdf` | 531,409 | `7b6492e2799576842eb4312dc56cf368c4aa3ad29d893bddee93ee20efd514a8` |

### 2.4 Proceedings front matter (audited separately) [O]

`https://plopcon.org/proceedings/plop/2025/PLoP2025ProceedingsFrontmatter.pdf`: 531,409 bytes, `Last-Modified: Thu, 10 Sep 2026 19:33:20 GMT`, 9 pages, PDF 1.5, Creator and Producer "Microsoft® Word 2016", `/Lang en-US`, marked, 189 structure elements (4 H1, 2 Figures without `/Alt`, 2 tables, 6 table-of-contents items), 9 links (5 external, 4 internal), no XMP, no bookmarks. Eight font objects (6 TrueType, 2 CID TrueType); two Times New Roman objects (regular and bold) are not embedded and six of eight objects have no ToUnicode map. veraPDF 1.30.4: UA-1 7 rules / 28 checks failed, UA-2 21 rules / 135 checks failed. The front matter is therefore not a conformance exemplar either.

## 3. Method, tools and evidence rules

### 3.1 Retrieval

`plopcon.org` could not be resolved from the sandbox shell, so `curl` and the fetch tool failed. The Playwright browser (Chromium `HeadlessChrome/158.0.0.0`) could load the index, the per-paper pages and the PDFs. For every URL the browser recorded HTTP status, `Content-Type`, `Content-Length`, `Last-Modified`, byte count, the `%PDF-1.x` header and a SHA-256. The bytes were returned to the sandbox as base64 slices and reassembled by `gen/ingest.py` (Appendix D), which re-hashes the file and compares it with the browser-side hash. Result: 32 of 32 matches (31 papers and the front matter), and `Content-Length` equals the byte count for all 32. No preprints or other substitutes were used. [O]

### 3.2 Tools (pinned versions) [O]

| Tool | Version | Used for |
|---|---|---|
| veraPDF (CLI) | 1.30.4 (core, validation-model and apps all 1.30.4; built Mon Nov 09 13:38:00 UTC 2026) | PDF/UA-1 and PDF/UA-2 machine validation |
| Poppler `pdffonts`, `pdftotext`, `pdfimages` | 24.02.0 | font type classification, raw text extraction, image listing |
| pikepdf | 10.18.4 (libqpdf 12.4.2) | Info dictionary, catalog, structure tree, annotations, outlines, destinations, XMP packet |
| PyMuPDF | 2.2 (MuPDF 1.28.6) | text geometry, a second text extraction, page renders |
| lxml / Pillow | 6.2.1 / 13.0.0 | XMP parsing / contact sheets |
| Python / OpenJDK | 3.12.3 / 17.0.21.1 (Temurin, 2026-11-17) | scripts / veraPDF runtime |
| Browser | Chromium `HeadlessChrome/158.0.0.0` (Playwright) | retrieval of `plopcon.org` |

veraPDF was installed from the Maven Central installer `https://repo1.maven.org/maven2/org/verapdf/apps/installer/1.30.4/installer-1.30.4-installer.zip` (SHA-256 `3365a20890e042ec1b89553e9685b68e1707fcde3f3aa520a581a698f4a6980e`) with the IzPack auto-install into a scratch directory. The profiles used are `ua1` ("PDF/UA-1 validation profile", ISO 14289-1:2014) and `ua2` ("PDF/UA-2 + Tagged PDF validation profile", ISO 14289-2:2024 plus ISO 32005:2023). Rule IDs are written `§<clause>-<test number>` exactly as the validator reports them.

### 3.3 Exact commands [O]

```text
verapdf -f ua1 --format json --maxfailuresdisplayed 25 <pdf>     # 34 PDFs x 2 profiles = 68 runs
verapdf -f ua2 --format json --maxfailuresdisplayed 25 <pdf>     # exit 1 in 66 runs, 0 in the two Circle3 UA-2 runs
pdffonts <pdf>                                                   # font type, embedding, ToUnicode ("uni") per font object
pdftotext -raw -enc UTF-8 <pdf> -                                # extraction check; MuPDF text used as a second extractor
pdftotext -layout <pdf> -                                        # citation-marker heuristic only
pdfimages -list <pdf>                                            # image-only page check (Circle3 author edition)
```

The 34 PDFs are the 31 papers, the front matter, and the two Circle3 snapshots (§8). "Failed rules" means distinct rule IDs with at least one failed check; "failed checks" means the validator's count of failed check instances. The run ledger (command, exit status and seconds per run) is in the scratch log `logs/verapdf-runs.log`; veraPDF logged one parser warning, for P28: "Dictionary/Stream contains duplicated key /ToUnicode (object 210 0 obj, offset 1152197)" (both profiles).

### 3.4 Template-family evidence levels [O]

Template family is inferred. The level on every row says how strong the evidence is:

| Level | Meaning | Files |
|---|---|---|
| **S** source-confirmed | class and version identified from the paper's source or from an official template file shown to be the one used | **0 of 31** |
| **D** declared | the PDF's own Creator (and XMP `CreatorTool` where present) names `acmart` and a version; this is generator metadata, not source, and it does not reveal the class option (`sigconf`, `acmlarge`, …) | 10 |
| **P** plausible | engine, fonts, text geometry, headings and proceedings furniture are consistent with the family; nothing declares it | 19 |
| **U** unknown | no family fits or the evidence is too thin | 2 (P02, P07) |

S is empty because no paper source was found and the Hillside author instructions, the legacy template and the organiser's Hillside DOI patch (referenced by the Circle3 build, §8.3) were not retrieved. Earlier GitHub code-search queries for public sources found none; the exact query strings were not retained. In table B4b the letter "S" in "Info Subject / Keywords" means *Subject present*, not source-confirmed.

**Known-template fingerprints.** The `acmart.dtx` files for tags v1.87, v2.08, v2.15 and v2.16 were fetched from `https://raw.githubusercontent.com/borisveytsman/acmart/<tag>/acmart.dtx` and compared with what the PDFs declare. No `v2.14` tag exists in that repository, so the three papers that name v2.14 (P13, P24, P44) could not be compared with v2.14 source.

| Tag | SHA-256 of `acmart.dtx` |
|---|---|
| v1.87 | `3a2400efc12b063b4a02f1d025a9e9a18d22203db241c5bbd0712f6c401c9346` |
| v2.08 | `6b3712d18f7d11535861ec88586331dfca31a095fc8a66b0b99b4efa90557095` |
| v2.15 | `1622dbcbf52a520f8d76e1098f5c16ce76508fbdea8e21b2919e1969f7f885d6` |
| v2.16 | `cea16056a131d0c48f997a9c25524c1b9093cdc3d5d3a2bdcb8f2b56c3de4298` |

All four load `hyperxmp` and set `pdfcreator`, `pdftitle`, `pdfauthor`, `pdfsubject` (from the CCS concepts), `pdfkeywords`, `pdflang` and `pdfdisplaydoctitle` through `\hypersetup`. None of them sets PRISM keys, so **where the `prism:*` XMP values come from is unproven**. From the dtx geometry settings, `acmlarge` is 8.5 × 11 in with inner and outer margins of 81 pt, `sigconf` and `siggraph` use 54 pt and `acmtog` 52 pt. Version 1.87 prints "CCS CONCEPTS" and "KEYWORDS" in capitals (seen in P28 and P36). The measured margins of the single-column acmart papers (79.0 to 80.7 pt) and the two-column ones (53.6 to 53.8 pt) are consistent with `acmlarge`-like and `sigconf`-like geometry; this is an inference from percentile-based margin estimates, not a confirmed class option.

### 3.5 Metric definitions and heuristics [O]

- **Engine:** from verbatim Creator and Producer (Appendix C). "Quartz" means a macOS PDFContext Producer; "(Creator "Word")" means the Creator field says Word.
- **Fonts:** one row per font object as `pdffonts` lists it (371 objects). Type names are Poppler's classification, not a validator's. "Unmapped" means the `uni` column is "no" (no ToUnicode). "Type-1-only" means every font object of the paper is classified `Type 1`. CID Type 0C is a CID-keyed CFF font that Poppler lists separately from `Type 1`.
- **Text extraction:** raw text from Poppler and from MuPDF; anomalies are U+FFFD, `(cid:`, private-use characters, control characters, unexpected ligature code points, and empty-text pages.
- **Layout (heuristic):** pages 2 to N only; lines in the top and bottom 6 % bands excluded; lines of at least 30 characters kept. Margins are the 5th percentile of line starts and the 95th percentile of line ends. One column if at least half of the kept lines span at least 80 % of the text width, otherwise two columns if at least a quarter start near the left edge and a quarter start past 40 % of the width. "cpl" is the median character count of kept lines (so per column in two-column papers). The body font is the most frequent font and size by character count.
- **Furniture:** page-1 text is searched for the permission notice, ISBN, DOI, ACM Reference Format, copyright wording, CCS or Categories and Subject Descriptors, and footer patterns. These are regular-expression checks on extracted text.
- **Structure:** counted from the structure tree through pikepdf (elements, heading levels and skips, `Figure` and `Formula` `/Alt`, link `/StructParent`). "Tagged" means the catalog has `/MarkInfo /Marked true` and a `/StructTreeRoot` with elements. Tagging flags alone are never read as accessibility.
- **Citation convention** (`citations.py`, Appendix D) is a regular-expression count on body text before the reference list and is **indicative only**.
- **Visual review** used PyMuPDF renders at 50 dpi (four contact sheets covering the first page of all 31 papers) and 80 dpi detail renders. Detail pages viewed: P16 pp. 1 and 4, P13 pp. 1 and 10, P22 p. 1, P04 p. 1, P24 p. 1, P44 p. 1, and Circle3 `5-basil.pdf` pp. 1 and 4. Judgments of typography and legibility are subjective, limited to those pages, and the renders are not published.

## 4. One row per paper

Numeric order; IRW reports are marked "(IRW)". The title links to the official PDF. Everything here is [O] except the template family, which is [I] at the stated evidence level (D declared by Creator, P plausible, U unknown; no row is source-confirmed).

- **Fonts:** font objects by Poppler type (TT TrueType, CID-TT CID TrueType, T1 Type 1, CID-T0C CID Type 0C), embedding, and how many objects have no ToUnicode map ("unmapped").
- **Layout:** columns, page size in points, dominant body font and size, and median characters per line (heuristic, §3.5).
- **Tagging:** "untagged", or structure-tree counts: elements, H = headings, Fig alt = Figures with `/Alt` over Figures, Formula alt likewise.
- **veraPDF:** failed rules / failed checks, UA-1 first, then UA-2.
- **Metadata and navigation:** `/Lang`, DisplayDocTitle, bookmarks, named destinations, links, XMP packet present, and whether the Info `/Title` matches the title in the official index.

| # | Paper (official PDF) | Engine | Template family (evidence) | Fonts: types; embedding; ToUnicode | Layout | Tagging | veraPDF UA-1 / UA-2 (failed rules / checks) | Metadata and navigation |
|---|---|---|---|---|---|---|---|---|
| 2 | [A Pattern Language for Knowledge Engineering with Large Language Models](https://plopcon.org/proceedings/plop/2025/papers/02-xiong.pdf) | macOS Quartz (Creator "Word") | custom/unknown (U) | TT 21; all embedded; 11/21 unmapped | 1-col, 612x792, NewCenturySchlbk-Roman 10.1 pt, ~94 cpl | untagged | 6 / 6,698 · 7 / 3,411 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 0 links; no XMP; Info Title differs |
| 4 | [Architecting Machine Learning and AI Systems: A Design Pattern Roadmap for Pre-Training and Model Selection](https://plopcon.org/proceedings/plop/2025/papers/04-reid.pdf) | Word | Word-style (P) | CID-TT 5, TT 12; all embedded; 12/17 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~104 cpl | tagged; 1483 elems, 21 H; Fig alt 7/7; Formula alt 1/1 | 5 / 339 · 8 / 189 | Lang en; DisplayDocTitle; no bookmarks; no dests; 159 links; XMP; Info Title matches |
| 6 | [A Conversational Privacy Pattern Catalog](https://plopcon.org/proceedings/plop/2025/papers/06-leschanowsky.pdf) | pdfTeX 1.40.26 | acmart 2-col v2.08 (D) | T1 10; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~65 cpl | untagged | 8 / 2,449 · 7 / 2,094 | Lang en; DisplayDocTitle; 14 bookmarks; 115 dests; 161 links; XMP; Info Title matches |
| 7 | [GenAI Content Management Patterns](https://plopcon.org/proceedings/plop/2025/papers/07-brown.pdf) | Google Docs | custom/unknown (U) | CID-TT 9; all embedded; all mapped | 1-col, 612x792, TimesNewRomanPSMT 12.0 pt, ~91 cpl | tagged; 552 elems, 12 H; Fig alt 0/8 | 6 / 1,273 · 7 / 1,248 | Lang en; DisplayDocTitle; 12 bookmarks; 9 dests; 24 links; no XMP; Info Title matches |
| 9 | [Animating Pattern Languages to Repair the World: Revisiting and Revising New Seeds for Social Change](https://plopcon.org/proceedings/plop/2025/papers/09-schuler.pdf) | macOS Quartz (Creator "Word") | Word-style (P) | TT 18; all embedded; 5/18 unmapped | 1-col, 612x792, Cambria 10.1 pt, ~108 cpl | untagged | 8 / 33,082 · 9 / 16,548 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 0 links; no XMP; Info Title differs |
| 10 | [What and How Do Landscape Ecologists Observe?: Describing Professional Perspectives in the Form of Pattern Language](https://plopcon.org/proceedings/plop/2025/papers/10-nagai.pdf) | Word | Word-style (P) | CID-TT 4, TT 10; all embedded; 10/14 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~107.5 cpl | tagged; 186 elems, 11 H; Fig alt 0/1 | 5 / 5 · 7 / 18 | Lang en; DisplayDocTitle; 11 bookmarks; no dests; 1 links; XMP; Info Title absent |
| 11 | [Detecting Machine Learning Design Patterns from Code with Machine Learning Based Approach](https://plopcon.org/proceedings/plop/2025/papers/11-pan.pdf) | pdfTeX 1.40.21 | LaTeX + hyperref only (P) | T1 6; all embedded; 6/6 unmapped | 1-col, 630x810, NimbusSanL-Regu 9.5 pt, ~108 cpl | untagged | 11 / 1,306 · 9 / 637 | Lang unset; no DisplayDocTitle; 22 bookmarks; 56 dests; 54 links; no XMP; Info Title absent |
| 12 | [Don’t get burned! Cool down your hot wallet with the Shared-custody with Self pattern](https://plopcon.org/proceedings/plop/2025/papers/12-gindre.pdf) | pdfTeX 1.40.27 | acmart 2-col v2.16 (D) | T1 8; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~65 cpl | untagged | 11 / 1,591 · 9 / 1,304 | Lang en; DisplayDocTitle; 8 bookmarks; 100 dests; 123 links; XMP; Info Title matches |
| 13 | [WebTA: A Pattern-Driven Code Critiquer](https://plopcon.org/proceedings/plop/2025/papers/13-ureel.pdf) | pdfTeX 1.40.27 | acmart 1-col v2.14 (D) | T1 14; all embedded; all mapped | 1-col, 612x792, LinLibertineT 10.8 pt, ~98 cpl | untagged | 9 / 1,228 · 7 / 1,165 | Lang en; DisplayDocTitle; 21 bookmarks; 82 dests; 40 links; XMP; Info Title matches |
| 14 | [Patterns and their Umwelt: How to Make Patterns Come to Life](https://plopcon.org/proceedings/plop/2025/papers/14-wirfsbrock.pdf) | Word | Word-style (P) | CID-TT 3, TT 8; all embedded; all mapped | 1-col, 612x792, Calibri 10.0 pt, ~113 cpl | tagged; 227 elems, 24 H; Fig alt — | 9 / 187 · 6 / 34 | Lang unset; no DisplayDocTitle; 24 bookmarks; no dests; 3 links; XMP; Info Title absent |
| 15 | [Flow Focused Testing Strategies: Working Towards a Pattern Language Alternative to the Test Pyramid](https://plopcon.org/proceedings/plop/2025/papers/15-evard.pdf) | macOS Quartz (no Creator) | Word-style (P) | TT 17; all embedded; 4/17 unmapped | 1-col, 612x792, Calibri 10.1 pt, ~113 cpl | untagged | 10 / 3,556 · 8 / 2,083 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 5 links; no XMP; Info Title absent |
| 16 | [Mixing Educational Value and Entertainment Games through Patterns](https://plopcon.org/proceedings/plop/2025/papers/16-vranic.pdf) | pdfTeX 1.40.27 | acmart 1-col v2.16 (D) | T1 8; all embedded; all mapped | 1-col, 612x792, LinLibertineT 10.0 pt, ~106 cpl | untagged | 8 / 589 · 7 / 516 | Lang en; DisplayDocTitle; 12 bookmarks; 44 dests; 39 links; XMP; Info Title matches |
| 17 | [Local Pattern Language: A Distinct Type of Pattern Language for Articulating the Essence of Practice within a Bounded Case](https://plopcon.org/proceedings/plop/2025/papers/17-iba.pdf) | macOS Quartz (no Creator) | Word-style (P) | TT 16; all embedded; 3/16 unmapped | 1-col, 612x792, Cambria3 10.1 pt, ~105 cpl | untagged | 11 / 5,157 · 9 / 3,120 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 1 links; XMP; Info Title absent |
| 20 | [Balancing Ethics and Crisis: Patterns for Media Companies](https://plopcon.org/proceedings/plop/2025/papers/20-tedeschi.pdf) | Word | Word-style (P) | CID-TT 4, TT 7; all embedded; 7/11 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~105 cpl | tagged; 603 elems, 13 H; Fig alt 0/1 | 6 / 13 · 10 / 13 | Lang en; DisplayDocTitle; no bookmarks; no dests; 3 links; XMP; Info Title absent |
| 21 | [Proto-patterns for Data Preparation and Assaying](https://plopcon.org/proceedings/plop/2025/papers/21-sale.pdf) | Word | Word-style (P) | CID-TT 4, TT 8; all embedded; 8/12 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~93.5 cpl | tagged; 365 elems, 4 H; Fig alt — | 4 / 6 · 6 / 6 | Lang en; DisplayDocTitle; no bookmarks; no dests; 2 links; XMP; Info Title absent |
| 22 | [Assessing User Interface Design by Alexander’s Approach to Building Architecture](https://plopcon.org/proceedings/plop/2025/papers/22-vranic.pdf) | pdfTeX 1.40.28 | acmart 2-col v2.16 (D) | T1 14; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~65 cpl | untagged | 10 / 2,235 · 8 / 1,812 | Lang en; DisplayDocTitle; 24 bookmarks; 139 dests; 202 links; XMP; Info Title matches |
| 23 | [The Multi-Persona Integration Pattern: Comparing Large Language Models Applied to Medical Advice](https://plopcon.org/proceedings/plop/2025/papers/23-schreiber.pdf) | pdfTeX 1.40.21 | LaTeX + hyperref only (P) | T1 6; all embedded; 6/6 unmapped | 1-col, 630x810, NimbusSanL-Regu 9.5 pt, ~110 cpl | untagged | 11 / 2,884 · 9 / 1,457 | Lang unset; no DisplayDocTitle; 15 bookmarks; 77 dests; 31 links; no XMP; Info Title absent |
| 24 | [Patterns for a New Generation: AI and Agents](https://plopcon.org/proceedings/plop/2025/papers/24-corneli.pdf) | LuaHBTeX 1.21.0 | acmart 1-col v2.14 (D) | CID-TT 1, CID-T0C 10, TT 4; all embedded; all mapped | 1-col, 612x792, LibertinusSerif-Regular 10.0 pt, ~103 cpl | untagged | 9 / 2,031 · 8 / 1,766 | Lang en; DisplayDocTitle; 15 bookmarks; 88 dests; 126 links; XMP; Info Title matches |
| 25 | [A Legacy System Modernization at The New York Times: Systems Approach](https://plopcon.org/proceedings/plop/2025/papers/25-arora.pdf) | pdfTeX 1.40.26 | LaTeX + hyperref only (P) | T1 7; all embedded; all mapped | 1-col, 612x792, NimbusSanL-Regu 9.5 pt, ~105 cpl | untagged | 10 / 1,960 · 9 / 959 | Lang unset; no DisplayDocTitle; no bookmarks; 100 dests; 47 links; no XMP; Info Title absent |
| 26 | [Towards Free and Libre Learning Objects, an E-Learning Pattern Language](https://plopcon.org/proceedings/plop/2025/papers/26-danoff.pdf) | Word | Word-style (P) | CID-TT 4, TT 7; all embedded; 7/11 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~106 cpl | tagged; 312 elems, 10 H; Fig alt 0/8 | 6 / 97 · 6 / 15 | Lang en; DisplayDocTitle; no bookmarks; no dests; 42 links; XMP; Info Title absent |
| 27 | [What Aspects of the Idea of Pattern Languages Do People Value?: The Roots Mining Interview Approach](https://plopcon.org/proceedings/plop/2025/papers/27-hikino.pdf) | macOS Quartz (Creator "Word") | Word-style (P) | CID-TT 1, TT 15; all embedded; all mapped | 1-col, 612x792, Cambria4 10.1 pt, ~110.5 cpl | tagged; 106 elems, 11 H; Fig alt 0/7 | 8 / 10,382 · 11 / 17 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 2 links; XMP; Info Title differs |
| 28 | [Making Commissioned Work More Alive with Patterns](https://plopcon.org/proceedings/plop/2025/papers/28-vranic.pdf) | MiKTeX-pdfTeX 1.40.24 | acmart 2-col v1.87 (D) | T1 15; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~64 cpl | untagged | 8 / 1,317 · 7 / 1,148 | Lang en; DisplayDocTitle; 30 bookmarks; 89 dests; 95 links; XMP; Info Title matches |
| 29 (IRW) | [Creating User Interfaces with Alexander’s Fundamental Properties](https://plopcon.org/proceedings/plop/2025/papers/29-vranic.pdf) | pdfTeX 1.40.23 | acmart 2-col v2.16 (D) | T1 7; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~62 cpl | untagged | 8 / 279 · 7 / 241 | Lang en; DisplayDocTitle; 6 bookmarks; 29 dests; 21 links; XMP; Info Title matches |
| 33 | [A Pedagogical Pattern-Based Approach to Effective Online Teaching of Software Engineering and Model Driven Engineering](https://plopcon.org/proceedings/plop/2025/papers/33-salah.pdf) | pdfTeX 1.40.27 | LaTeX + hyperref only (P) | T1 5; all embedded; all mapped | 1-col, 595x842, NimbusSanL-Regu 9.5 pt, ~106 cpl | untagged | 10 / 1,122 · 9 / 558 | Lang unset; no DisplayDocTitle; no bookmarks; 57 dests; 20 links; no XMP; Info Title absent |
| 36 (IRW) | [Making Stories: Conflicts, Patterns, and Techniques](https://plopcon.org/proceedings/plop/2025/papers/36-vranic.pdf) | MiKTeX-pdfTeX 1.40.24 | acmart 2-col v1.87 (D) | T1 7; all embedded; all mapped | 2-col, 612x792, LinLibertineT 8.9 pt, ~66 cpl | untagged | 8 / 608 · 7 / 518 | Lang en; DisplayDocTitle; 8 bookmarks; 51 dests; 47 links; XMP; Info Title matches |
| 38 | [A Brief Review of Mathematical Design Patterns](https://plopcon.org/proceedings/plop/2025/papers/38-reid.pdf) | Word | Word-style (P) | CID-TT 5, TT 9; all embedded; 9/14 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~92 cpl | tagged; 1110 elems, 11 H; Fig alt —; Formula alt 11/11 | 4 / 218 · 7 / 140 | Lang en; DisplayDocTitle; no bookmarks; no dests; 101 links; XMP; Info Title matches |
| 39 | [Discovering Design Patterns in Mathematics](https://plopcon.org/proceedings/plop/2025/papers/39-reid.pdf) | Word | Word-style (P) | CID-TT 5, TT 10; all embedded; 10/15 unmapped | 1-col, 612x792, Cambria 10.0 pt, ~104 cpl | tagged; 840 elems, 15 H; Fig alt 4/9 (+5 empty); Formula alt 49/49 | 6 / 96 · 8 / 64 | Lang en; DisplayDocTitle; no bookmarks; no dests; 39 links; XMP; Info Title matches |
| 43 (IRW) | [The Best of Both Worlds: In Pursuit of a Cost-effective and Rigorous Pattern Language Generation Paradigm](https://plopcon.org/proceedings/plop/2025/papers/43-lyman.pdf) | Word | Word-style (P) | CID-TT 2, TT 4; 1 not embedded; 4/6 unmapped | 1-col, 612x792, Cambria 10.1 pt, ~105 cpl | tagged; 117 elems, 9 H; Fig alt 3/5 | 8 / 11 · 17 / 97 | Lang en-US; no DisplayDocTitle; 9 bookmarks; no dests; 2 links; no XMP; Info Title matches |
| 44 (IRW) | [Interoperable Card Games and Combiner Transformers](https://plopcon.org/proceedings/plop/2025/papers/44-ayloo.pdf) | LuaHBTeX 1.21.0 | acmart 1-col v2.14 (D) | CID-T0C 7; all embedded; all mapped | 1-col, 612x792, LibertinusSans-Regular 9.9 pt, ~104 cpl | untagged | 8 / 724 · 7 / 518 | Lang en; DisplayDocTitle; 11 bookmarks; 57 dests; 94 links; XMP; Info Title matches |
| 45 (IRW) | [Roots Mining Workshop for Unveiling Fascination with Pattern Languages: Workshop Report at PLoP2025](https://plopcon.org/proceedings/plop/2025/papers/45-hikino.pdf) | macOS Quartz (Creator "Word") | Word-style (P) | CID-TT 1, TT 18; all embedded; all mapped | 1-col, 612x792, Cambria3 10.1 pt, ~109 cpl | tagged; 167 elems, 8 H; Fig alt 0/10 | 9 / 6,722 · 10 / 19 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 2 links; XMP; Info Title differs |
| 47 (IRW) | [Pattern Languages Will Save the World! (Or at least substantially contribute)](https://plopcon.org/proceedings/plop/2025/papers/47-schuler.pdf) | macOS Quartz (Creator "Word") | Word-style (P) | TT 15; all embedded; 1/15 unmapped | 1-col, 612x792, Calibri 10.1 pt, ~111 cpl | untagged | 6 / 2,150 · 7 / 1,080 | Lang unset; no DisplayDocTitle; no bookmarks; no dests; 0 links; no XMP; Info Title differs |

## 5. Per-paper detail tables

All tables are [O] unless a column says otherwise. Paper numbers are the official index numbers. Raw Creator and Producer strings are in Appendix C; rule IDs are in Appendix A.

### 5.1 Engine and template evidence (B1)

"TeX / export detail" is derived from Producer; "acmart" is the date and version the Creator string declares; "Ev." is the evidence level of §3.4 and applies to the template family only ([I]).

| # | Engine (Creator/Producer) | TeX / export detail | acmart (Creator, verbatim date/version) | PDF | Template family | Ev. |
|---|---|---|---|---|---|---|
| 2 | Quartz (Creator "Word") | macOS Quartz; Producer: macOS 版本15.6.1（版号24G90） Quartz PDFContext | — | 1.3 | custom/unknown | U |
| 4 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 6 | LaTeX | pdfTeX 1.40.26; Producer: pdfTeX, 1.40.26 (TeX Live 2024) | 2024/05/27 v2.08 | 1.5 | acmart-2col | D |
| 7 | Google Docs | Skia/PDF; Producer: Skia/PDF m151 Google Docs Renderer | — | 1.4 | custom/unknown | U |
| 9 | Quartz (Creator "Word") | macOS Quartz; Producer: macOS Version 14.0 (Build 23A344) Quartz PDFContext | — | 1.3 | Word-style | P |
| 10 | Word | Word export; Producer: (none) | — | 1.7 | Word-style | P |
| 11 | LaTeX | pdfTeX 1.40.21; Producer: pdfTeX-1.40.21 | — | 1.5 | LaTeX-hyperref | P |
| 12 | LaTeX | pdfTeX 1.40.27; Producer: pdfTeX, 1.40.27 (TeX Live 2025) | 2025/08/27 v2.16 | 1.5 | acmart-2col | D |
| 13 | LaTeX | pdfTeX 1.40.27; Producer: pdfTeX, 1.40.27 (TeX Live 2025) | 2025/05/30 v2.14 | 1.5 | acmart-1col | D |
| 14 | Word | Acrobat PDFMaker; Producer: Adobe PDF Library 25.1.231 | — | 1.6 | Word-style | P |
| 15 | Quartz (no Creator) | macOS Quartz; Producer: macOS Version 26.2 (Build 25C56) Quartz PDFContext | — | 1.3 | Word-style | P |
| 16 | LaTeX | pdfTeX 1.40.27; Producer: pdfTeX, 1.40.27 (TeX Live 2025) | 2025/08/27 v2.16 | 1.5 | acmart-1col | D |
| 17 | Quartz (no Creator) | macOS Quartz; Producer: macOS バージョン15.6.1（ビルド24G90） Quartz PDFContext | — | 1.3 | Word-style | P |
| 20 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 21 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 22 | LaTeX | pdfTeX 1.40.28; Producer: pdfTeX, 1.40.28 (TeX Live 2025) | 2025/08/27 v2.16 | 1.7 | acmart-2col | D |
| 23 | LaTeX | pdfTeX 1.40.21; Producer: pdfTeX-1.40.21 | — | 1.5 | LaTeX-hyperref | P |
| 24 | LaTeX | LuaHBTeX 1.21.0; Producer: LuaHBTeX, Version 1.21.0 (TeX Live 2025) | 2025/05/30 v2.14 | 1.5 | acmart-1col | D |
| 25 | LaTeX | pdfTeX 1.40.26; Producer: pdfTeX-1.40.26 | — | 1.5 | LaTeX-hyperref | P |
| 26 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 27 | Quartz (Creator "Word") | macOS Quartz; Producer: macOS バージョン15.6（ビルド24G84） Quartz PDFContext | — | 1.4 | Word-style | P |
| 28 | LaTeX | MiKTeX-pdfTeX 1.40.24; Producer: MiKTeX-pdfTeX 4.14.0 (1.40.24) | 2022/10/18 v1.87 | 1.5 | acmart-2col | D |
| 29 | LaTeX | pdfTeX 1.40.23; Producer: pdfTeX, 1.40.23 (TeX Live 2021) | 2025/08/27 v2.16 | 1.5 | acmart-2col | D |
| 33 | LaTeX | pdfTeX 1.40.27; Producer: pdfTeX-1.40.27 | — | 1.5 | LaTeX-hyperref | P |
| 36 | LaTeX | MiKTeX-pdfTeX 1.40.24; Producer: MiKTeX-pdfTeX 4.14.0 (1.40.24) | 2022/10/18 v1.87 | 1.5 | acmart-2col | D |
| 38 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 39 | Word | Word export; Producer: Microsoft® Word for Microsoft 365 | — | 1.7 | Word-style | P |
| 43 | Word | iLovePDF post-processed; Producer: www.ilovepdf.com | — | 1.5 | Word-style | P |
| 44 | LaTeX | LuaHBTeX 1.21.0; Producer: LuaHBTeX, Version 1.21.0 (TeX Live 2025) | 2025/05/30 v2.14 | 1.5 | acmart-1col | D |
| 45 | Quartz (Creator "Word") | macOS Quartz; Producer: macOS バージョン15.6（ビルド24G84） Quartz PDFContext | — | 1.4 | Word-style | P |
| 47 | Quartz (Creator "Word") | macOS Quartz; Producer: macOS Version 15.7.4 (Build 24G517) Quartz PDFContext | — | 1.3 | Word-style | P |

### 5.2 Fonts and text extraction (B2)

"By pdffonts type" counts font objects. "No ToUnicode" counts objects whose `uni` column is "no". "Type-1-only" is yes when every object is `Type 1`. The last column lists extraction anomalies and which extractor showed them (Poppler and MuPDF both unless stated).

| # | Font objects | By pdffonts type | Non-embedded | No ToUnicode | Type 3 | Type-1-only | Text extraction anomalies |
|---|---|---|---|---|---|---|---|
| 2 | 21 | TrueType 21 | 0 | 11 | 0 | no | both: Ê×79, ·×49 |
| 4 | 17 | CID TrueType 5, TrueType 12 | 0 | 12 | 0 | no | clean |
| 6 | 10 | Type 1 10 | 0 | 0 | 0 | yes | clean |
| 7 | 9 | CID TrueType 9 | 0 | 0 | 0 | no | clean |
| 9 | 18 | TrueType 18 | 0 | 5 | 0 | no | clean |
| 10 | 14 | CID TrueType 4, TrueType 10 | 0 | 10 | 0 | no | clean |
| 11 | 6 | Type 1 6 | 0 | 6 | 0 | yes | MuPDF: ligature codepoints×112 |
| 12 | 8 | Type 1 8 | 0 | 0 | 0 | yes | clean |
| 13 | 14 | Type 1 14 | 0 | 0 | 0 | yes | clean |
| 14 | 11 | CID TrueType 3, TrueType 8 | 0 | 0 | 0 | no | clean |
| 15 | 17 | TrueType 17 | 0 | 4 | 0 | no | clean |
| 16 | 8 | Type 1 8 | 0 | 0 | 0 | yes | clean |
| 17 | 16 | TrueType 16 | 0 | 3 | 0 | no | clean |
| 20 | 11 | CID TrueType 4, TrueType 7 | 0 | 7 | 0 | no | clean |
| 21 | 12 | CID TrueType 4, TrueType 8 | 0 | 8 | 0 | no | clean |
| 22 | 14 | Type 1 14 | 0 | 0 | 0 | yes | both: ctrl chars×2 |
| 23 | 6 | Type 1 6 | 0 | 6 | 0 | yes | MuPDF: ligature codepoints×232 |
| 24 | 15 | CID TrueType 1, CID Type 0C 10, TrueType 4 | 0 | 0 | 0 | no | clean |
| 25 | 7 | Type 1 7 | 0 | 0 | 0 | yes | clean |
| 26 | 11 | CID TrueType 4, TrueType 7 | 0 | 7 | 0 | no | clean |
| 27 | 16 | CID TrueType 1, TrueType 15 | 0 | 0 | 0 | no | clean |
| 28 | 15 | Type 1 15 | 0 | 0 | 0 | yes | clean |
| 29 | 7 | Type 1 7 | 0 | 0 | 0 | yes | clean |
| 33 | 5 | Type 1 5 | 0 | 0 | 0 | yes | clean |
| 36 | 7 | Type 1 7 | 0 | 0 | 0 | yes | clean |
| 38 | 14 | CID TrueType 5, TrueType 9 | 0 | 9 | 0 | no | clean |
| 39 | 15 | CID TrueType 5, TrueType 10 | 0 | 10 | 0 | no | clean |
| 43 | 6 | CID TrueType 2, TrueType 4 | 1 | 4 | 0 | no | clean |
| 44 | 7 | CID Type 0C 7 | 0 | 0 | 0 | no | clean |
| 45 | 19 | CID TrueType 1, TrueType 18 | 0 | 0 | 0 | no | clean |
| 47 | 15 | TrueType 15 | 0 | 1 | 0 | no | clean |

### 5.3 Layout and proceedings furniture (B3)

"Page (pt)" is the MediaBox. "ISBN label" is the label printed before the ISBN. "Printed DOI" is "ok" when page 1 prints `https://doi.org/10.64346/PLoP2025p<nn>` with the paper's own number, otherwise the deviation. "Reference-line family" classifies the venue line on page 1 (parenthesised text is a deviation). "Ref. format yr / © yr" is the year inside the ACM Reference Format and the copyright year(s) on page 1. "CCS / CSD" says whether page 1 has ACM CCS concepts (acmart) or Categories and Subject Descriptors (legacy). Margins are percentile estimates, so differences of a point or two are noise.

| # | Pages | Page (pt) | Cols | Body font @ pt | Chars/line (median) | Margins L/R (pt) | ISBN label | Printed DOI | Reference-line family (deviation) | Ref. format yr / © yr | CCS / CSD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 26 | 612x792 | 1 | NewCenturySchlbk-Roman @ 10.1 | 94 | 69.7/66.8 | HILLSIDE | ok | none (no ACM Reference Format) | — / 2026 | none |
| 4 | 25 | 612x792 | 1 | Cambria @ 10.0 | 104 | 69.0/66.8 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CSD |
| 6 | 11 | 612x792 | 2 | LinLibertineT @ 8.9 | 65 | 53.8/52.3 | ACM ISBN + HILLSIDE | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 7 | 30 | 612x792 | 1 | TimesNewRomanPSMT @ 12.0 | 91 | 72.0/69.0 | HILLSIDE | absent | custom | 2025 / 2025 | CSD |
| 9 | 13 | 612x792 | 1 | Cambria @ 10.1 | 108 | 69.1/66.7 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CCS |
| 10 | 8 | 612x792 | 1 | Cambria @ 10.0 | 107.5 | 69.0/66.6 | HILLSIDE | ok | HILLSIDE Proceedings of (spelled out) | 2025 / 2026 | CSD |
| 11 | 10 | 630x810 | 1 | NimbusSanL-Regu @ 9.5 | 108 | 89.4/70.9 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) (32 (January 2026)) | 2025 / 2026 | CSD |
| 12 | 9 | 612x792 | 2 | LinLibertineT @ 8.9 | 65 | 53.6/52.4 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 13 | 19 | 612x792 | 1 | LinLibertineT @ 10.8 | 98 | 80.3/79.0 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 14 | 15 | 612x792 | 1 | Calibri @ 10.0 | 113 | 69.0/66.7 | HILLSIDE | ok | HILLSIDE Proceedings of (spelled out) | 2025 / 2026 | CSD |
| 15 | 15 | 612x792 | 1 | Calibri @ 10.1 | 113 | 69.1/66.5 | HILLSIDE | ok | HILLSIDE Proceedings of (spelled out) | 2026 / 2026 | CSD |
| 16 | 9 | 612x792 | 1 | LinLibertineT @ 10.0 | 106 | 80.7/79.3 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 17 | 16 | 612x792 | 1 | Cambria3 @ 10.1 | 105 | 69.1/66.5 | HILLSIDE | ok | HILLSIDE Proceedings of (spelled out) | 2025 / 2026 | CSD |
| 20 | 16 | 612x792 | 1 | Cambria @ 10.0 | 105 | 69.0/66.8 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CSD |
| 21 | 7 | 612x792 | 1 | Cambria @ 10.0 | 93.5 | 69.0/67.0 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CSD |
| 22 | 19 | 612x792 | 2 | LinLibertineT @ 8.9 | 65 | 53.8/52.7 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 23 | 26 | 630x810 | 1 | NimbusSanL-Regu @ 9.5 | 110 | 89.4/70.8 | HILLSIDE | …/PLop2025p23 | HILLSIDE Proc. (abbreviated legacy) (22 (October 2015)) | 2025 / 2026 | CSD |
| 24 | 15 | 612x792 | 1 | LibertinusSerif-Regular @ 10.0 | 103 | 80.4/79.6 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 25 | 19 | 612x792 | 1 | NimbusSanL-Regu @ 9.5 | 105 | 89.7/54.4 | HILLSIDE (×2) | ok | HILLSIDE Proc. (abbreviated legacy) (1 (October 2025)) | 2025 / 2026 | CSD |
| 26 | 11 | 612x792 | 1 | Cambria @ 10.0 | 106 | 69.0/66.7 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2026 / 2026 | CSD |
| 27 | 10 | 612x792 | 1 | Cambria4 @ 10.1 | 110.5 | 69.1/65.9 | HILLSIDE | ok | In Proceedings of (acmart default) | 2025 / 2026 | CSD |
| 28 | 8 | 612x792 | 2 | LinLibertineT @ 8.9 | 64 | 53.8/52.6 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 29 | 3 | 612x792 | 2 | LinLibertineT @ 8.9 | 62 | 53.8/52.3 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 33 | 9 | 595x842 | 1 | NimbusSanL-Regu @ 9.5 | 106 | 89.7/37.6 | HILLSIDE | …/PLoP2025pNN | HILLSIDE Proc. (abbreviated legacy) (22 (October 2025)) | 2025 / 2026 | CSD |
| 36 | 6 | 612x792 | 2 | LinLibertineT @ 8.9 | 66 | 53.8/53.0 | Hillside ISBN | ok | In Proceedings of (acmart default) | 2026 / 2026 | CCS |
| 38 | 15 | 612x792 | 1 | Cambria @ 10.0 | 92 | 69.0/66.8 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CSD |
| 39 | 22 | 612x792 | 1 | Cambria @ 10.0 | 104 | 69.0/66.7 | HILLSIDE | ok | HILLSIDE Proc. (abbreviated legacy) | 2025 / 2026 | CSD |
| 43 | 7 | 612x792 | 1 | Cambria @ 10.1 | 105 | 72.0/69.8 | HILLSIDE | ok | custom | — / 2026 | General Terms only |
| 44 | 9 | 612x792 | 1 | LibertinusSans-Regular @ 9.9 | 104 | 80.4/79.6 | Hillside ISBN | ok | custom | 2026 / 2025+2026 | CCS |
| 45 | 8 | 612x792 | 1 | Cambria3 @ 10.1 | 109 | 69.3/66.0 | HILLSIDE | ok | In Proceedings of (acmart default) | 2025 / 2026 | CSD |
| 47 | 7 | 612x792 | 1 | Calibri @ 10.1 | 111 | 72.0/69.6 | HILLSIDE | http://doi.org/10.64346/PLoP2025p47 | HILLSIDE Proceedings of (spelled out) | 2026 / 2026 | CSD |

### 5.4 Tagging and navigation (B4a)

"Headings (skips)" counts H1 to H6 elements and the number of skipped levels. "Links tagged/total (ext/int)" counts links that have `/StructParent`. "Link /Contents" counts links that have a `/Contents` entry. "Bookmarks (depth)" counts outline items and their depth. "/Tabs S pages" counts pages with `/Tabs /S`.

| # | Tagged | Struct. elements | Headings (skips) | Figure alt/total | Formula alt/total | Links tagged/total (ext/int) | Link /Contents | Bookmarks (depth) | Named dests | /Lang | DisplayDocTitle | /Tabs S pages |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | no | — | — | — | — | 0/0 (0/0) | 0 | — | — | unset | — | 0/26 |
| 4 | yes | 1483 | 21 (0) | 7/7 | 1/1 | 159/159 (22/137) | 0 | — | — | en | True | 0/25 |
| 6 | no | — | — | — | — | 0/161 (49/112) | 0 | 14 (2) | 115 | en | True | 0/11 |
| 7 | yes | 552 | 12 (0) | 0/8 | — | 24/24 (24/0) | 0 | 12 (1) | 9 | en | True | 30/30 |
| 9 | no | — | — | — | — | 0/0 (0/0) | 0 | — | — | unset | — | 0/13 |
| 10 | yes | 186 | 11 (0) | 0/1 | — | 1/1 (0/1) | 0 | 11 (2) | — | en | True | 8/8 |
| 11 | no | — | — | — | — | 0/54 (18/36) | 0 | 22 (3) | 56 | unset | — | 0/10 |
| 12 | no | — | — | — | — | 0/123 (50/73) | 0 | 8 (2) | 100 | en | True | 0/9 |
| 13 | no | — | — | — | — | 0/40 (5/35) | 0 | 21 (2) | 82 | en | True | 0/19 |
| 14 | yes | 227 | 24 (0) | — | — | 3/3 (0/3) | 0 | 24 (2) | — | unset | — | 15/15 |
| 15 | no | — | — | — | — | 0/5 (5/0) | 0 | — | — | unset | — | 0/15 |
| 16 | no | — | — | — | — | 0/39 (9/30) | 0 | 12 (2) | 44 | en | True | 0/9 |
| 17 | no | — | — | — | — | 0/1 (1/0) | 0 | — | — | unset | — | 0/16 |
| 20 | yes | 603 | 13 (0) | 0/1 | — | 3/3 (2/1) | 0 | — | — | en | True | 16/16 |
| 21 | yes | 365 | 4 (0) | — | — | 2/2 (1/1) | 0 | — | — | en | True | 7/7 |
| 22 | no | — | — | — | — | 0/202 (44/158) | 0 | 24 (2) | 139 | en | True | 0/19 |
| 23 | no | — | — | — | — | 0/31 (0/31) | 0 | 15 (3) | 77 | unset | — | 0/26 |
| 24 | no | — | — | — | — | 0/126 (30/96) | 0 | 15 (1) | 88 | en | True | 0/15 |
| 25 | no | — | — | — | — | 0/47 (13/34) | 0 | — | 100 | unset | — | 0/19 |
| 26 | yes | 312 | 10 (0) | 0/8 | — | 42/42 (42/0) | 0 | — | — | en | True | 0/11 |
| 27 | yes | 106 | 11 (1) | 0/7 | — | 2/2 (2/0) | 0 | — | — | unset | — | 10/10 |
| 28 | no | — | — | — | — | 0/95 (11/84) | 0 | 30 (2) | 89 | en | True | 0/8 |
| 29 | no | — | — | — | — | 0/21 (4/17) | 0 | 6 (1) | 29 | en | True | 0/3 |
| 33 | no | — | — | — | — | 0/20 (1/19) | 0 | — | 57 | unset | — | 0/9 |
| 36 | no | — | — | — | — | 0/47 (6/41) | 0 | 8 (1) | 51 | en | True | 0/6 |
| 38 | yes | 1110 | 11 (0) | — | 11/11 | 101/101 (24/77) | 0 | — | — | en | True | 0/15 |
| 39 | yes | 840 | 15 (0) | 4/9 (+5 empty) | 49/49 | 39/39 (1/38) | 0 | — | — | en | True | 0/22 |
| 43 | yes | 117 | 9 (0) | 3/5 | — | 2/2 (2/0) | 0 | 9 (2) | — | en-US | — | 7/7 |
| 44 | no | — | — | — | — | 0/94 (31/63) | 0 | 11 (2) | 57 | en | True | 0/9 |
| 45 | yes | 167 | 8 (1) | 0/10 | — | 2/2 (2/0) | 0 | — | — | unset | — | 8/8 |
| 47 | no | — | — | — | — | 0/0 (0/0) | 0 | — | — | unset | — | 0/7 |

### 5.5 Info dictionary, XMP and validator counts (B4b)

"Info Subject / Keywords": **S** means an Info `/Subject` is present and **K** an Info `/Keywords`; "–" means absent. "XMP" gives the number of distinct XMP properties found. "XMP claims" lists `pdfaid` claims; no file declares `pdfuaid:part`. Info `/Author` is not shown (see §6.6). veraPDF columns are failed rules / failed checks.

| # | Info Title vs index | Info Subject / Keywords | XMP | XMP claims | veraPDF UA-1 failed rules / checks | veraPDF UA-2 failed rules / checks |
|---|---|---|---|---|---|---|
| 2 | differs | – / – | none props | — | 6 / 6,698 | 7 / 3,411 |
| 4 | matches | – / – | 10 props | pdfaid:part 3A | 5 / 339 | 8 / 189 |
| 6 | matches | S / – | 33 props | — | 8 / 2,449 | 7 / 2,094 |
| 7 | matches | – / – | none props | — | 6 / 1,273 | 7 / 1,248 |
| 9 | differs | – / – | none props | — | 8 / 33,082 | 9 / 16,548 |
| 10 | absent | – / – | 6 props | — | 5 / 5 | 7 / 18 |
| 11 | absent | – / – | none props | — | 11 / 1,306 | 9 / 637 |
| 12 | matches | S / – | 33 props | — | 11 / 1,591 | 9 / 1,304 |
| 13 | matches | S / – | 33 props | — | 9 / 1,228 | 7 / 1,165 |
| 14 | absent | – / – | 18 props | — | 9 / 187 | 6 / 34 |
| 15 | absent | – / – | none props | — | 10 / 3,556 | 8 / 2,083 |
| 16 | matches | S / – | 31 props | — | 8 / 589 | 7 / 516 |
| 17 | absent | – / – | 11 props | — | 11 / 5,157 | 9 / 3,120 |
| 20 | absent | – / – | 7 props | — | 6 / 13 | 10 / 13 |
| 21 | absent | – / – | 7 props | — | 4 / 6 | 6 / 6 |
| 22 | matches | S / – | 33 props | — | 10 / 2,235 | 8 / 1,812 |
| 23 | absent | – / – | none props | — | 11 / 2,884 | 9 / 1,457 |
| 24 | matches | S / – | 33 props | — | 9 / 2,031 | 8 / 1,766 |
| 25 | absent | – / – | none props | — | 10 / 1,960 | 9 / 959 |
| 26 | absent | – / – | 9 props | pdfaid:part 3A | 6 / 97 | 6 / 15 |
| 27 | differs | – / – | 16 props | pdfaid:part 1A | 8 / 10,382 | 11 / 17 |
| 28 | matches | S / – | 33 props | — | 8 / 1,317 | 7 / 1,148 |
| 29 | matches | S / – | 33 props | — | 8 / 279 | 7 / 241 |
| 33 | absent | – / – | none props | — | 10 / 1,122 | 9 / 558 |
| 36 | matches | S / – | 33 props | — | 8 / 608 | 7 / 518 |
| 38 | matches | – / – | 10 props | pdfaid:part 3A | 4 / 218 | 7 / 140 |
| 39 | matches | – / – | 10 props | pdfaid:part 3A | 6 / 96 | 8 / 64 |
| 43 | matches | – / – | none props | — | 8 / 11 | 17 / 97 |
| 44 | matches | S / – | 35 props | — | 8 / 724 | 7 / 518 |
| 45 | differs | – / – | 16 props | pdfaid:part 1A | 9 / 6,722 | 10 / 19 |
| 47 | differs | – / – | none props | — | 6 / 2,150 | 7 / 1,080 |

### 5.6 acmart XMP audit (10 files)

The ten files that declare acmart carry 31 to 35 XMP properties. "ok" means the value equals the expected one: `prism:doi` is `10.64346/PLoP2025p<nn>`, `prism:isbn` is `978-1-941652-22-0`, `prism:pageCount` equals the page count, and `dc:title` equals the Info `/Title`. "publicationName expected" means the value is `Proceedings of 32nd Conference on Pattern Languages of Programs, People, and Practices (PLoP 2025)`, the value used by 8 of the 10 files; it is the modal value in this corpus, not an official reference string.

| # | prism:doi | prism:isbn | pageCount = pages | dc:title = Info Title | volume / number | publicationName | aggregationType | dc:source |
|---|---|---|---|---|---|---|---|---|
| 6 | ok | ok | ok | ok | 1 / 1 | expected | book | output.tex |
| 12 | ok | ok | ok | ok | 1 / 1 | expected | book | output.tex |
| 13 | ok | ok | ok | ok | 32 / 1 | Proceedings of the Conference on Pattern Languages of Programs, People, &amp; Practices 32 | journal | output.tex |
| 16 | ok | ok | ok | ok | — / — | expected | journal | output.tex |
| 22 | ok | ok | ok | ok | 1 / 1 | expected | book | main.tex |
| 24 | ok | ok | ok | ok | 1 / 1 | expected | journal | output.tex |
| 28 | ok | ok | ok | ok | 1 / 1 | expected | book | commissioned.tex |
| 29 | ok | ok | ok | ok | 1 / 1 | expected | book | output.tex |
| 36 | ok | ok | ok | ok | 1 / 1 | expected | book | MakingStories-paper.tex |
| 44 | ok | ok | ok | ok | 1 / 1 | PLoP'25, OCTOBER 1215, HILLSIDE. Copyright 2025 is held by the author(s) | journal | output.tex |

All ten also carry `dc:creator`, `CreatorContactInfo` (author contact details; values withheld here), `pdf:Keywords`, `prism:complianceProfile` "three", `dc:publisher` "Association for Computing Machinery", `xmpTPg:NPages` and a `dc:identifier` of the form `info:doi/<DOI>` that matches `prism:doi`.

## 6. Counts, with denominators

All counts are out of the **31** papers unless stated. [O] marks observed tool output; [I] marks inference.

### 6.1 By production technology [O]

| Production technology | Papers | Count (of 31) | Tagged | With bookmarks | Type-1-only fonts | Paper numbers |
|---|---|---|---|---|---|---|
| LaTeX | 14 | 14/31 | 0 | 12 | 12 | P06, P11, P12, P13, P16, P22, P23, P24, P25, P28, P29, P33, P36, P44 |
| Microsoft Word | 9 | 9/31 | 9 | 3 | 0 | P04, P10, P14, P20, P21, P26, P38, P39, P43 |
| macOS Quartz, Creator "Word" | 5 | 5/31 | 2 | 0 | 0 | P02, P09, P27, P45, P47 |
| macOS Quartz, no Creator | 2 | 2/31 | 0 | 0 | 0 | P15, P17 |
| Google Docs | 1 | 1/31 | 1 | 1 | 0 | P07 |
| **All** | **31** | **31/31** | **12** | **16** | **12** | |

LaTeX engines (of 14): pdfTeX 10, MiKTeX-pdfTeX 2, LuaHBTeX 2. Quartz = Producer "macOS … Quartz PDFContext". Word-engine variants: P14 (Creator is Acrobat PDFMaker), P43 (Producer names iLovePDF; its Arial object is the only non-embedded font in the corpus), P10 (no Producer).

### 6.2 By template family [I]

| Template family [I] | Evidence level | Papers | Count (of 31) | Paper numbers | Declared acmart versions |
|---|---|---|---|---|---|
| acmart, single column | D | 4 | 4/31 | P13, P16, P24, P44 | v2.14: P13, P24, P44; v2.16: P16 |
| acmart, two column | D | 6 | 6/31 | P06, P12, P22, P28, P29, P36 | v1.87: P28, P36; v2.08: P06; v2.16: P12, P22, P29 |
| LaTeX + hyperref only (legacy-style) | P | 4 | 4/31 | P11, P23, P25, P33 | — |
| Word-style | P | 15 | 15/31 | P04, P09, P10, P14, P15, P17, P20, P21, P26, P27, P38, P39, P43, P45, P47 | — |
| custom / unknown | U | 2 | 2/31 | P02, P07 | — |
| **All** | D 10 · P 19 · U 2 · **S 0** | **31** | **31/31** | | |

Evidence levels (§3.4): **S** source-confirmed, **D** declared by generator metadata, **P** plausible from fingerprints, **U** unknown. No paper reaches S. The family label of D rows is the generator's own claim about class and version; the class option is not revealed by it.

- **[O]** Ten papers name `acmart` and a version in their own Creator string (D): v1.87 (2022/10/18) in P28 and P36; v2.08 (2024/05/27) in P06; v2.14 (2025/05/30) in P13, P24 and P44; v2.16 (2025/08/27) in P12, P16, P22 and P29. P29 names v2.16 but reports pdfTeX 1.40.23 and hyperref 2021 v7.00m, older tools than P12, P16 and P22 (pdfTeX 1.40.27 or 1.40.28) that name the same acmart version; P28 and P36 report MiKTeX-pdfTeX 1.40.24 with hyperref 2022-11-13 v7.00u.
- **[O]** Four papers (P11, P23, P25, P33) are produced by LaTeX with hyperref and carry no acmart declaration: Creator "LaTeX with hyperref", pdfTeX 1.40.21 (P11, P23), 1.40.26 (P25) and 1.40.27 (P33).
- **[I, plausible, not confirmed]** Those four share a look (Nimbus Sans body at 9.5 pt, about 105 to 110 characters per line, asymmetric margins, "Categories and Subject Descriptors" instead of CCS, abbreviated "HILLSIDE" reference line) consistent with a legacy PLoP-customised ACM template. The legacy template and the Hillside author instructions were not reachable, so nothing was compared with source (§3.4).
- **[I, plausible]** Fourteen Word or Word-like papers (P02, P04, P09, P10, P14, P15, P17, P20, P21, P26, P27, P38, P39, P45) have nearly identical left and right margins (about 69.0 to 69.7 and 65.9 to 66.8 pt). Eleven use a Cambria family body, two (P14, P15) Calibri, and P02 NewCenturySchlbk. That fits one shared Word template, but no template file was available to compare. P43 and P47 (Cambria or Calibri; 72.0 pt margins) are Word-style outside that cluster, and P07 (Times New Roman 12 pt, Google Docs) is custom or unknown.
- **[I]** The single-column acmart papers (P13, P16, P24, P44) have margins of about 80 pt, as does `acmlarge`; the two-column ones are about 53.6 to 53.8 pt, as `sigconf` and `siggraph` (54 pt). `prism:aggregationType` is `journal` in the four single-column files and `book` in the six two-column ones, consistent with a journal-type versus a proceedings-type option. None of this proves the class option; the origin of the PRISM values is unproven (§3.4).

### 6.3 Features across the corpus [O]

| Feature [O] | Papers | Paper numbers | Note |
|---|---|---|---|
| PDF header 1.3 | 5/31 | P02, P09, P15, P17, P47 |  |
| PDF header 1.4 | 3/31 | P07, P27, P45 |  |
| PDF header 1.5 | 14/31 | P06, P11, P12, P13, P16, P23, P24, P25, P28, P29, P33, P36, P43, P44 |  |
| PDF header 1.6 | 1/31 | P14 |  |
| PDF header 1.7 | 8/31 | P04, P10, P20, P21, P22, P26, P38, P39 |  |
| PDF 2.0 | 0/31 | — | none of the 31 |
| Letter 612×792 pt | 28/31 |  |  |
| 630×810 pt | 2/31 | P11, P23 |  |
| A4 595×842 pt | 1/31 | P33 |  |
| Single-column body (heuristic) | 25/31 |  |  |
| Two-column body (heuristic) | 6/31 | P06, P12, P22, P28, P29, P36 |  |
| Type 3 font objects | 0/31 | — | 0 of 371 font objects |
| Fonts: all objects Type 1 | 12/31 | P06, P11, P12, P13, P16, P22, P23, P25, P28, P29, P33, P36 | all LaTeX |
| Fonts: all Type 1, embedded, ToUnicode, clean text | 9/31 | P06, P12, P13, P16, P25, P28, P29, P33, P36 |  |
| Papers with at least one non-Type-1 font object | 19/31 |  | Poppler classification |
| Papers with CID Type 0C font objects | 2/31 | P24, P44 | LuaHBTeX output; Poppler lists it apart from Type 1 |
| Papers with a non-embedded font | 1/31 | P43 | one object (Arial) |
| Papers with font objects lacking ToUnicode | 15/31 | P02, P04, P09, P10, P11, P15, P17, P20, P21, P23, P26, P38, P39, P43, P47 | 103 of 371 objects |
| Text extraction anomalies (either extractor) | 4/31 | P02, P11, P22, P23 | no U+FFFD, `(cid:`, private-use or empty-text pages anywhere |
| Tagged (MarkInfo Marked true and structure tree) | 12/31 | P04, P07, P10, P14, P20, P21, P26, P27, P38, P39, P43, P45 |  |
| Any link annotation | 28/31 |  | link /Contents on 0 links |
| Bookmarks (outline) | 16/31 | P06, P07, P10, P11, P12, P13, P14, P16, P22, P23, P24, P28, P29, P36, P43, P44 | 12/14 LaTeX, 3/9 Word, 0/7 Quartz, 1/1 Google Docs |
| Named destinations | 15/31 | P06, P07, P11, P12, P13, P16, P22, P23, P24, P25, P28, P29, P33, P36, P44 |  |
| /Lang set | 19/31 |  | en 18, en-US 1, unset 12 |
| DisplayDocTitle true | 18/31 | P04, P06, P07, P10, P12, P13, P16, P20, P21, P22, P24, P26, P28, P29, P36, P38, P39, P44 |  |
| /PageMode /UseOutlines | 12/31 | P06, P11, P12, P13, P16, P22, P23, P24, P28, P29, P36, P44 |  |
| /Tabs /S on every page | 8/31 | P07, P10, P14, P20, P21, P27, P43, P45 | not on the four tagged Word files P04, P26, P38, P39 |
| XMP packet | 21/31 | P04, P06, P10, P12, P13, P14, P16, P17, P20, P21, P22, P24, P26, P27, P28, P29, P36, P38, P39, P44, P45 |  |
| `pdfaid` conformance claim in XMP | 6/31 | P04, P26, P27, P38, P39, P45 | a claim, not verified |
| `pdfuaid:part` in XMP | 0/31 | — | none |
| Info /Title equals the official title | 15/31 |  | differs 5, absent 11 |
| Info /Subject present | 10/31 |  | the 10 acmart files (equals the CCS string) |
| Info /Keywords present | 0/31 | — | none; keywords live in XMP for the acmart files |
| Permission notice on page 1 | 31/31 |  |  |
| ISBN printed on page 1 | 31/31 |  | all `978-1-941652-22-0` |
| Printed DOI exactly `https://doi.org/10.64346/PLoP2025p<NN>` | 27/31 |  | deviations: P07 prints none; P23 mis-cased; P33 placeholder; P47 `http://` |
| ACM Reference Format on page 1 | 30/31 |  | absent in P02 |
| Reference-format year 2025 / 2026 / none (counts) | 16 / 13 / 2 |  | of 31; P43 has a custom reference format, P02 has none |
| CCS concepts | 11/31 | P06, P09, P12, P13, P16, P22, P24, P28, P29, P36, P44 |  |
| Categories and Subject Descriptors | 18/31 | P04, P07, P10, P11, P14, P15, P17, P20, P21, P23, P25, P26, P27, P33, P38, P39, P45, P47 |  |
| Neither | 2/31 | P02, P43 |  |
| Journal-style "Publication date" footer on every page | 3/31 | P13, P24, P44 | acmart journal-style footer |

Other observations:

- **No Type 3 fonts** in any of the 371 font objects (TrueType 199, Type 1 107, CID TrueType 48, CID Type 0C 17).
- **Type-1-only** papers are all LaTeX (12 of 14 LaTeX papers); the two LaTeX exceptions are the LuaHBTeX papers P24 and P44, whose fonts are CID Type 0C (and a few TrueType objects in P24). The Word, Quartz and Google Docs papers contain no Type 1 fonts at all.
- Fonts without ToUnicode appear in 15 papers: eight Word files (P04, P10, P20, P21, P26, P38, P39, P43), five Quartz files (P02, P09, P15, P17, P47) and the two LaTeX files made with pdfTeX 1.40.21 (P11, P23). P14, P27, P45, P07 and every acmart paper have no unmapped font.
- **Text extraction** is clean in 27 of 31 papers. P02 shows `Ê` (79 times) and `·` (49 times) in both extractors; P11 (112) and P23 (232) show ligature presentation forms in the MuPDF extraction only; P22 has 2 control characters in both. No `U+FFFD`, `(cid:`, private-use characters or empty-text pages occurred anywhere.
- **Tagging** is a Word (9 of 9), Google Docs (1 of 1) and partly Quartz (P27, P45; 2 of 7) feature; **no LaTeX paper (0 of 14) is tagged**. Across the 12 tagged files the structure trees hold 149 headings, 56 Figure elements (alt present 14, empty 5, none 37) and 61 Formula elements (alt present on all 61: P04 1 of 1, P38 11 of 11, P39 49 of 49). Two files (P27, P45) have one heading-level skip each.
- **Links**: 1,486 link annotations in 28 papers (399 external, 1,087 internal); P02, P09 and P47 have none. **No link carries `/Contents`** in any paper; in the tagged files every link has a `/StructParent`.
- **Bookmarks** occur in 12 of 14 LaTeX papers (all except P25 and P33), in 3 of 9 Word papers (P10, P14, P43), in the one Google Docs paper, and in none of the 7 Quartz papers. Counts range from 6 to 30 (median 13); depth 3 occurs only in P11 and P23. Named destinations (9 to 139 per file) occur in 15 papers, all but P07 produced by LaTeX.
- **Front matter**: permission notice 31 of 31; ISBN printed 31 of 31 and always exactly `978-1-941652-22-0` (split by a line wrap in P09, P14, P15 and P47, which is an extraction artefact until shown otherwise). The label is "Hillside ISBN" in 9 papers (P12, P13, P16, P22, P24, P28, P29, P36, P44), "ACM ISBN" plus "HILLSIDE" in P06 and bare "HILLSIDE" elsewhere (P25 prints it twice).
- **Reference lines on page 1** [O]: acmart default "In Proceedings of [the] 32nd Conference …" in 11 papers (P06, P12, P13, P16, P22, P24, P27, P28, P29, P36, P45; this includes the Word-made P27 and P45); abbreviated "HILLSIDE Proc. of Conf. on Pattern Lang. of Prog." in 11 (P04, P09, P11, P20, P21, P23, P25, P26, P33, P38, P39); spelled-out "HILLSIDE Proceedings of …" in 5 (P10, P14, P15, P17, P47); custom in 3 (P07, P43, P44); none in P02. Deviations inside the legacy style: P11 prints "32 (January 2026)", P23 "22 (October 2015)", P25 "1 (October 2025)", P33 "22 (October 2025)".
- **Years** [O]: the ACM Reference Format year is 2025 in 16 papers and 2026 in 13 (P06, P12, P13, P15, P16, P22, P24, P26, P28, P29, P36, P44, P47); none in P02 and P43. The copyright year is 2026 in 30 papers (P07 prints 2025; P44 prints both 2025 and 2026). The 2025 proceedings therefore do not follow one year convention.
- **acmart journal-style footers** [O]: P13, P24 and P44 print "Publication date" in the footer of every page (19, 15 and 9 pages). P13 prints "Vol. 32, No. 1, Article 13."; P24 and P44 print ", Vol. 1, No. 1, Article ." with empty macros. P44 also prints a timestamp footer ("… Page 1 of 1–9.") and omits the venue place name; P24 has a heading numbered "0 Definition".
- **Citation convention** (indicative regular-expression count): bracketed numeric in 12 papers (P06, P12, P13, P16, P20, P22, P23, P26, P28, P29, P33, P36); author–year in 9 (P04, P09, P10, P14, P17, P27, P38, P39, P47); none detected in 10 (P02, P07, P11, P15, P21, P24, P25, P43, P44, P45). There is no uniform convention.

### 6.4 veraPDF 1.30.4 outcomes: distribution [O]

| Validator profile | Compliant | Failed rules per paper (min / median / max) | Failed checks per paper (min / median / max) | Distinct failing rule IDs |
|---|---|---|---|---|
| UA-1 (`ua1`) | 0/31 | 4 / 8 / 11 | 5 / 1,273 / 33,082 | 27 |
| UA-2 (`ua2`) | 0/31 | 6 / 8 / 17 | 6 / 558 / 16,548 | 36 |

| Profile | Fewest failed checks (paper: checks; engine; tagged?) |
|---|---|
| UA-1 | P10: 5 (Microsoft Word; tagged); P21: 6 (Microsoft Word; tagged); P43: 11 (Microsoft Word; tagged); P20: 13 (Microsoft Word; tagged); P39: 96 (Microsoft Word; tagged) |
| UA-2 | P21: 6 (Microsoft Word; tagged); P20: 13 (Microsoft Word; tagged); P26: 15 (Microsoft Word; tagged); P27: 17 (macOS Quartz, Creator "Word"; tagged); P10: 18 (Microsoft Word; tagged) |

- **0 of 31** papers are compliant with either profile. **All 31 fail UA-2 §6.1-1** (file version shall be 2.0); no paper fails only that rule. This is expected for PDF 1.3 to 1.7 files and says nothing about whether the content could be made accessible.
- Across the 31 papers 27 distinct UA-1 rule IDs and 36 distinct UA-2 rule IDs fail; across all 34 PDFs audited (adding the front matter and the two Circle3 files) the counts are 31 and 43.
- The lowest failed-check counts belong to short, simple, tagged Word files. They are **not** accessibility exemplars: a low failed-check count measures what the validator tested and how large the file is, not whether a reader can use it.

### 6.5 Most frequent failing rules [O]

**UA-1** (ISO 14289-1:2014 profile). Rules failing in at least 3 papers:

| Rule ID | Papers failing (of 31) | Failed checks (all 31) | veraPDF description |
|---|---|---|---|
| `§7.18.5-2` | 28 | 1,486 | Links shall contain an alternate description via their Contents key as described in ISO 32000-1:2008, 14.9.3 |
| `§7.18.1-2` | 28 | 1,486 | An annotation (except Widget annotations or hidden annotations, or those having rectangle outside the crop-box) shall have either Contents key or an Alt entry in the encl… |
| `§5-1` | 21 | 21 | The PDF/UA version and conformance level of a file shall be specified using the PDF/UA Identification extension schema |
| `§7.1-3` | 20 | 40,893 | Content shall be marked as Artifact or tagged as real content |
| `§7.18.3-1` | 20 | 175 | Every page on which there is an annotation shall contain in its page dictionary the key Tabs, and its value shall be S |
| `§7.1-11` | 19 | 19 | The logical structure of the conforming file shall be described by a structure hierarchy rooted in the StructTreeRoot entry of the document catalog dictionary, as describ… |
| `§6.2-1` | 19 | 19 | The document catalog dictionary shall include a MarkInfo dictionary containing an entry, Marked, whose value shall be true |
| `§7.18.5-1` | 16 | 1,106 | Links shall be tagged according to ISO 32000-1:2008, 14.8.4.4.2, Link Element |
| `§7.1-10` | 13 | 13 | The document catalog dictionary shall include a ViewerPreferences dictionary containing a DisplayDocTitle key, whose value shall be true |
| `§7.2-34` | 12 | 44,926 | Natural language for text in page content shall be determined |
| `§7.1-8` | 10 | 10 | The Catalog dictionary of a conforming file shall contain the Metadata key whose value is a metadata stream as defined in ISO 32000-1:2008, 14.3.2. The metadata stream di… |
| `§7.3-1` | 8 | 42 | Figure tags shall include an alternative representation or replacement text that represents the contents marked with the Figure tag as noted in ISO 32000-1:2008, 14.7.2, … |
| `§7.1-9` | 5 | 5 | The Metadata stream in the document's catalog dictionary shall contain a dc:title entry, where dc is the recommended prefix for the Dublin Core metadata schema as defined… |
| `§7.5-1` | 4 | 8 | If the table's structure is not determinable via Headers and IDs, then structure elements of type TH shall have a Scope attribute |
| `§7.2-2` | 3 | 61 | Natural language in the Outline entries shall be determined |
| `§7.21.4.2-1` | 3 | 3 | If the FontDescriptor dictionary of an embedded Type 1 font contains a CharSet string, then it shall list the character names of all glyphs present in the font program, r… |
| `§7.2-33` | 3 | 4 | Natural language for document metadata shall be determined |

27 distinct rule IDs fail in at least one of the 31 papers; 10 of them fail in fewer than 3 papers (all rule IDs with descriptions: Appendix B).

**UA-2** (ISO 14289-2:2024 plus ISO 32005:2023 profile). Rules failing in at least 3 papers:

| Rule ID | Papers failing (of 31) | Failed checks (all 31) | veraPDF description |
|---|---|---|---|
| `§6.1-1` | 31 | 31 | The file version shall be 2.0, specified either in the header or as the value of the Version entry in the document's catalog dictionary |
| `§5-1` | 21 | 21 | The PDF/UA version of a file shall be specified in the value of the Metadata entry in the document catalog using the PDF/UA identification schema |
| `§8.2.2-1` | 20 | 40,893 | Content that is not considered real shall be an artifact |
| `§8.9.3.3-1` | 20 | 175 | Every page that includes an annotation shall contain a Tabs entry in its page dictionary in accordance with ISO 32000-2:2020, Table 31, and its value shall be A, W or S |
| `§8.2.1-1` | 19 | 19 | The logical structure of the conforming file shall be described by a structure hierarchy rooted in the StructTreeRoot entry of the document catalog dictionary, as describ… |
| `§6.2-1` | 19 | 19 | The document catalog dictionary shall include a MarkInfo dictionary containing an entry, Marked, whose value shall be true |
| `§8.8-2` | 15 | 1,054 | All destinations whose target lies within the current document shall be structure destinations |
| `§8.11.2-1` | 13 | 13 | The ViewerPreferences dictionary of the document catalog dictionary shall be present and shall contain at least the DisplayDocTitle key with a value of true, as described… |
| `§8.4.4-1` | 12 | 12 | The default natural language for content and text strings shall be specified using the Lang entry, with a non-empty value, in the catalog dictionary |
| `§8.11.1-2` | 10 | 10 | The Catalog dictionary of a conforming file shall contain the Metadata key whose value is a metadata stream as defined in ISO 32000-2:2020, 14.3. The metadata stream dict… |
| `§8.2.5.2-2` | 8 | 8 | The structure tree root shall contain a single Document structure element as its only child. The namespace for that element shall be specified as the PDF 2.0 namespace |
| `§8.2.5.14-1` | 8 | 10 | The Note standard structure type shall not be present in conforming documents unless role mapped to a structure element in the PDF 2.0 namespace |
| `§8.8-1` | 8 | 287 | All destinations whose target lies within the current document shall be structure destinations |
| `§8.2.5.28.2-1` | 7 | 37 | A Figure structure element shall have at least one of the following properties: a) an alternate description (Alt property), as specified in ISO 32000-2:2020, 14.9.3; b) a… |
| `§8.11.1-1` | 5 | 5 | The Metadata stream as specified in ISO 32000-2:2020, 14.3 in the document catalog dictionary shall contain a dc:title entry |
| `§8.2.5.25-1` | 4 | 76 | If Lbl structure elements are present, the ListNumbering attribute shall be present on the respective L structure element; in such cases the value None shall not be used |
| `§Table 5. StructTreeRoot-Document-1` | 3 | 3 | StructTreeRoot shall contain exactly one <Document> |
| `§Table 5. StructTreeRoot-Part-1` | 3 | 3 | StructTreeRoot shall not contain <Part> |
| `§Table 5. StructTreeRoot-Hn-1` | 3 | 11 | StructTreeRoot shall not contain <Hn> |
| `§8.2.5.2-1` | 3 | 3 | The structure tree root shall contain a single Document structure element as its only child, as specified in ISO 32000-2:2020, Annex L and ISO/TS 32005 |

36 distinct rule IDs fail in at least one of the 31 papers; 16 of them fail in fewer than 3 papers (all rule IDs with descriptions: Appendix B). `§8.8-1` and `§8.8-2` carry identical description text in this veraPDF profile; the report does not interpret the difference.

**Rule-to-feature relationships** [O] (checked by comparing the per-paper rule lists with the inspection data):

- The "not tagged" rules (UA-1 §7.1-11 and §6.2-1, UA-2 §8.2.1-1 and §6.2-1) fail in exactly the 19 untagged papers. The "content is neither artifact nor tagged" rules (UA-1 §7.1-3, UA-2 §8.2.2-1) fail in those 19 plus P07 (a tagged Google Docs file).
- `§5-1` (no `pdfuaid` identification) fails in exactly the 21 papers that have an XMP packet; none declares `pdfuaid:part`. The other 10 papers have no XMP packet and fail the metadata-presence rules instead (UA-1 §7.1-8, UA-2 §8.11.1-2).
- `/Lang` and title preferences: UA-1 §7.2-34 and UA-2 §8.4.4-1 fail in exactly the 12 papers with no `/Lang`; UA-1 §7.1-10 and UA-2 §8.11.2-1 fail in exactly the 13 papers without `DisplayDocTitle true`.
- Links: `/Contents` is missing on every link annotation (UA-1 §7.18.5-2 and §7.18.1-2 report the same 1,486 failed checks, one per link, in the 28 papers that have links). UA-1 §7.18.5-1 (links not tagged) fails in 16 papers (the untagged papers that have links). UA-1 §7.18.3-1 (pages with annotations lack `/Tabs /S`) fails in 20 papers.
- Destinations: UA-2 §8.8-2 fails in all 14 LaTeX papers and in P14; UA-2 §8.8-1, whose description text is identical, fails in P04, P07, P10, P20, P21, P38, P39 and P43. The two rules appear to be applied to different destination contexts; the report does not interpret the difference.

### 6.6 Info /Author and other metadata observations [O unless marked]

- **Info `/Author`** is absent in 16 papers. The other 15 fall into five groups (values hashed; **not published**): P10, P14, P20, P21 and P26 share one identical 14-character value that does not appear on the first page of any of them; P04, P38 and P39 share another (consistent with a common author; not an anomaly); P27 and P45 share another (likewise); P11, P23, P25 and P33 have an empty string; P43 has a unique value. [I] The first group looks like a template carry-over, with low confidence.
- **Info `/Title`** equals the official index title in 15 papers, differs in 5 and is absent in 11. The 5 differing values are a file-name-like string (P02), "Untitled" (P09), a short file stem (P27), a different workshop title (P45), and the original Word file name with ".docx" (P47).
- **Info `/Keywords`** is absent in all 31 papers. The ten acmart files carry keywords in XMP (`pdf:Keywords`, `dc:subject`) and the CCS string in Info `/Subject`.
- **XMP** exists in 21 papers; none declares `pdfuaid:part`. Six Word and Quartz papers (P04, P26, P27, P38, P39, P45) claim `pdfaid` conformance in XMP (part 3, level A in P04, P26, P38, P39; part 1, level A in P27 and P45); no PDF/A validation was run, so the claims are unverified.
- **acmart XMP audit (10 files)**: `prism:doi`, `prism:isbn`, `prism:pageCount`, `dc:title` and `dc:identifier` are correct in 10 of 10; `prism:volume` and `prism:number` are 1 and 1 in 8 files, 32 and 1 in P13 and absent in P16. `prism:publicationName` is the modal string in 8 of 10; P13 contains a literal `&amp;` and P44 holds the mangled text "PLoP'25, OCTOBER 1215, HILLSIDE. Copyright 2025 is held by the author(s)". `prism:aggregationType` is `journal` in 4 files (P13, P16, P24, P44) and `book` in 6. `dc:source` is `output.tex` in 7 files. All ten carry a `CreatorContactInfo` block (contact details; privacy-relevant; values withheld).

### 6.7 What is uncertain or missing [O]

- **Template family:** S = 0 of 31; 19 of 31 are P (plausible) and 2 are U (unknown); the 10 D rows rest on a Creator string. v2.14 acmart source (named by P13, P24, P44) was not inspected because no `v2.14` tag exists in the public repository.
- **Origin of `prism:*` XMP values** and of the `journal` versus `book` aggregation type: not found in the four acmart sources inspected.
- **Reading order and tag quality** were not assessed manually in any paper; the structure counts say what is present, not whether it is correct.
- **Correspondence and affiliation footnotes** were not tabulated across the corpus.
- **Visual review** is partial (§3.5).
- **Rights wording**: only presence of the permission notice, ISBN and DOI was checked; no legal assessment of the notice text.

## 7. Strongest exemplars by quality dimension

Basis: the tables above plus a visual review of the pages named (§3.5). "Strongest" means strongest **within these 31 papers** on that dimension; nothing here endorses a paper as a whole. [O] observed; [I] inference; visual remarks are subjective. Links open the official PDF at the page named (`#page=N`; viewer support varies).

| Dimension | Strongest 2025 example(s) | Why [O] | Limitations and what not to copy [O] |
|---|---|---|---|
| **Native single-column scholarly presentation (modern LaTeX)** | **P16** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/16-vranic.pdf#page=1), [p. 4](https://plopcon.org/proceedings/plop/2025/papers/16-vranic.pdf#page=4)); second, **P13** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/13-ureel.pdf#page=1), [p. 10](https://plopcon.org/proceedings/plop/2025/papers/13-ureel.pdf#page=10)) | acmart single column, Libertine 10.0 pt (P16) and 10.8 pt (P13), margins about 80 pt. P16 p. 1 has the cleanest hierarchy seen: title, authors, abstract, CCS and keywords, ACM Reference Format, then a footer block (affiliation footnote, permission notice, venue, copyright, "Hillside ISBN", DOI) with no journal-style footer. P16 p. 4 has a running head, a full-width screenshot with a numbered caption and run-in bold paragraph heads, all legible. P13 p. 10 shows a figure and a legible monospace code listing. | About 106 (P16) and 98 (P13) characters per line is long for 10 pt body text (typographic judgement, not a rule). P13 prints "Publication date" and "Vol. 32, No. 1, Article 13" on every page (journal-style footer). P16 p. 1 carries no page number (compare the 2026 instructions before copying). P24 and P44 are also single-column acmart but show empty-macro footers (below). |
| **Embedded Type 1 fonts, Unicode mapping, extraction; no Type 3** | **P16**, **P13**, **P28**, **P12**, **P29**, **P36**, **P06** (acmart) and **P25**, **P33** (legacy-style): nine papers are Type-1-only with every font embedded, a ToUnicode map and clean extraction | 0 Type 3 objects in the corpus (0 of 371). These nine have 5 to 15 Type 1 objects each, all embedded and mapped, with no `U+FFFD`, `(cid:` or control characters in either extractor. | P28 triggers a veraPDF parser warning for a duplicated `/ToUnicode` key (object 210). P22 is Type-1-only but has 2 control characters in the extracted text. P11 and P23 are Type-1-only but 6 objects each lack ToUnicode. P24 and P44 use CID Type 0C (LuaHBTeX), which Poppler lists apart from `Type 1`. "Type 1 only" is a Poppler classification, not a validator result; the 2026 requirement itself comes from the issue text and was not checked against PLoP 2026 instructions. |
| **Legacy LaTeX presentation** (plausibly the PLoP-customised ACM template; unconfirmed, §3.4) | **P25** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/25-arora.pdf#page=1)) and **P33** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/33-salah.pdf#page=1)) | LaTeX with hyperref only, 5 to 7 Type 1 objects, clean extraction, "Categories and Subject Descriptors", abbreviated "HILLSIDE" reference line, 47 and 20 links, 100 and 57 named destinations. They show what the older template produced in 2025 practice. | Neither has bookmarks, `/Lang` or XMP. P25 prints "HILLSIDE" twice and a reference line "1 (October 2025)". P33 is A4 and prints the placeholder DOI `PLoP2025pNN` and "22 (October 2025)". P11 and P23 (same family) have depth-3 outlines (22 and 15 items) but unmapped fonts, and P23 prints "22 (October 2015)" and a mis-cased DOI. |
| **Navigation: bookmarks, destinations, links** | **P28** (30 bookmarks, depth 2; 89 destinations; 95 links), **P22** (24; 139; 202) and **P06** (14; 115; 161). P16 (12; 44; 39) and P13 (21; 82; 40) are moderate | Bookmarks present in 16 of 31 papers (median 13); these three are the richest outlines and link sets in the corpus. P28 [p. 1](https://plopcon.org/proceedings/plop/2025/papers/28-vranic.pdf#page=1) and P22 [p. 1](https://plopcon.org/proceedings/plop/2025/papers/22-vranic.pdf#page=1) are the two-column examples. | No link in any paper carries `/Contents`; every LaTeX paper fails UA-2 §8.8-2 (destinations are not structure destinations); depth 3 occurs only in P11 and P23. P28's duplicated `/ToUnicode` and P22's control characters (above) apply. P22 is 16 MB and P28 1.2 MB for 19 and 8 pages. |
| **Publication metadata (Info and XMP)** | The ten acmart files; of them **P16** (no placeholder volume or number) and **P12**, **P22**, **P29** (and P06, P28, P36) with `aggregationType` `book` and the modal `publicationName` | `prism:doi`, `prism:isbn`, `prism:pageCount`, `dc:title` and `dc:identifier` are correct in 10 of 10. Info `/Subject` carries the CCS string and Info `/Title` matches the index title in all ten. XMP carries `pdf:Keywords`, `dc:publisher`, `xmpTPg:NPages`. | No file is faultless: 8 of 10 carry `prism:volume` 1 and `prism:number` 1 (P24 and P44 print the same "Vol. 1, No. 1" in their footers, so these look like acmart defaults [I]); P13 has a literal `&amp;` in `publicationName`; P44's `publicationName` is the mangled string quoted in §6.6; `aggregationType` is `journal` in P13, P16, P24 and P44; every acmart file exposes `CreatorContactInfo` (privacy angle); Info `/Keywords` is absent in all 31. |
| **Tagging and structure** | **No 2025 model.** LaTeX papers are 0 of 14 tagged. As illustrations of what rich tagging counts look like: **P04** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/04-reid.pdf#page=1)), **P38** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/38-reid.pdf#page=1)), **P39** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/39-reid.pdf#page=1)) | P04: 1,483 structure elements, 21 headings with no level skips, Figure alt 7 of 7, Formula alt 1 of 1, 159 of 159 links tagged. P38: 1,110 elements, 11 headings, Formula alt 11 of 11, 101 of 101 links tagged. P39: 840 elements, 15 headings, Figure alt 4 of 9 (5 empty), Formula alt 49 of 49, 39 of 39 links tagged. | All three fail UA-1 (5, 4 and 6 rules) and UA-2 (8, 7 and 8 rules). None has bookmarks or `/Tabs /S`; each has font objects without ToUnicode (P04: 12 of 17); their XMP claims `pdfaid` 3A, unverified. Link `/Contents` is missing in all. Reading order, heading correctness and alt-text quality were **not** assessed manually, so these counts are not an accessibility judgement. |
| **PDF/UA validation** | **None.** 0 of 31 pass UA-1 or UA-2 | The papers with the fewest failed checks are short tagged Word files (UA-1: P10 5, P21 6, P43 11, P20 13; UA-2: P21 6, P20 13, P26 15, P27 17, P10 18). | These are small files that the validator had little to check; they have no bookmarks, mostly unmapped fonts, and are not accessibility exemplars. No 2025 paper is a calibration point for UA-2 or for tagged LaTeX. |
| **Defects to avoid (negative examples)** | **P24** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/24-corneli.pdf#page=1)), **P44** ([p. 1](https://plopcon.org/proceedings/plop/2025/papers/44-ayloo.pdf#page=1)), P13, P33, P02 | P24 and P44 print "Vol. 1, No. 1, Article ." (empty macros) and a journal-style "Publication date" footer on every page; P24 has a "0 Definition" heading; P44 also has a timestamp footer, no place in its venue line and a custom copyright sentence. | These are observations of default or empty acmart macros leaking into the proceedings; they are the clearest examples of furniture that a proceedings build should suppress or fill. |

### 7.1 Which paper, or combination, best informs the Circle3 target condition [I]

- **No single paper fits.** P16 is the closest single reference for native single-column presentation, Type 1 fonts, Unicode mapping, navigation at moderate density, and DOI/ISBN metadata. P28, P22 and P06 show richer navigation. P25 and P33 show the legacy Type-1 baseline, but their template was not identified at source level. Tagging is the dimension where 2025 offers **no** exemplar for LaTeX and only Word-made illustrations that still fail both validators.
- **Combination for the target condition** [I]: P16 for page-level presentation and metadata (avoiding its `journal` aggregation type), plus P28 and P22 for navigation density, plus the **defects list** in the last row (journal footers, empty macros, placeholder DOIs, mangled `publicationName`). For tagging and PDF/UA the 2026 requirements and the validator output, not any 2025 paper, are the reference.
- Because 2025 practice differs from paper to paper (§6.3), it cannot waive a 2026 requirement. A published 2025 example is evidence of what happened, not permission.

## 8. Comparison with the Circle3 Academic candidate

Scope: the issue asks for a comparison with the latest Type 1 Academic prototype evidence (PR #86 comment 7528017961) and the latest integrated candidate "if available", with exact source revision and PDF bytes, or an explicit statement that they are unavailable. This section keeps three things apart: what was **inspected**, what was only **read about**, and what is **unavailable**. Personal names and contact details that appear in the candidate (reference-format line, running head, correspondence footnote, XMP creator) are not reproduced.

### 8.1 Evidence and provenance [O]

| Item | Status | Detail |
|---|---|---|
| Integrated candidate, Academic PDF `5-basil.pdf` | **Inspected** (same method as the corpus, §3) | 640,116 B; SHA-256 `d39e45b68b373031aa32b373256b6087d0469dcf06e82850ec78bf942efb55c1`; read with `git show` from the hosted review evidence, commit `e2cfdb1e0fd8098ee9866fc9d9021159aa5e34a2` (branch `pr-86-review-evidence`, path `structural-review/5-basil.pdf`), hash re-verified against the object |
| Integrated candidate, Author PDF `circle3-paper.pdf` | **Inspected** (author edition; not a PLoP deliverable, §8.5) | 4,209,266 B; SHA-256 `027a4037f57685a1e23d70a14af070e03734f97ab7d0b0f5522bfdcc45e38857`; same commit, path `structural-review/circle3-paper.pdf` |
| Source revision recorded for those PDFs | Read from `structural-review/paper-review-report.json` (SHA-256 `df3b93ba7a8d3ff5819e6c7c247b28e7a55d22c3627544b0e749e7b55ce9c798`) | `source_commit` `0efef64d19e6d32476f22b405282669da0798f38`, `dirty` false; both artifact hashes in that report equal the two hashes above; Academic `links` check status is `advisory`, all other recorded statuses `passed` |
| Hosted verification details | Read; **cross-checked** | `structural-review/verification-details.zip` (18,237 B; SHA-256 `ee7463b5740b9f0620e83bdf618d1e33d77c5975b096bf27ce109de2bd671663`), unpacked in scratch only. Its provenance files for both PDFs record `source_commit` `0efef64…`, `dirty` false, `tex_live_snapshot` 2026-12-08, a toolchain fingerprint, `pandoc 3.1.11.1`, `validator` "veraPDF 1.30.4", the engine (Academic: "pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026)"; Author: "LuaHBTeX, Version 1.24.0 (TeX Live 2026)"), and the file name and SHA-256 above. Its veraPDF JSON for the Academic PDF gives profile "PDF/UA-2 + Tagged PDF validation profile", compliant, 1,728 rules and 190,587 checks passed, 0 failed; for the Author PDF 1,728 rules and 164,423 checks passed, 0 failed. **The local re-run in this report (same bytes, same validator version) gives the same counts for both files.** The archive also holds a structural audit JSON per PDF and a local-verification log; these were used only to cross-check what is stated here |
| PR #86 head | Read-only (`git show`, `git grep`, `git diff`) | `609b424da12f859f74f8f1a234290ba23576673c` ("Simplify the Circle3 edition build contracts", 2026-12-09 16:40 -06:00). It is the **direct child** of `0efef64` (`git rev-parse 609b424^`); `git diff --stat` between them: 12 files, +125 / -220, touching `scripts/paper/builder.py`, `academic.py`, `accessibility.py`, `scholarly.py`, `plop.paper.config.yaml`, `scripts/common/paper_editions.py`, `scripts/README.md` and tests |
| PDFs for PR #86 head | **Unavailable.** No hosted PDF evidence exists for `609b424`; it was **not built here**; its output was **not inspected** | The 12-file delta is mostly build orchestration. Observed in it: the Academic `latexmk` call now passes `-norc` and `-pdflatex=pdflatex`; the expected XMP `dc:title` is now built from title plus subtitle; the title/subtitle moved in the config. Whether the output bytes or the properties below change was **not tested** |
| Earlier Type 1 prototype evidence (PR #86 comment 7528017961) | **Not re-inspected** | Probe bytes as quoted in that comment: UA-2 probe 641,009 B `24b45b8750fdfcc42c1b6602252112735b221030ca8ba077c7e0cb13503c6ba4`; UA-1 probe 636,635 B `e6b66fa40e3ac97c26792ee060223c895edbd496127385357fbbd2ff4e7907fb`; control 643,824 B `676541b5bd5c4cc92032d478f5abd92f26349ac4ed3d9129889dc3cd3f054b45`. The newer integrated candidate above supersedes them for this comparison |
| Integrated prototype description | Read | `structural-review/prior-prototype-description.md` (SHA-256 `312b32360b01b69cd629b6d4d4e353706bb570f55613f6498c5f82e894ce62bd`) describes the prototype at `ff561ad`; its hosted PDFs (archive commit `e557dbc4…`) were **not** downloaded. The same file records that live keyboard and screen-reader sign-off is open |
| Provenance caveat | Earlier read-only check; **not re-run in the final session** | The archive commit `e557dbc4…` and the Type 1 discovery commit `cb5ad143…` named in the PR #86 evidence did not share a merge base with `ff561add…` in the history available at that time; only `3f647ad` was confirmed as an ancestor. Treat the prototype lineage as unconfirmed until the owner confirms it |

### 8.2 Candidate against P16 and the corpus [O]

All candidate values are from `5-basil.pdf` (source `0efef64`); P16 is the closest 2025 single-column exemplar (§7). "Corpus" is the 31 papers.

| Dimension | Circle3 Academic candidate | P16 | Corpus (31) |
|---|---|---|---|
| Engine and class | pdfTeX 1.40.29; Creator "LaTeX with acmart 2026/11/24 v2.22 … hyperref 2026-12-01 v7.01u" | pdfTeX 1.40.27 (TeX Live 2025); acmart 2025/08/27 v2.16, hyperref 2025-05 | LaTeX 14; acmart declared in 10 (v1.87, 2.08, 2.14, 2.16) |
| PDF version | **2.0** | 1.5 | 1.3 to 1.7; none 2.0 |
| Pages, size | 20, Letter | 9, Letter | 3 to 30; Letter in 28 |
| Layout | one column; LinLibertineT 10.0 pt; median 99 characters per line; margins 80.7 / 79.6 pt | one column; LinLibertineT 10.0 pt; 106; 80.7 / 79.3 | 25 single-column, 6 two-column |
| Fonts | 10 objects, all Type 1, all embedded, all with ToUnicode; 0 Type 3 | 8 Type 1, embedded, mapped | 371 objects; 0 Type 3; 1 not embedded; 12 papers Type-1-only |
| Text extraction | clean in both extractors; no image-only or empty pages | clean | 27 of 31 clean |
| Tagging | Marked true; 2,074 structure elements; 56 RoleMap entries | not tagged | 12 of 31 tagged; LaTeX 0 of 14 |
| Headings | 127 (H1 7, H2 9, H3 46, H4 65), no level skips | n/a | 149 across the tagged papers; 1 skip each in P27 and P45 |
| Formula, Figure | 11 Formula, **0 with Alt**; no Figure | n/a | Formula 61, all with Alt; Figure 56 (alt 14, empty 5, none 37) |
| Links | 40 (19 external, 21 internal); all have `/StructParent`; none has `/Contents`; `/Tabs /S` on 20 of 20 pages | 39 (9 / 30); not tagged; no `/Tabs` | 1,486 links in 28 papers; none has `/Contents`; `/Tabs /S` in 8 papers |
| Navigation | 17 bookmarks (depth 2); 344 named destinations | 12 (depth 2); 44 | bookmarks in 16 of 31 (max 30); named destinations in 15 (max 139) |
| `/Lang`, DisplayDocTitle, PageMode | `en`, true, `/UseOutlines` | `en`, true, `/UseOutlines` | `en` 18, `en-US` 1, unset 12; true 18; `/UseOutlines` 12 |
| XMP | 28 properties; `pdfuaid:part` 2, `pdfuaid:rev` 2024; `pdfd:declarations`; `prism:aggregationType` `book`; `prism:doi`, `prism:isbn`, `prism:pageCount` present and matching page 1 and the config; `dc:creator` present (value not published); no `dc:identifier`, `dc:publisher`, `CreatorContactInfo`, `prism:volume`, `prism:number`, `xmpTPg:NPages`, `pdf:Keywords` | 31 properties; `aggregationType` `journal`; no `pdfuaid`; volume and number absent | XMP in 21 of 31; `pdfuaid` in 0 |
| Info dictionary | Title equals XMP `dc:title`; Subject is the CCS string; Keywords present; Author present (value not published) | Title matches; Subject is the CCS string; no Keywords; no Author | Title matches 15, differs 5, absent 11; Subject 10; Keywords 0; Author absent in 16 and present in 15 (values hashed, §6.6) |
| Page-1 furniture | CCS line; keywords; ACM Reference Format in the acmart default style with year **2027**; permission notice; venue line; "© 2027 Copyright held by the owner/author(s)."; "Hillside ISBN 978-1-941652-24-4"; DOI URL; a correspondence footnote; a page number; **no** journal-style footer | same pattern with "© 2026"; no page number | permission notice 31 of 31; ISBN 31 of 31; DOI form 27 of 31; reference-format year 2025 in 16, 2026 in 13 |
| veraPDF 1.30.4, UA-2 profile | **Pass**: 0 failed rules; 1,728 rules and 190,587 checks passed; exit status 0 (the hosted run on the same bytes reports the same counts, §8.1) | Fail: 7 rules, 516 checks | **0 of 31 pass** |
| veraPDF 1.30.4, UA-1 profile | **Fail**: 5 rules, 93 checks (101 rules and 126,783 checks passed) | Fail: 8 rules, 589 checks | **0 of 31 pass** |

The five candidate UA-1 failures, by veraPDF rule ID (descriptions in Appendix B): §7.7-1 ×11 (mathematical expressions need `Alt` or `ActualText`); §7.18.5-2 ×40 (links without a `/Contents` description); §7.18.1-2 ×40 (annotations with neither `/Contents` nor an `Alt` in the enclosing structure element); §5-2 ×1 (`pdfuaid:part` must name the part of the standard that the file conforms to, here Part 1); §6.1-1 ×1 (file header must be 1.0 to 1.7). The last two are the expected consequence of declaring PDF/UA-2 in a PDF 2.0 file [I]. UA-2 raised none of these five findings, including the formula and link-description ones.

### 8.3 What the candidate's own verifier checks at PR head `609b424` [O]

Read-only reading of `scripts/paper/accessibility.py`, `scripts/paper/academic.py` and a `git grep` of `scripts`, `tests` and `.github` (excluding the vendored acmart) at that commit.

| Property | Checked at head? | Where |
|---|---|---|
| PDF/UA validator and profile | **UA-2 only.** Runs veraPDF with `--flavour ua2`; requires the profile name "PDF/UA-2 + Tagged PDF validation profile", compliant, 0 failed rules and 0 failed checks. No UA-1 run. No match for `ua1`, `pdfua`, `ua-1` or `pdfuaid` | `accessibility.py:16, 39-58` |
| Marked PDF 2.0, `/Lang` equal to the config, non-empty outline | Yes (outline: existence only) | `accessibility.py:209-216` |
| Required structure roles, named Abstract and rights elements (Academic) | Yes | `accessibility.py:118-138` |
| Page content marked as real content or artifact | Yes | `accessibility.py:73-102` |
| Links: `/Tabs /S`, `/StructParent`, structure destination for GoTo | Yes | `accessibility.py:103-115` |
| Figure descriptions | Author edition only, compared with a reviewed source collection; the Academic edition has no Figure and no equivalent check | `accessibility.py:130` |
| XMP properties against the config | Yes | `accessibility.py:155-198` |
| Fonts embedded and Unicode-mapped, no Type 3 (both editions); **Type 1 only** and Letter on every page (Academic) | Yes; the Type 1 test is a **literal** match on the `pdffonts` "Type 1" column | `accessibility.py:200-206`; `academic.py:170-180` |
| Page-1 front matter strings, generic journal furniture rejected | Yes: CCS line, venue line, reference-format fragments, correspondence line, copyright, `Hillside ISBN`, DOI; rejects "Publication date:" and "Vol. 1, No. 1" | `academic.py:183-202` |
| U+FFFD in extracted text | Yes | `accessibility.py:228` |
| Formula `Alt` or `ActualText` | **No.** `ActualText` appears nowhere in scripts, tests or workflows | `git grep` |
| Link `/Contents` | **No** | `git grep` |
| DisplayDocTitle | No direct check. It is set by `scripts/template.tex:95` (`pdfdisplaydoctitle=true`) and by the vendored acmart; UA-2 rule §8.11.2-1 covers it indirectly, so this is **not** a gap | `git grep` |
| Info and XMP title or subject agreement; blank or image-only pages | **No** (the Academic candidate has no image-only page; the Author edition has ten, §8.5) | `git grep`, code reading |
| Reading order, quality of alternative text, usability | Cannot be machine-checked; manual sign-off is recorded as open | PR #86 evidence text |

The Academic Type 1 gate rejects any `pdffonts` row that is not literally "Type 1". Two 2025 papers (P24, P44) are LuaHBTeX output with CID-keyed Type 0C fonts, which that gate would reject even though they embed fonts, map Unicode and use no Type 3 (§9, recommendation 2). The Academic build selects pdfLaTeX, so the candidate itself passes.

An organiser-provided "Hillside DOI patch" is downloaded at build time and pinned by SHA-256 (`academic.py:17-19, 119-124`; `scripts/README.md:114` records that redistribution permission is still to be confirmed). That patch was **not** retrieved or compared with the 2025 PDFs in this research. Doing so is the most direct route from "plausible" to "confirmed" for the Hillside furniture of the acmart family (§6.2, §10).

### 8.4 Reading the comparison [I]

- **Presentation and fonts.** The candidate matches P16's single-column geometry and font family and meets the Type 1, embedded and Unicode-mapped condition with no exceptions. No 2025 paper combines Type-1-only fonts, tagging, PDF 2.0 and a validator pass. The corpus therefore cannot confirm or relax the tagging and UA-2 goals.
- **Where 2025 practice is stronger.** The tagged 2025 papers show Formula alternative text on all 61 of their Formula elements (candidate: 0 of 11), and four 2025 papers (P10, P21, P43, P20) fail fewer UA-1 checks than the candidate's 93. These are small counts and the papers are not accessibility exemplars (§6.4), so this supports a Formula-alternative-text policy question, not a claim that those papers are better.
- **Where the candidate is stronger.** All 40 links are tagged and ordered; every page has `/Tabs /S`; `/Lang`, DisplayDocTitle and an outline are present; metadata is typed as `book` and contains no placeholder volume, number, article or publication-date furniture. Among the ten 2025 acmart files, four are typed `journal` (P13, P16, P24, P44), nine carry `prism:volume` and `prism:number` (eight of them 1 and 1), and three print a journal-style "Publication date" footer on every page (P13, P24, P44) (§6.6, §7).
- **Front matter to confirm.** The year printed in the reference format and copyright line is `proceedings.year: "2027"` in `scripts/plop.paper.config.yaml` (also `© 2027`), while the conference is PLoP 2026. In 2025 the corresponding strings were mixed: copyright 2026 in 30 of 31 and the reference-format year 2025 in 16 and 2026 in 13. The 2027 value is therefore consistent with one 2025 pattern, but it is **unverified against any official PLoP 2026 source**. The same applies to the ISBN, DOI pattern and venue strings, which were taken from the config and were not checked against official 2026 material. The reference line reads "ACM, New York, NY, USA", which is the acmart default used by 11 of the 31 papers in 2025 (§6.3); 11 other 2025 papers print an abbreviated "HILLSIDE Proc." line and 5 a spelled-out "HILLSIDE Proceedings of" line there instead.

### 8.5 Author edition `circle3-paper.pdf` (context only) [O]

It is the authors' own edition from the same manuscript and is **not** a PLoP deliverable, so the 2026 PLoP font and furniture requirements do not apply to it; it is included only because it shares sources with the Academic edition.

- LuaHBTeX 1.24.0, PDF 2.0, 51 pages, Letter; 8 font objects (6 CID TrueType, 1 CID Type 0C, 1 Type 1), all embedded and Unicode-mapped; 0 Type 3.
- 2,068 structure elements; 129 headings with 1 level skip; 12 Figure elements, all with `Alt`; 10 Formula elements with no `Alt`.
- 125 bookmarks (depth 3); 362 named destinations; 63 links, all tagged; `/Tabs /S` on 51 of 51 pages; NotoSans 10.9 pt, median 91 characters per line.
- veraPDF: UA-2 **pass** (164,423 checks passed); UA-1 **fail** (7 rules, 159 checks): §7.18.5-2 ×63, §7.18.1-2 ×63, §7.1-5 ×20 (non-standard structure types not mapped in the role map), §7.7-1 ×10, §7.4.2-1 ×1 (the heading-level skip), §6.1-1 ×1, §5-2 ×1.
- **Ten of 51 pages (6, 7, 15, 23, 30, 32, 36, 37, 42, 47) are image-only**: one 768 by 512 image each and no extractable text (`pdfimages -list`, empty extracted text). Alternative text of those images was not examined here, so whether they are conveyed accessibly is **unverified**. A per-page text-coverage check would detect this class of page.

### 8.6 Visual review of the candidate (subjective) [O/I]

Pages 1 and 4 of `5-basil.pdf` were viewed at 80 dpi. Page 1 is structurally close to P16 page 1 (title block, abstract, CCS, keywords, reference format, footer block) and adds a page number; page 4 has a running head, page number, run-in italic sub-sub-headings and bullets, and looks legible and uncluttered. Page 10 and the other pages were not viewed in detail. This is a judgement on two pages and not a typographic assessment of the whole document.

## 9. Implications for Circle3's quality standard and definition of done

Convention: **[O]** observation (tool output or a fact read from a file), **[I]** inference (reasoning from observations; can be wrong), **[R]** recommendation. Every recommendation is a decision for the owner and Lumen; nothing here changes the repository, the manuscript, a workflow or a requirement. "2026 requirement" below means what the issue text states (embedded Type 1 fonts and no Type 3 as explicitly required by PLoP 2026); the official PLoP 2026 author instructions were not consulted (§10).

### 9.1 Observations [O]

1. **Fonts.** 371 font objects, 0 Type 3, 1 not embedded (P43). Twelve papers are Type-1-only (all LaTeX); the other 19 each contain at least one TrueType, CID TrueType or CID Type 0C object (§6.3). The 17 CID Type 0C objects occur only in the two LuaHBTeX papers (P24, P44).
2. **Unicode.** 103 font objects in 15 papers have no ToUnicode map (Word 8 papers, Quartz 5, two pdfTeX 1.40.21 LaTeX papers); none of those 15 is an acmart paper; P02 has 79 `Ê` and 49 `·` characters in extracted text; P11 and P23 show ligature presentation forms in one extractor only; P22 has 2 control characters (§6.3).
3. **Tagging and versions.** Tagged 12 of 31 (LaTeX 0 of 14); no PDF 2.0 file; no `pdfuaid` declaration; 0 of 31 pass PDF/UA-1 or UA-2 in veraPDF 1.30.4 (§6.4, §6.5).
4. **Navigation.** Bookmarks in 16 of 31, named destinations in 15 (all LaTeX plus Google Docs), 1,486 links, none with `/Contents`; `/Tabs /S` in 8 papers (§6.3).
5. **Furniture and metadata.** The permission notice and the Hillside ISBN are on page 1 of all 31; the year in the reference format is 2025 in 16 and 2026 in 13 papers, and the copyright year is 2026 in 30; three single-column acmart papers print a journal-style volume and article line and a "Publication date" footer (P24 and P44 with the empty macro `Vol. 1, No. 1, Article .`, P13 with `Vol. 32, No. 1, Article 13.`); four papers deviate from the expected DOI form (P07 prints none, P23 is mis-cased, P33 prints a placeholder, P47 uses `http://`); one acmart paper has a literal `&amp;` in XMP `publicationName`; the acmart XMP aggregation type is `journal` in four papers and `book` in six; Info `/Keywords` is absent everywhere; Info `/Title` differs from the index title in 5 of 20 Info titles (§5, §6.6, §7).
6. **Circle3 candidate (source `0efef64`).** PDF 2.0, 10 Type 1 fonts (all embedded and mapped), tagged with 2,074 elements, 127 headings without skips, 40 tagged links, 17 bookmarks, UA-2 pass, UA-1 fail (5 rules, 93 checks), 11 Formula elements without `Alt`, 40 links without `/Contents` (§8.2).
7. **Verifier scope at PR head `609b424`.** UA-2 only; Type 1 literal match on `pdffonts`; no Formula `Alt`/`ActualText` check, no link `/Contents` check, no Info versus XMP agreement check, no per-page text-coverage check (§8.3). PDFs for that head were not built or inspected.
8. **Author edition.** Ten of 51 pages are image-only with no extractable text (§8.5).
9. **Validator behaviour.** veraPDF parsed P28 with a "duplicated key /ToUnicode" warning and still reported rules. UA-2 §6.1-1 fails every PDF below version 2.0. UA-2 does not currently flag missing Formula `Alt` or missing link `/Contents` in the candidate, which UA-1 does (§8.2).

### 9.2 Inferences [I]

1. **2025 is a defects list, not a bar.** No 2025 paper combines Type-1-only fonts, tagging, PDF 2.0 and a validator pass, so the corpus offers no calibration for the tagging and UA-2 goals. Its value is in the specific defects it exposes.
2. **No waiver precedent.** That 12 papers are Type-1-only and 0 use Type 3 shows the Type 1 condition is attainable with ordinary pdfTeX and acmart workflows (nine of the twelve are also fully mapped and clean). That 19 papers contain other font types does not show that 2026 would accept them; 2025 practice cannot establish permission to waive a requirement.
3. **The journal-style furniture in P13, P24 and P44 looks like acmart journal-format output that was not suppressed** (empty or filled `Vol., No., Article` macros, "Publication date" footers, `journal` aggregation type, placeholder volume and number in XMP); moderate confidence, since no 2025 source was inspected. P16 shows that a single-column acmart PDF can be produced without that footer. The candidate's furniture check (§8.3) already targets this class. The origin of the PRISM XMP values in the 2025 files is unproven: none of the four acmart sources checked sets them (§3.4).
4. **A UA-2 pass is a necessary, not a sufficient, accessibility statement.** The candidate passes UA-2 while its formulas have no `Alt` and its links have no `/Contents`; alternative-text adequacy, reading order and screen-reader behaviour are outside any machine check.
5. **UA-1 as an extra gate would conflict with the UA-2 declaration.** Two of the five candidate UA-1 failures (`pdfuaid:part`, file header) follow from declaring Part 2 in a PDF 2.0 file, so a UA-1 pass is not reachable by the same file. Whether the Formula and link findings matter independently is a scope decision, not a technical one.
6. **A literal "Type 1" check is stricter than the stated requirement may intend.** LuaHBTeX output (P24, P44) is embedded and mapped, with no Type 3, but contains CID Type 0C objects, which a literal check would reject. Whether such output is acceptable depends on how PLoP 2026 defines "Type 1"; the pdfLaTeX Academic build is unaffected.
7. **Metadata in 2025 was left mostly to the toolchain**, so inconsistencies (reference-format year, DOI form, aggregation type, placeholder volume and number, `&amp;`) were evidently not caught by any process, and the same drift is possible in 2026 unless strings are checked against an official source.

### 9.3 Recommendations [R]

These are options for the owner; none was applied. "Owner decides" marks places where an editorial, operating or policy choice is needed.

| # | Recommendation | Basis |
|---|---|---|
| R1 | **Keep the 2026 font requirement as stated.** Do not relax it because some 2025 papers had other font types. Keep embedded, Unicode-mapped and no Type 3 in the definition of done. | I2; O1 |
| R2 | **Define "Type 1" operationally** in the standard: either literal `pdffonts` "Type 1" (current Academic gate) or an explicit list that also covers CID-keyed Type 1 (CID Type 0C) if PLoP 2026 permits it. Owner decides after confirming the PLoP 2026 wording. | I6; O1, O7 |
| R3 | **Keep recording validator evidence precisely** in the definition of done: validator and version, profile name, passed and failed rule and check counts, the rule IDs of any failure, the source commit and the file hash, and a note that the result is machine validation only. The hosted evidence for `0efef64` already carries these (§8.1: validator version, profile name, 1,728 rules and 190,587 checks passed, source commit, TeX Live snapshot, toolchain fingerprint, hash), whereas the summary `paper-review-report.json` itself holds only statuses and hashes; making the field list explicit in the standard keeps it from being lost. | O9; I4; §8.1 |
| R4 | **Decide a policy for Formula alternative text** (`Alt` or `ActualText`) in the Academic edition, which has 11 Formula elements without either; then decide whether to check it. UA-2 does not flag it today; UA-1 §7.7-1 does. Owner decides. | O6; I4, I5 |
| R5 | **Decide whether link `/Contents` descriptions are in scope** (40 links; UA-1 §7.18.5-2 and §7.18.1-2) and, separately, whether to add a UA-1 informational run, accepting that two rules will always fail for a PDF 2.0 file that declares Part 2. Owner decides; a documented decision either way is more useful than silence. | O6; I5 |
| R6 | **Consider a per-page text-coverage check** (every page has extractable text or is deliberately image-only with a description). Relevant to the Author edition (10 pages), not the Academic edition. | O8 |
| R7 | **Consider an Info versus XMP agreement check** for title and subject, and keep Info keywords consistent with XMP. Low priority: the candidate already agrees, and 5 of 20 Info titles differ in 2025. | O5 |
| R8 | **Keep metadata hygiene checks** that mirror the 2025 defects: aggregation type `book`; no literal `&amp;`; no `Vol.`, `No.`, `Article` or "Publication date" furniture (already checked at `academic.py:201-202` for "Publication date:" and "Vol. 1, No. 1"; a footer such as "Vol. 32, No. 1, Article 13." would be caught only through its accompanying "Publication date:" text); consistent "Hillside ISBN" label; ISBN, DOI and venue strings agree between page 1, XMP and the config. | O5; I3, I7 |
| R9 | **Confirm the year, ISBN, DOI pattern and venue strings against official PLoP 2026 material** before publication. The candidate prints 2027 for the reference-format year and copyright, from `proceedings.year`; this is unverified. The 2025 corpus itself is inconsistent here (§8.4), so it is not evidence either way. Owner decides. | O5; §8.4 |
| R10 | **Decide the XMP extras** the acmart files carry and the candidate lacks (`dc:identifier`, `dc:publisher`, `pdf:Keywords`, `xmpTPg:NPages`, `prism:volume`/`prism:number`) according to what the publisher's ingest needs (ask the organisers). Note the privacy angle of `CreatorContactInfo`, which every 2025 acmart file exposes. | O5 |
| R11 | **Retrieve and compare the organiser's Hillside DOI patch** (`academic.py:17-19`) with the 2025 PDFs' front matter, as the most direct route to a source-level template identification, subject to its redistribution status (`scripts/README.md:114`). | §6.2, §8.3 |
| R12 | **Keep manual accessibility sign-off separate and open**: keyboard and screen-reader review, reading order, alternative-text adequacy. A UA-2 pass must not be reported as accessibility. | I4; PR #86 evidence |
| R13 | **Re-verify these gap findings on the latest hosted PDF evidence** once the PR #86 head has a Paper Preview build; the findings above are for source `0efef64`. | §8.1 |

### 9.4 Reasons to change nothing, or to hold back

- The candidate already meets what 2025 never achieved together: Type-1-only fonts, PDF 2.0, tagging, bookmarks, tagged links and a UA-2 pass. Chasing 2025's practice would move it away from its goals.
- Recording validator evidence (R3) is already practised in the hosted evidence, so that item is a documentation point, not a gap.
- Several gaps (Formula alternative text, link `/Contents`) are UA-1 findings that UA-2 does not raise; adding them as gates is a policy decision with real cost and ongoing maintenance, and the quality stance says "A passing score is evidence, not a substitute for human judgment" (`.github/QUALITY.md`, Our Stance, first bullet).
- The corpus contains no UA-2 or tagged-LaTeX exemplar, so no 2025 paper can calibrate a new threshold.
- The 2026 requirements here come only from the issue text; the official PLoP 2026 instructions were not consulted, so every proposed gate is provisional.
- The PR #86 head has changed since the evidence was produced and has no hosted PDF evidence, so a gap seen at `0efef64` may already be addressed or changed.
- Machine heuristics (columns, margins, characters per line, citation style) in this report are indicative only and should not become hard gates.

## 10. Reproduction, restrictions and limitations

### 10.1 How to reproduce

1. **Corpus.** Open the official index `https://plopcon.org/proceedings/plop/2025/index.html`. The index itself lists no PDF links; each paper page links `papers/<stem>.pdf`, and the PDF URL is `https://plopcon.org/proceedings/plop/2025/papers/<stem>.pdf` (§2.2 lists all 31 stems; the proceedings front matter is `PLoP2025ProceedingsFrontmatter.pdf` in the same directory). Download the 32 files with any HTTP client from a machine that can reach `plopcon.org`.
2. **Integrity check.** Compare the SHA-256 and size of every file with Table A2 (§2.3). The files were served with `Last-Modified` dates between 2026-04-11 and 2026-09-05 and retrieved on 2026-12-09; if the server has changed since, the hashes above are the reference and any difference must be treated as a different corpus state, not as an error in the tables.
3. **Tools.** Install the versions in §3.2. veraPDF 1.30.4 is installed from the Maven Central installer whose SHA-256 is given in §3.2.
4. **Run.** Use the commands in §3.3 on each PDF. The scripts in Appendix D automate this: `run_verapdf.sh` (68 validator runs), `inspect_pdf.py` (one JSON file per PDF), `summarize_vera.py`, `citations.py`, and the table generators `make_report.py`, `make_compact.py` and `make_counts.py`. They are scratch tooling, not repository tooling, and nothing in the repository depends on them.
5. **Compare.** Regenerate the tables and compare them with §4 to §6 and the appendices. Counts to check first: engines 14 / 9 / 7 / 1 (§6.1); 371 font objects with 0 Type 3 (§6.3); tagged 12 of 31 (§6.3); 0 of 31 pass either profile (§6.4).
6. **Circle3.** The candidate PDFs are in the hosted review evidence (commit `e2cfdb1e0fd8098ee9866fc9d9021159aa5e34a2`, path `structural-review/`); their SHA-256 values are in §8.1, together with the hosted verifier outputs (`structural-review/verification-details.zip`) that the local veraPDF re-run reproduces. The verifier statements in §8.3 can be reproduced with `git show` and `git grep` at commit `609b424da12f859f74f8f1a234290ba23576673c`.

Two inputs are deliberately **not** published: the raw index scrape and the extracted page-1 text. Both contain personal names (working-group leaders and authors). The published tables carry group names without leaders, paper numbers and titles, and `make_report.py` reads the private scrape for the group names, so a reader reproducing that one step must re-scrape the index (§2.1 gives the group sizes to check against).

### 10.2 Network and validator restrictions met

- The sandbox shell could not resolve `plopcon.org`, `hillside.net`, `acm.org`, the CTAN hosts or `software.verapdf.org`; `api.github.com` was blocked; the fetch tool could not reach `plopcon.org`. Reachable: github.com, `raw.githubusercontent.com`, Maven Central, PyPI, the package mirrors, and the origin repository.
- The only route to `plopcon.org` was the Playwright browser, which is why retrieval was done through it (§3.1). The hashes in Table A2 were computed in the browser and independently recomputed in the sandbox on the reassembled bytes: 32 of 32 matched. veraPDF came from Maven Central rather than the project's own site, with a recorded installer hash.
- Validators used: veraPDF 1.30.4 only, with its `ua1` and `ua2` profiles. No PAC, Acrobat accessibility checker, Matterhorn protocol workflow or screen reader was available or run.
- PDF/UA-1 and PDF/UA-2 results come from one validator version and one profile build; the rule IDs and descriptions are as that build reports them (Appendix B). Different validator versions can report different rule sets, and UA-2 rules §8.8-1 and §8.8-2 have identical description text in this build, so the difference between them must not be interpreted.

### 10.3 Limitations [O unless marked]

- **Machine validation only.** No manual accessibility assessment, no reading-order or tab-order review in a real reader, no alternative-text quality review. A tagged flag, a structure tree or a validator pass is never read as accessibility in this report.
- **Template identification is inferred.** 0 of 31 are source-confirmed; ten are "declared" (Creator names acmart and a version), 19 "plausible", 2 "unknown" (§3.4). acmart v2.14, named by three papers, could not be compared with source. The Hillside author instructions, the legacy PLoP-customised template and the organiser's Hillside DOI patch (§8.3) were not retrieved. Earlier public-source searches found nothing, but the exact query strings were not retained. The origin of the PRISM XMP values in the acmart files is unproven.
- **Heuristics are indicative.** Layout (columns, margins, characters per line), citation convention and furniture detection are regular-expression and geometry heuristics on extracted text (§3.5); they were not validated against a ground truth.
- **Font classification is Poppler's** (`pdffonts`), not a validator's; "Type 1" does not distinguish CID-keyed Type 1 from simple Type 1 beyond Poppler's labels.
- **Circle3 evidence is a snapshot.** The candidate PDFs were built at `0efef64`; the PR #86 head is `609b424`, one commit later, and has no hosted PDF evidence. It was not built here, so its PDFs were not inspected and nothing in §8 is claimed for it beyond the code reading in §8.3. The earlier prototype probes (PR #86 comment 7528017961) and the hosted PDFs of the `ff561ad` prototype were not re-inspected. The prototype-lineage caveat in §8.1 was not re-run in the final session.
- **2026 requirements come only from the issue text.** The official PLoP 2026 author instructions were not consulted; nothing here decides what PLoP 2026 requires.
- **Corpus state.** The 31 papers are the files served on 2026-12-09; several carry `Last-Modified` dates well after the conference, so they may differ from the printed or digital-library versions. Page 1 of each paper was audited for furniture; deeper pages were audited only through the automated checks.
- **Visual review is subjective and partial.** Four contact sheets of all 31 first pages and detail renders of the pages named in §3.5. P25, P33, P38, P39 and P28 were seen only at contact-sheet resolution. No renders are published, to avoid redistributing third-party pages.
- **Not examined:** the 11 IRW session entries on the index (description only, no document); correspondence and affiliation footnotes across the corpus; image alternative text on the Author edition's image-only pages; rights and permission-notice wording from a legal point of view; the Info `/Author` values, which are recorded only as hashes and not published (§6.6).
- **Hosted audit files.** The hosted audit JSON files for the two Circle3 PDFs contain the author's name; they were read only to cross-check structure, fonts and validator counts, and none of their personal data is reproduced.
- **No personal data is published.** Author, group-leader and editor names, e-mail addresses and the Circle3 author's name are not reproduced. Paper titles and URL stems (which contain a surname) appear only as official identifiers of the PDFs.
- **Read-only.** No production code, workflow, manuscript, release asset, version tag or repository setting was changed; PR #86 was only read; no third-party PDF is committed or attached.

## Appendix A. Failed veraPDF rule IDs per paper

Each cell lists the rule IDs with at least one failed check and, in parentheses, the number of failed checks. veraPDF 1.30.4; profiles `ua1` ("PDF/UA-1 validation profile", ISO 14289-1:2014) and `ua2` ("PDF/UA-2 + Tagged PDF validation profile"). `maxfailuresdisplayed` was 25, which limits the failed-check detail the validator prints, not the counts. Rule descriptions are in Appendix B. Papers are listed by paper number; the front matter and the Circle3 files are not in these tables (front matter: UA-1 7 rules / 28 checks; UA-2 21 rules / 135 checks; Circle3: §8.2 and §8.5).

### A.1 PDF/UA-1

| # | Failed rule IDs (checks) — UA-1 |
|---|---|
| 2 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (3,405), §7.1-8 (1), §7.2-34 (3,289) |
| 4 | §5-1 (1), §7.18.1-2 (159), §7.18.3-1 (18), §7.18.5-2 (159), §7.5-1 (2) |
| 6 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,952), §7.18.1-2 (161), §7.18.3-1 (11), §7.18.5-1 (161), §7.18.5-2 (161) |
| 7 | §7.1-3 (1,215), §7.1-8 (1), §7.18.1-2 (24), §7.18.5-2 (24), §7.3-1 (8), §7.5-1 (1) |
| 9 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (16,540), §7.1-8 (1), §7.2-34 (16,536), §7.21.4.1-2 (1), §7.21.5-1 (1) |
| 10 | §5-1 (1), §7.1-9 (1), §7.18.1-2 (1), §7.18.5-2 (1), §7.3-1 (1) |
| 11 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (564), §7.1-8 (1), §7.18.1-2 (54), §7.18.3-1 (8), §7.18.5-1 (54), §7.18.5-2 (54), §7.2-2 (22), §7.2-34 (546) |
| 12 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,207), §7.18.1-2 (123), §7.18.3-1 (9), §7.18.5-1 (123), §7.18.5-2 (123), §7.21.4.1-2 (1), §7.21.4.2-1 (1), §7.21.5-1 (1) |
| 13 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,093), §7.18.1-2 (40), §7.18.3-1 (11), §7.18.5-1 (40), §7.18.5-2 (40), §7.21.4.2-1 (1) |
| 14 | §5-1 (1), §7.1-10 (1), §7.18.1-2 (3), §7.18.5-2 (3), §7.2-2 (24), §7.2-33 (2), §7.2-34 (147), §7.21.4.2-2 (3), §7.9-1 (3) |
| 15 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (2,076), §7.1-8 (1), §7.18.1-2 (5), §7.18.3-1 (1), §7.18.5-1 (5), §7.18.5-2 (5), §7.2-34 (1,460) |
| 16 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (460), §7.18.1-2 (39), §7.18.3-1 (9), §7.18.5-1 (39), §7.18.5-2 (39) |
| 17 | §5-1 (1), §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (3,112), §7.1-9 (1), §7.18.1-2 (1), §7.18.3-1 (1), §7.18.5-1 (1), §7.18.5-2 (1), §7.2-34 (2,036) |
| 20 | §5-1 (1), §7.1-9 (1), §7.18.1-2 (3), §7.18.5-2 (3), §7.3-1 (1), §7.5-1 (4) |
| 21 | §5-1 (1), §7.1-9 (1), §7.18.1-2 (2), §7.18.5-2 (2) |
| 22 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,604), §7.18.1-2 (202), §7.18.3-1 (19), §7.18.5-1 (202), §7.18.5-2 (202), §7.21.4.2-1 (1), §7.21.7-1 (2) |
| 23 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (1,397), §7.1-8 (1), §7.18.1-2 (31), §7.18.3-1 (7), §7.18.5-1 (31), §7.18.5-2 (31), §7.2-2 (15), §7.2-34 (1,368) |
| 24 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,637), §7.18.1-2 (126), §7.18.3-1 (12), §7.18.5-1 (126), §7.18.5-2 (126), §7.21.3.2-1 (1) |
| 25 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (906), §7.1-8 (1), §7.18.1-2 (47), §7.18.3-1 (13), §7.18.5-1 (47), §7.18.5-2 (47), §7.2-34 (896) |
| 26 | §5-1 (1), §7.1-9 (1), §7.18.1-2 (42), §7.18.3-1 (3), §7.18.5-2 (42), §7.3-1 (8) |
| 27 | §5-1 (1), §7.1-10 (1), §7.18.1-2 (2), §7.18.5-2 (2), §7.2-33 (1), §7.2-34 (10,366), §7.3-1 (7), §7.4.2-1 (2) |
| 28 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (1,021), §7.18.1-2 (95), §7.18.3-1 (8), §7.18.5-1 (95), §7.18.5-2 (95) |
| 29 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (210), §7.18.1-2 (21), §7.18.3-1 (3), §7.18.5-1 (21), §7.18.5-2 (21) |
| 33 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (529), §7.1-8 (1), §7.18.1-2 (20), §7.18.3-1 (4), §7.18.5-1 (20), §7.18.5-2 (20), §7.2-34 (525) |
| 36 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (460), §7.18.1-2 (47), §7.18.3-1 (4), §7.18.5-1 (47), §7.18.5-2 (47) |
| 38 | §5-1 (1), §7.18.1-2 (101), §7.18.3-1 (15), §7.18.5-2 (101) |
| 39 | §5-1 (1), §7.18.1-2 (39), §7.18.3-1 (11), §7.18.5-2 (39), §7.3-1 (5), §7.5-1 (1) |
| 43 | §7.1-10 (1), §7.1-8 (1), §7.18.1-2 (2), §7.18.5-2 (2), §7.21.4.1-1 (1), §7.21.8-1 (1), §7.3-1 (2), §7.9-1 (1) |
| 44 | §5-1 (1), §6.2-1 (1), §7.1-11 (1), §7.1-3 (431), §7.18.1-2 (94), §7.18.3-1 (8), §7.18.5-1 (94), §7.18.5-2 (94) |
| 45 | §5-1 (1), §7.1-10 (1), §7.18.1-2 (2), §7.18.5-2 (2), §7.2-21 (18), §7.2-33 (1), §7.2-34 (6,685), §7.3-1 (10), §7.4.2-1 (2) |
| 47 | §6.2-1 (1), §7.1-10 (1), §7.1-11 (1), §7.1-3 (1,074), §7.1-8 (1), §7.2-34 (1,072) |

### A.2 PDF/UA-2

| # | Failed rule IDs (checks) — UA-2 |
|---|---|
| 2 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (3,405), §8.4.4-1 (1) |
| 4 | §5-1 (1), §6.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.2.5.25-1 (23), §8.8-1 (137), §8.9.3.3-1 (18), §Table 5. Sect-Span-1 (7) |
| 6 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,952), §8.8-2 (127), §8.9.3.3-1 (11) |
| 7 | §6.1-1 (1), §8.11.1-2 (1), §8.2.2-1 (1,215), §8.2.5.2-2 (1), §8.2.5.25-2 (10), §8.2.5.28.2-1 (8), §8.8-1 (12) |
| 9 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (16,540), §8.4.4-1 (1), §8.4.5.5.1-2 (1), §8.4.5.6-1 (1) |
| 10 | §5-1 (1), §6.1-1 (1), §8.11.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.2.5.28.2-1 (1), §8.8-1 (12) |
| 11 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (564), §8.4.4-1 (1), §8.8-2 (59), §8.9.3.3-1 (8) |
| 12 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,207), §8.4.5.5.1-2 (1), §8.4.5.6-1 (1), §8.8-2 (82), §8.9.3.3-1 (9) |
| 13 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,093), §8.8-2 (57), §8.9.3.3-1 (11) |
| 14 | §5-1 (1), §6.1-1 (1), §8.11.2-1 (1), §8.2.5.14-1 (3), §8.4.4-1 (1), §8.8-2 (27) |
| 15 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (2,076), §8.4.4-1 (1), §8.9.3.3-1 (1) |
| 16 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (460), §8.8-2 (43), §8.9.3.3-1 (9) |
| 17 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.11.1-1 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (3,112), §8.4.4-1 (1), §8.9.3.3-1 (1) |
| 20 | §5-1 (1), §6.1-1 (1), §8.11.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.2.5.25-1 (2), §8.2.5.27-1 (1), §8.2.5.28.2-1 (1), §8.8-1 (1), §Table 5. Document-Caption-1 (3) |
| 21 | §5-1 (1), §6.1-1 (1), §8.11.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.8-1 (1) |
| 22 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,604), §8.4.5.8-1 (2), §8.8-2 (183), §8.9.3.3-1 (19) |
| 23 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,397), §8.4.4-1 (1), §8.8-2 (47), §8.9.3.3-1 (7) |
| 24 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,637), §8.4.5.3.2-1 (1), §8.8-2 (112), §8.9.3.3-1 (12) |
| 25 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (906), §8.4.4-1 (1), §8.8-2 (34), §8.9.3.3-1 (13) |
| 26 | §5-1 (1), §6.1-1 (1), §8.11.1-1 (1), §8.2.5.2-2 (1), §8.2.5.28.2-1 (8), §8.9.3.3-1 (3) |
| 27 | §5-1 (1), §6.1-1 (1), §8.11.2-1 (1), §8.2.5.2-1 (1), §8.2.5.25-2 (1), §8.2.5.28.2-1 (7), §8.4.4-1 (1), §Table 5. StructTreeRoot-Document-1 (1), §Table 5. StructTreeRoot-Hn-1 (1), §Table 5. StructTreeRoot-Part-1 (1), §Table 5. StructTreeRoot-Sect-1 (1) |
| 28 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,021), §8.8-2 (115), §8.9.3.3-1 (8) |
| 29 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (210), §8.8-2 (24), §8.9.3.3-1 (3) |
| 33 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (529), §8.4.4-1 (1), §8.8-2 (19), §8.9.3.3-1 (4) |
| 36 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (460), §8.8-2 (50), §8.9.3.3-1 (4) |
| 38 | §5-1 (1), §6.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.2.5.25-1 (44), §8.8-1 (77), §8.9.3.3-1 (15) |
| 39 | §5-1 (1), §6.1-1 (1), §8.2.5.14-1 (1), §8.2.5.2-2 (1), §8.2.5.25-1 (7), §8.8-1 (38), §8.9.3.3-1 (11), §Table 5. Sect-Span-1 (4) |
| 43 | §6.1-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.5.14-1 (1), §8.2.5.2-1 (1), §8.2.5.28.2-1 (2), §8.4.5.5.1-1 (1), §8.4.5.9-1 (1), §8.8-1 (9), §Table 5. StructTreeRoot-Document-1 (1), §Table 5. StructTreeRoot-Figure-1 (3), §Table 5. StructTreeRoot-Hn-1 (9), §Table 5. StructTreeRoot-L-1 (2), §Table 5. StructTreeRoot-Note-1 (1), §Table 5. StructTreeRoot-P-1 (61), §Table 5. StructTreeRoot-Part-1 (1), §Table 5. StructTreeRoot-Table-1 (1) |
| 44 | §5-1 (1), §6.1-1 (1), §6.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (431), §8.8-2 (75), §8.9.3.3-1 (8) |
| 45 | §5-1 (1), §6.1-1 (1), §8.11.2-1 (1), §8.2.5.2-1 (1), §8.2.5.28.2-1 (10), §8.4.4-1 (1), §Table 5. StructTreeRoot-Document-1 (1), §Table 5. StructTreeRoot-Hn-1 (1), §Table 5. StructTreeRoot-Part-1 (1), §Table 5. StructTreeRoot-Sect-1 (1) |
| 47 | §6.1-1 (1), §6.2-1 (1), §8.11.1-2 (1), §8.11.2-1 (1), §8.2.1-1 (1), §8.2.2-1 (1,074), §8.4.4-1 (1) |

## Appendix B. Rule dictionaries

Descriptions are verbatim from the profile bundled with veraPDF 1.30.4. "Papers failing" counts the 31 papers.

### B.1 UA-1 rules that fail in at least one of the 31 papers

| Rule ID | Papers failing (of 31) | Description (verbatim from the UA-1 profile, veraPDF 1.30.4) |
|---|---|---|
| §7.18.1-2 | 28 | An annotation (except Widget annotations or hidden annotations, or those having rectangle outside the crop-box) shall have either Contents key or an Alt entry in the enclosing structure element |
| §7.18.5-2 | 28 | Links shall contain an alternate description via their Contents key as described in ISO 32000-1:2008, 14.9.3 |
| §5-1 | 21 | The PDF/UA version and conformance level of a file shall be specified using the PDF/UA Identification extension schema |
| §7.1-3 | 20 | Content shall be marked as Artifact or tagged as real content |
| §7.18.3-1 | 20 | Every page on which there is an annotation shall contain in its page dictionary the key Tabs, and its value shall be S |
| §6.2-1 | 19 | The document catalog dictionary shall include a MarkInfo dictionary containing an entry, Marked, whose value shall be true |
| §7.1-11 | 19 | The logical structure of the conforming file shall be described by a structure hierarchy rooted in the StructTreeRoot entry of the document catalog dictionary, as described in ISO 32000-1:2008, 14.7 |
| §7.18.5-1 | 16 | Links shall be tagged according to ISO 32000-1:2008, 14.8.4.4.2, Link Element |
| §7.1-10 | 13 | The document catalog dictionary shall include a ViewerPreferences dictionary containing a DisplayDocTitle key, whose value shall be true |
| §7.2-34 | 12 | Natural language for text in page content shall be determined |
| §7.1-8 | 10 | The Catalog dictionary of a conforming file shall contain the Metadata key whose value is a metadata stream as defined in ISO 32000-1:2008, 14.3.2. The metadata stream dictionary shall contain entry Type with value /Metadata and entry Subtype with value /XML |
| §7.3-1 | 8 | Figure tags shall include an alternative representation or replacement text that represents the contents marked with the Figure tag as noted in ISO 32000-1:2008, 14.7.2, Table 323 |
| §7.1-9 | 5 | The Metadata stream in the document's catalog dictionary shall contain a dc:title entry, where dc is the recommended prefix for the Dublin Core metadata schema as defined in the XMP specification, which clearly identifies the document |
| §7.5-1 | 4 | If the table's structure is not determinable via Headers and IDs, then structure elements of type TH shall have a Scope attribute |
| §7.2-2 | 3 | Natural language in the Outline entries shall be determined |
| §7.2-33 | 3 | Natural language for document metadata shall be determined |
| §7.21.4.2-1 | 3 | If the FontDescriptor dictionary of an embedded Type 1 font contains a CharSet string, then it shall list the character names of all glyphs present in the font program, regardless of whether a glyph in the font is referenced or used by the PDF or not |
| §7.21.4.1-2 | 2 | Embedded fonts shall define all glyphs referenced for rendering within the conforming file. A font referenced solely in text rendering mode 3 is not rendered and is thus exempt from the requirements that impact the visual representation of the glyphs of a font. In all cases for TrueType fonts that are to be rendered, character codes shall be able to be mapped to glyphs according to ISO 32000-1:2008, 9.6.6.4 without the use of a non-standard mapping chosen by the conforming processor |
| §7.21.5-1 | 2 | For every font embedded in a conforming file and used for rendering, the glyph width information in the font dictionary and in the embedded font program shall be consistent |
| §7.4.2-1 | 2 | For documents that are not strongly structured, as described in ISO 32000-1:2008, 14.8.4.3.5, heading tags shall be used as follows: (*) If any heading tags are used, H1 shall be the first. (*) A document may use more than one instance of any specific tag level. For example, a tag level may be repeated if document content requires it. (*) If document semantics require a descending sequence of headers, such a sequence shall proceed in strict numerical order and shall not skip an intervening heading level. (*) A document may increment its heading sequence without restarting at H1 if document semantics require it |
| §7.9-1 | 2 | Note tag shall have ID entry |
| §7.2-21 | 1 | Natural language for text in ActualText attribute shall be determined |
| §7.21.3.2-1 | 1 | ISO 32000-1:2008, 9.7.4, Table 117 requires that all embedded Type 2 CIDFonts in the CIDFont dictionary shall contain a CIDToGIDMap entry that shall be a stream mapping from CIDs to glyph indices or the name Identity, as described in ISO 32000-1:2008, 9.7.4, Table 117 |
| §7.21.4.1-1 | 1 | The font programs for all fonts used for rendering within a conforming file shall be embedded within that file, as defined in ISO 32000-1:2008, 9.9 |
| §7.21.4.2-2 | 1 | If the FontDescriptor dictionary of an embedded CID font contains a CIDSet stream, then it shall identify all CIDs which are present in the font program, regardless of whether a CID in the font is referenced or used by the PDF or not |
| §7.21.7-1 | 1 | The Font dictionary of all fonts shall define the map of all used character codes to Unicode values, either via a ToUnicode entry, or other mechanisms as defined in ISO 14289-1, 7.21.7 |
| §7.21.8-1 | 1 | A PDF/UA compliant document shall not contain a reference to the .notdef glyph from any of the text showing operators, regardless of text rendering mode, in any content stream |

### B.2 UA-2 rules that fail in at least one of the 31 papers

| Rule ID | Papers failing (of 31) | Description (verbatim from the UA-2 profile, veraPDF 1.30.4) |
|---|---|---|
| §6.1-1 | 31 | The file version shall be 2.0, specified either in the header or as the value of the Version entry in the document's catalog dictionary |
| §5-1 | 21 | The PDF/UA version of a file shall be specified in the value of the Metadata entry in the document catalog using the PDF/UA identification schema |
| §8.2.2-1 | 20 | Content that is not considered real shall be an artifact |
| §8.9.3.3-1 | 20 | Every page that includes an annotation shall contain a Tabs entry in its page dictionary in accordance with ISO 32000-2:2020, Table 31, and its value shall be A, W or S |
| §6.2-1 | 19 | The document catalog dictionary shall include a MarkInfo dictionary containing an entry, Marked, whose value shall be true |
| §8.2.1-1 | 19 | The logical structure of the conforming file shall be described by a structure hierarchy rooted in the StructTreeRoot entry of the document catalog dictionary, as described in ISO 32000-2:2020, 14.7 |
| §8.8-2 | 15 | All destinations whose target lies within the current document shall be structure destinations |
| §8.11.2-1 | 13 | The ViewerPreferences dictionary of the document catalog dictionary shall be present and shall contain at least the DisplayDocTitle key with a value of true, as described in ISO 32000-2:2020, Table 147 |
| §8.4.4-1 | 12 | The default natural language for content and text strings shall be specified using the Lang entry, with a non-empty value, in the catalog dictionary |
| §8.11.1-2 | 10 | The Catalog dictionary of a conforming file shall contain the Metadata key whose value is a metadata stream as defined in ISO 32000-2:2020, 14.3. The metadata stream dictionary shall contain entry Type with value /Metadata and entry Subtype with value /XML |
| §8.2.5.14-1 | 8 | The Note standard structure type shall not be present in conforming documents unless role mapped to a structure element in the PDF 2.0 namespace |
| §8.2.5.2-2 | 8 | The structure tree root shall contain a single Document structure element as its only child. The namespace for that element shall be specified as the PDF 2.0 namespace |
| §8.8-1 | 8 | All destinations whose target lies within the current document shall be structure destinations |
| §8.2.5.28.2-1 | 7 | A Figure structure element shall have at least one of the following properties: a) an alternate description (Alt property), as specified in ISO 32000-2:2020, 14.9.3; b) a replacement text (ActualText property) that represents the content enclosed by the Figure structure element |
| §8.11.1-1 | 5 | The Metadata stream as specified in ISO 32000-2:2020, 14.3 in the document catalog dictionary shall contain a dc:title entry |
| §8.2.5.25-1 | 4 | If Lbl structure elements are present, the ListNumbering attribute shall be present on the respective L structure element; in such cases the value None shall not be used |
| §8.2.5.2-1 | 3 | The structure tree root shall contain a single Document structure element as its only child, as specified in ISO 32000-2:2020, Annex L and ISO/TS 32005 |
| §Table 5. StructTreeRoot-Document-1 | 3 | StructTreeRoot shall contain exactly one <Document> |
| §Table 5. StructTreeRoot-Hn-1 | 3 | StructTreeRoot shall not contain <Hn> |
| §Table 5. StructTreeRoot-Part-1 | 3 | StructTreeRoot shall not contain <Part> |
| §8.2.5.25-2 | 2 | Any real content within an LI structure element that is not enclosed in an Lbl structure element shall be enclosed in an LBody structure element |
| §8.4.5.5.1-2 | 2 | Embedded fonts shall define all glyphs referenced for rendering within the conforming file. A font referenced solely in text rendering mode 3 is not rendered and is thus exempt from the requirements that impact the visual representation of the glyphs of a font. In all cases for TrueType fonts that are to be rendered, character codes shall be able to be mapped to glyphs in accordance with ISO 32000-2:2020, 9.6.5, without the use of a non-standard mapping chosen by the conforming processor |
| §8.4.5.6-1 | 2 | For every font embedded in a conforming file and referenced for rendering, the glyph width information in the font dictionary and in the embedded font program shall be consistent for every glyph |
| §Table 5. Sect-Span-1 | 2 | <Sect> shall not contain <Span> |
| §Table 5. StructTreeRoot-Sect-1 | 2 | StructTreeRoot shall not contain <Sect> |
| §8.2.5.27-1 | 1 | When present, the Caption element shall be the first or the last child of the structure element |
| §8.4.5.3.2-1 | 1 | All embedded Type 2 CIDFonts in the CIDFont dictionary shall contain a CIDToGIDMap entry that shall be a stream mapping from CIDs to glyph indices or the name Identity, as described in ISO 32000-2:2020, Table 115 |
| §8.4.5.5.1-1 | 1 | The font programs for all fonts used for rendering within a conforming file shall be embedded within that file, as defined in ISO 32000-2:2020, 9.9 |
| §8.4.5.8-1 | 1 | The Font dictionary of all fonts shall define the map of all used character codes to Unicode values, either via a ToUnicode entry, or other mechanisms as defined in ISO 14289-2, 8.4.5.8 |
| §8.4.5.9-1 | 1 | A file in conformance with PDF/UA-2 shall not contain a reference to the .notdef glyph from any of the text showing operators, regardless of text rendering mode, in any content stream |
| §Table 5. Document-Caption-1 | 1 | <Document> shall not contain <Caption> |
| §Table 5. StructTreeRoot-Figure-1 | 1 | StructTreeRoot shall not contain <Figure> |
| §Table 5. StructTreeRoot-L-1 | 1 | StructTreeRoot shall not contain <L> |
| §Table 5. StructTreeRoot-Note-1 | 1 | StructTreeRoot shall not contain <Note> |
| §Table 5. StructTreeRoot-P-1 | 1 | StructTreeRoot shall not contain <P> |
| §Table 5. StructTreeRoot-Table-1 | 1 | StructTreeRoot shall not contain <Table> |

### B.3 UA-1 rules that fail in the two Circle3 files

(UA-2: both files pass with 0 failed rules.)

| Rule ID | `5-basil.pdf` (Academic) failed checks | `circle3-paper.pdf` (Author) failed checks | Description (verbatim from the UA-1 profile, veraPDF 1.30.4) |
|---|---|---|---|
| §5-2 | 1 | 1 | The value of "pdfuaid:part" shall be the part number of the International Standard to which the file conforms |
| §6.1-1 | 1 | 1 | The file header shall consist of "%PDF-1.n" followed by a single EOL marker, where 'n' is a single digit number between 0 (30h) and 7 (37h) |
| §7.1-5 | – | 20 | All non-standard structure types shall be mapped to the nearest functionally equivalent standard type, as defined in ISO 32000-1:2008, 14.8.4, in the role map dictionary of the structure tree root. This mapping may be indirect; within the role map a non-standard type can map directly to another non-standard type, but eventually the mapping shall terminate at a standard type |
| §7.4.2-1 | – | 1 | For documents that are not strongly structured, as described in ISO 32000-1:2008, 14.8.4.3.5, heading tags shall be used as follows: (*) If any heading tags are used, H1 shall be the first. (*) A document may use more than one instance of any specific tag level. For example, a tag level may be repeated if document content requires it. (*) If document semantics require a descending sequence of headers, such a sequence shall proceed in strict numerical order and shall not skip an intervening heading level. (*) A document may increment its heading sequence without restarting at H1 if document semantics require it |
| §7.7-1 | 11 | 10 | All mathematical expressions shall be enclosed within a Formula tag as detailed in ISO 32000-1:2008, 14.8.4.5 and shall have Alt or ActualText attributes |
| §7.18.1-2 | 40 | 63 | An annotation (except Widget annotations or hidden annotations, or those having rectangle outside the crop-box) shall have either Contents key or an Alt entry in the enclosing structure element |
| §7.18.5-2 | 40 | 63 | Links shall contain an alternate description via their Contents key as described in ISO 32000-1:2008, 14.9.3 |

## Appendix C. Creator and Producer, verbatim

As stored in the Info dictionary of each PDF (an absent field is shown as "(absent)"). Long values are shown in full.

| File | Creator (verbatim) | Producer (verbatim) |
|---|---|---|
| `02-xiong.pdf` | Word | macOS 版本15.6.1（版号24G90） Quartz PDFContext |
| `04-reid.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `06-leschanowsky.pdf` | LaTeX with acmart 2024/05/27 v2.08 Typesetting articles for the Association for Computing Machinery and hyperref 2024-01-20 v7.01h Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.26 (TeX Live 2024) kpathsea version 6.4.0 |
| `07-brown.pdf` | (absent) | Skia/PDF m151 Google Docs Renderer |
| `09-schuler.pdf` | Word | macOS Version 14.0 (Build 23A344) Quartz PDFContext |
| `10-nagai.pdf` | Microsoft Word | (absent) |
| `11-pan.pdf` | LaTeX with hyperref | pdfTeX-1.40.21 |
| `12-gindre.pdf` | LaTeX with acmart 2025/08/27 v2.16 Typesetting articles for the Association for Computing Machinery and hyperref 2025-05-20 v7.01m Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025) kpathsea version 6.4.1 |
| `13-ureel.pdf` | LaTeX with acmart 2025/05/30 v2.14 Typesetting articles for the Association for Computing Machinery and hyperref 2025-05-20 v7.01m Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025) kpathsea version 6.4.1 |
| `14-wirfsbrock.pdf` | Acrobat PDFMaker 25 für Word | Adobe PDF Library 25.1.231 |
| `15-evard.pdf` | (absent) | macOS Version 26.2 (Build 25C56) Quartz PDFContext |
| `16-vranic.pdf` | LaTeX with acmart 2025/08/27 v2.16 Typesetting articles for the Association for Computing Machinery and hyperref 2025-05-20 v7.01m Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025) kpathsea version 6.4.1 |
| `17-iba.pdf` | (absent) | macOS バージョン15.6.1（ビルド24G90） Quartz PDFContext |
| `20-tedeschi.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `21-sale.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `22-vranic.pdf` | LaTeX with acmart 2025/08/27 v2.16 Typesetting articles for the Association for Computing Machinery and hyperref 2025-07-12 v7.01o Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.28 (TeX Live 2025) kpathsea version 6.4.1 |
| `23-schreiber.pdf` | LaTeX with hyperref | pdfTeX-1.40.21 |
| `24-corneli.pdf` | LaTeX with acmart 2025/05/30 v2.14 Typesetting articles for the Association for Computing Machinery and hyperref 2025-05-20 v7.01m Hypertext links for LaTeX | LuaHBTeX, Version 1.21.0 (TeX Live 2025) |
| `25-arora.pdf` | LaTeX with hyperref | pdfTeX-1.40.26 |
| `26-danoff.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `27-hikino.pdf` | Word | macOS バージョン15.6（ビルド24G84） Quartz PDFContext |
| `28-vranic.pdf` | LaTeX with acmart 2022/10/18 v1.87 Typesetting articles for the Association for Computing Machinery and hyperref 2022-11-13 v7.00u Hypertext links for LaTeX | MiKTeX-pdfTeX 4.14.0 (1.40.24) |
| `29-vranic.pdf` | LaTeX with acmart 2025/08/27 v2.16 Typesetting articles for the Association for Computing Machinery and hyperref 2021-06-07 v7.00m Hypertext links for LaTeX | pdfTeX, Version 3.141592653-2.6-1.40.23 (TeX Live 2021) kpathsea version 6.3.3 |
| `33-salah.pdf` | LaTeX with hyperref | pdfTeX-1.40.27 |
| `36-vranic.pdf` | LaTeX with acmart 2022/10/18 v1.87 Typesetting articles for the Association for Computing Machinery and hyperref 2022-11-13 v7.00u Hypertext links for LaTeX | MiKTeX-pdfTeX 4.14.0 (1.40.24) |
| `38-reid.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `39-reid.pdf` | Microsoft® Word for Microsoft 365 | Microsoft® Word for Microsoft 365 |
| `43-lyman.pdf` | Microsoft® Word 2016 | www.ilovepdf.com |
| `44-ayloo.pdf` | LaTeX with acmart 2025/05/30 v2.14 Typesetting articles for the Association for Computing Machinery and hyperref 2025-05-20 v7.01m Hypertext links for LaTeX | LuaHBTeX, Version 1.21.0 (TeX Live 2025) |
| `45-hikino.pdf` | Word | macOS バージョン15.6（ビルド24G84） Quartz PDFContext |
| `47-schuler.pdf` | Word | macOS Version 15.7.4 (Build 24G517) Quartz PDFContext |
| `5-basil.pdf` | LaTeX with acmart 2026/11/24 v2.22 Typesetting articles for the Association for Computing Machinery and hyperref 2026-12-01 v7.01u Hypertext links for LaTeX | pdftex-1.40.29 |
| `circle3-paper.pdf` | LaTeX with hyperref | luahbtex-1.24.0 |
| `PLoP2025ProceedingsFrontmatter.pdf` | Microsoft® Word 2016 | Microsoft® Word 2016 |

## Appendix D. Scratch scripts used

These scripts are scratch tooling in a temporary directory, not repository tooling. They are reproduced so that the extraction rules, the classification rules and the counts can be audited. They read raw inputs that are **not** published (the raw index scrape and the extracted page-1 text contain personal names, §10.1), and `make_report.py` strips "led by …" from group names. Paths such as `/tmp/plop2025/...` are the scratch locations used.

<details><summary>install_tools.sh (tool installation; pip packages were not version-pinned in the script, the installed versions are in §3.2)</summary>

````bash
#!/bin/bash
# Installs pinned inspection tools (scratch; not part of the repository)
set -x
pip install --user --break-system-packages pikepdf pymupdf lxml pillow > logs/pip.log 2>&1
echo "pip rc=$?" >> logs/install.log
if [ "$(id -u)" = "0" ]; then SUDO=""; else SUDO="sudo -n"; fi
$SUDO apt-get install -y poppler-utils > logs/apt.log 2>&1
echo "apt rc=$?" >> logs/install.log
cd /tmp/plop2025
curl -sSL -o installer.zip https://repo1.maven.org/maven2/org/verapdf/apps/installer/1.30.4/installer-1.30.4-installer.zip
sha256sum installer.zip >> logs/install.log
rm -rf installer && mkdir installer && cd installer && unzip -q ../installer.zip
JAR=$(find . -name 'verapdf-izpack-installer-*.jar' | head -1)
echo "jar=$JAR" >> ../logs/install.log
cat > ../auto-install.xml <<XML
<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<AutomatedInstallation langpack="eng">
<com.izforge.izpack.panels.htmlhello.HTMLHelloPanel id="welcome"/>
<com.izforge.izpack.panels.target.TargetPanel id="install_dir">
<installpath>/tmp/plop2025/verapdf</installpath>
</com.izforge.izpack.panels.target.TargetPanel>
<com.izforge.izpack.panels.packs.PacksPanel id="sdk_pack_select">
<pack index="0" name="veraPDF GUI" selected="false"/>
<pack index="1" name="veraPDF Mac and *nix Scripts" selected="true"/>
<pack index="2" name="veraPDF Validation model" selected="false"/>
<pack index="3" name="veraPDF Documentation" selected="false"/>
<pack index="4" name="veraPDF Sample Plugins" selected="false"/>
</com.izforge.izpack.panels.packs.PacksPanel>
<com.izforge.izpack.panels.install.InstallPanel id="install"/>
<com.izforge.izpack.panels.finish.FinishPanel id="finish"/>
</AutomatedInstallation>
XML
java -jar "$JAR" ../auto-install.xml > ../logs/verapdf-install.log 2>&1
echo "verapdf install rc=$?" >> ../logs/install.log
/tmp/plop2025/verapdf/verapdf --version >> ../logs/install.log 2>&1
echo ALLDONE >> ../logs/install.log
````

</details>

<details><summary>run_verapdf.sh (one validator run and one ledger line)</summary>

````bash
#!/bin/bash
# usage: run_verapdf.sh <pdf> <ua1|ua2> [outdir]
PDF="$1"; PROF="$2"; OUT="${3:-/tmp/plop2025/ua}"
mkdir -p "$OUT"
STEM=$(basename "$PDF" .pdf)
START=$(date +%s)
/tmp/plop2025/verapdf/verapdf -f "$PROF" --format json --maxfailuresdisplayed 25 "$PDF" > "$OUT/$STEM.$PROF.json" 2> "$OUT/$STEM.$PROF.err"
RC=$?
echo "$STEM $PROF rc=$RC secs=$(( $(date +%s) - START )) cmd=verapdf -f $PROF --format json --maxfailuresdisplayed 25 $(basename $PDF)" >> /tmp/plop2025/logs/verapdf-runs.log
````

</details>

<details><summary>ingest.py (reassemble browser-retrieved PDFs and verify them against the browser-side ledger)</summary>

````python
#!/usr/bin/env python3
"""Decode browser_evaluate outputs (JSON with base64 slices) into PDFs; verify SHA-256 against the browser-side ledger."""
import base64, glob, hashlib, json, os, sys

def read_result(path):
    t = open(path).read()
    i = t.index('"')
    s, _ = json.JSONDecoder().raw_decode(t[i:])
    return json.loads(s)

def main(paths):
    os.makedirs('/tmp/plop2025/pdf', exist_ok=True)
    parts = {}
    for p in paths:
        d = read_result(p)
        items = d if isinstance(d, list) else [d]
        for it in items:
            key, off = it['key'], it['off']
            raw = base64.b64decode(it['data'])
            assert len(raw) == it['len'], (key, off, len(raw), it['len'])
            parts.setdefault(key, {})[off] = raw
    meta = json.load(open('/tmp/plop2025/json/browser_meta.json'))
    for key, segs in parts.items():
        path = f'/tmp/plop2025/pdf/{key}.pdf'
        mode = 'r+b' if os.path.exists(path) else 'wb'
        with open(path, mode) as f:
            for off, raw in sorted(segs.items()):
                f.seek(off); f.write(raw)
        size = os.path.getsize(path)
        h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        ok = (size == meta[key]['bytes'] and h == meta[key]['sha256'])
        print(key, size, h[:16], 'MATCH' if ok else ('partial' if size < meta[key]['bytes'] else 'MISMATCH'))

if __name__ == '__main__':
    main(sys.argv[1:])
````

</details>

<details><summary>inspect_pdf.py (per-PDF inspection: Info, catalog, XMP, structure, links, outlines, fonts, text, layout, furniture)</summary>

````python
#!/usr/bin/env python3
"""Per-PDF evidence extractor (read-only). Usage: inspect_pdf.py <out_dir> <pdf>...
Writes <out_dir>/<stem>.json (no author/contact/rights values are emitted) and
tx/<stem>.p1.txt (first-page text, scratch only)."""
import collections, hashlib, json, re, statistics, subprocess, sys
from pathlib import Path
import pikepdf, pymupdf
from lxml import etree

SKIP_XMP = {"creator", "rights", "CreatorContactInfo", "Author", "contributor"}
STD_H = {"/H": 0, "/H1": 1, "/H2": 2, "/H3": 3, "/H4": 4, "/H5": 5, "/H6": 6}

def sval(o):
    try:
        return str(o)
    except Exception:
        return None

def xmp_props(pdf):
    md = pdf.Root.get("/Metadata")
    if md is None:
        return None
    root = etree.fromstring(md.read_bytes().strip())
    props = {}
    def put(el_prefix, local, val):
        if local in SKIP_XMP:
            props[f"{el_prefix}:{local}"] = "<present, value withheld>"
        else:
            props[f"{el_prefix}:{local}"] = (val or "")[:300]
    for d in root.iter("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Description"):
        rev = {v: k for k, v in d.nsmap.items()}
        for attr, val in d.attrib.items():
            q = etree.QName(attr)
            if q.namespace and "rdf-syntax" not in q.namespace:
                put(rev.get(q.namespace, "?"), q.localname, val)
        for ch in d:
            if not isinstance(ch.tag, str):
                continue
            q = etree.QName(ch)
            lis = [t.strip() for t in ch.itertext() if t.strip()]
            put(ch.prefix, q.localname, " | ".join(lis))
    return props

def walk_struct(pdf):
    sr = pdf.Root.get("/StructTreeRoot")
    if sr is None:
        return None
    rm = {}
    if "/RoleMap" in sr:
        rm = {k: sval(v) for k, v in sr.RoleMap.items()}
    counts, alt = collections.Counter(), collections.defaultdict(collections.Counter)
    heads, seen = [], set()
    stack = [sr.get("/K")]
    while stack:
        k = stack.pop()
        if k is None:
            continue
        if isinstance(k, pikepdf.Array):
            stack.extend(reversed(list(k)))
            continue
        if not isinstance(k, pikepdf.Dictionary) or "/S" not in k:
            continue
        og = k.objgen
        if og != (0, 0):
            if og in seen:
                continue
            seen.add(og)
        role, hop = sval(k.S), 0
        while role in rm and hop < 8:
            role, hop = rm[role], hop + 1
        counts[role] += 1
        if role in ("/Figure", "/Formula"):
            a = k.get("/Alt")
            at = k.get("/ActualText")
            alt[role]["alt" if (a is not None and sval(a).strip()) else ("alt_empty" if a is not None else "alt_none")] += 1
            if at is not None and sval(at).strip():
                alt[role]["actualtext"] += 1
        if role in STD_H:
            heads.append(STD_H[role])
        stack.append(k.get("/K"))
    skips = sum(1 for a, b in zip(heads, heads[1:]) if a and b and b > a + 1)
    return {"elements": sum(counts.values()), "roles": dict(counts.most_common(40)),
            "alt": {k: dict(v) for k, v in alt.items()}, "headings": len(heads),
            "heading_levels": dict(collections.Counter(heads)), "heading_skips": skips,
            "rolemap_entries": len(rm)}

def outline(pdf):
    o = pdf.Root.get("/Outlines")
    if o is None or "/First" not in o:
        return {"items": 0, "depth": 0}
    n, depth, stack, seen = 0, 0, [(o.First, 1)], set()
    while stack:
        it, d = stack.pop()
        while it is not None:
            if it.objgen in seen:
                break
            seen.add(it.objgen)
            n += 1
            depth = max(depth, d)
            if "/First" in it:
                stack.append((it.First, d + 1))
            it = it.get("/Next")
    return {"items": n, "depth": depth}

def name_tree_count(node, seen=None):
    seen = seen or set()
    if node is None or node.objgen in seen:
        return 0
    seen.add(node.objgen)
    n = len(node.Names) // 2 if "/Names" in node else 0
    for kid in node.get("/Kids", []):
        n += name_tree_count(kid, seen)
    return n

def dests(pdf):
    n = 0
    names = pdf.Root.get("/Names")
    if names is not None and "/Dests" in names:
        n += name_tree_count(names.Dests)
    if "/Dests" in pdf.Root:
        n += len(pdf.Root.Dests.keys())
    return n

def annots(pdf):
    c = collections.Counter()
    hosts = collections.Counter()
    for p in pdf.pages:
        for a in p.get("/Annots", []):
            st = sval(a.get("/Subtype"))
            c["annots_" + str(st)] += 1
            if st != "/Link":
                continue
            c["links"] += 1
            act = a.get("/A")
            if act is not None and sval(act.get("/S")) == "/URI":
                c["links_external"] += 1
                m = re.match(r"\s*(?:\w+://)?([^/:?#]+)", sval(act.get("/URI")) or "")
                hosts[(m.group(1).lower() if m else "?")] += 1
            elif "/Dest" in a or (act is not None and sval(act.get("/S")) == "/GoTo"):
                c["links_internal"] += 1
            else:
                c["links_other"] += 1
            c["links_with_contents"] += "/Contents" in a
            c["links_with_structparent"] += "/StructParent" in a
    return dict(c), dict(hosts.most_common(8))

FONT_ROW = re.compile(r"^(?P<name>.+?)\s+(?P<type>Type 1C \(OT\)|Type 1C|Type 1|Type 3|TrueType \(OT\)|TrueType|"
                      r"CID Type 0C \(OT\)|CID Type 0C|CID Type 0|CID TrueType \(OT\)|CID TrueType|Unknown)\s+"
                      r"(?P<enc>\S+)\s+(?P<emb>yes|no)\s+(?P<sub>yes|no)\s+(?P<uni>yes|no)\s+(?P<obj>\d+\s+\d+)\s*$")

def pdffonts(path):
    out = subprocess.run(["pdffonts", str(path)], capture_output=True, text=True).stdout.splitlines()[2:]
    rows = []
    for ln in out:
        m = FONT_ROW.match(ln)
        if not m:
            rows.append({"name": ln.strip(), "type": "UNPARSED", "emb": None, "uni": None})
            continue
        name = m["name"]
        rows.append({"name": re.sub(r"^[A-Z]{6}\+", "", name), "subset": bool(re.match(r"^[A-Z]{6}\+", name)),
                     "type": m["type"], "emb": m["emb"] == "yes", "uni": m["uni"] == "yes"})
    return rows

def text_stats(txt):
    return {"fffd": txt.count("\ufffd"), "cid": txt.count("(cid:"),
            "pua": len(re.findall("[\ue000-\uf8ff]", txt)),
            "ctrl": len(re.findall("[\x00-\x08\x0b\x0e-\x1f\x7f]", txt)),
            "lig": len(re.findall("[\ufb00-\ufb06]", txt)),
            "E_circ": txt.count("\u00ca"), "mid_dot": txt.count("\u00b7"), "chars": len(txt)}

def layout(doc):
    lines, sizes = [], collections.Counter()
    for pno in range(1, len(doc)):
        pg = doc[pno]
        ph, pw = pg.rect.height, pg.rect.width
        for b in pg.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                x0, y0, x1, y1 = ln["bbox"]
                if y0 < 0.06 * ph or y1 > 0.94 * ph:
                    continue
                t = "".join(s["text"] for s in ln["spans"])
                for s in ln["spans"]:
                    sizes[(re.sub(r"^[A-Z]{6}\+", "", s["font"]), round(s["size"], 1))] += len(s["text"].strip())
                lines.append((x0, x1, t, pw))
    long = [l for l in lines if len(l[2].strip()) >= 30]
    if len(long) < 10 or not sizes:
        return {"note": "too little body text"}
    xs0 = sorted(l[0] for l in long)
    xs1 = sorted(l[1] for l in long)
    q = lambda a, p: a[min(len(a) - 1, int(p * len(a)))]
    L, R, pw = q(xs0, 0.05), q(xs1, 0.95), long[0][3]
    TW = R - L
    full = sum(1 for l in long if (l[1] - l[0]) >= 0.8 * TW) / len(long)
    left = sum(1 for l in long if l[0] < L + 0.1 * TW) / len(long)
    right = sum(1 for l in long if l[0] > L + 0.4 * TW) / len(long)
    cols = 1 if full >= 0.5 else (2 if (left >= 0.25 and right >= 0.25) else 0)
    cpl = [len(l[2].strip()) for l in long]
    (fn, fs), _ = sizes.most_common(1)[0]
    return {"columns": cols, "full_width_share": round(full, 2), "body_font": fn, "body_size": fs,
            "cpl_median": statistics.median(cpl), "cpl_p75": q(sorted(cpl), 0.75),
            "margin_left": round(L, 1), "margin_right": round(pw - R, 1), "lines_sampled": len(long)}

def furniture(p1, n):
    t = re.sub(r"\s+", " ", p1)
    g = lambda pat, grp=1, flags=0: (m.group(grp) if (m := re.search(pat, t, flags)) else None)
    legacy = re.search(r"HILLSIDE (?!978)(.{0,140}?\b(\d{1,2}) \(([A-Z][a-z]+) (\d{4})\))", t)
    acm = re.search(r"In Proceedings of (?:the )?(\d+\w\w) Conference on Pattern Languages of Programs, People, and Practices \(([^)]*)\)", t)
    return {
        "isbn": [{"label": (m.group(1) or None), "value": re.sub(r"\s", "", m.group(2)), "split_by_space": " " in m.group(2)}
                 for m in re.finditer(r"(Hillside ISBN|ACM ISBN|HILLSIDE|ISBN)?\s*(978-\s?1-\s?941652-\s?\d\d-\s?\d)", t)],
        "doi_printed": g(r"(https?://doi\.org/10\.64346/\S+)"),
        "doi_strict": bool(re.search(rf"https://doi\.org/10\.64346/PLoP2025p{n:02d}(?!\d)", t)),
        "acm_ref_format": "ACM Reference Format" in t,
        "ref_format_year": g(r"ACM Reference Format:.{0,400}?\b(20\d\d)\."),
        "copyright_years": re.findall(r"(?:©|Copyright)\s*(\d{4})", t),
        "copyright_wording": sorted(set(re.findall(r"(is held by the author\(s\)|held by the owner/author\(s\))", t))),
        "ccs": bool(re.search(r"(?i)CCS Concepts", t)), "csd": bool(re.search(r"(?i)Categories and Subject Descriptors", t)),
        "general_terms": bool(re.search(r"(?i)General Terms", t)),
        "keywords": bool(re.search(r"(?i)\bkey ?words?\b", t)),
        "permission": "Permission to make digital or hard copies" in t,
        "ref_line_legacy": ({"text": legacy.group(1), "volume": legacy.group(2), "month": legacy.group(3), "year": legacy.group(4)} if legacy else None),
        "ref_line_in_proceedings": ({"ordinal": acm.group(1), "short": acm.group(2)} if acm else None),
        "venue_skamania": "Skamania" in t,
        "publication_date_footer": "Publication date" in t,
        "vol_no_article": g(r"(Vol\.\s*\d+,\s*No\.\s*\d+,\s*Article\s*\S*)"),
    }

def main(out_dir, files):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for f in files:
        f = Path(f)
        raw = f.read_bytes()
        stem = f.stem
        m = re.match(r"(\d+)-", stem)
        num = int(m.group(1)) if m else 0
        rec = {"stem": stem, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
               "header": raw[:8].decode("latin-1").strip()}
        pdf = pikepdf.open(f)
        rec.update(pdf_version=pdf.pdf_version, extension_level=pdf.extension_level, linearized=pdf.is_linearized,
                   encrypted=pdf.is_encrypted, pages=len(pdf.pages), qpdf_warnings=len(pdf.get_warnings()))
        di = pdf.docinfo
        rec["info"] = {k[1:]: sval(di[k]) for k in ("/Creator", "/Producer", "/Title", "/Subject", "/Keywords",
                                                  "/CreationDate", "/ModDate") if k in di}
        rec["info_author_present"] = "/Author" in di
        rec["info_author_sha"] = hashlib.sha256(sval(di["/Author"]).encode()).hexdigest() if "/Author" in di else None
        root = pdf.Root
        vp = root.get("/ViewerPreferences")
        rec["catalog"] = {"lang": sval(root.get("/Lang")), "page_mode": sval(root.get("/PageMode")),
                          "display_doc_title": (sval(vp.get("/DisplayDocTitle")) if vp is not None else None),
                          "marked": sval(root.MarkInfo.get("/Marked")) if "/MarkInfo" in root else None,
                          "struct_tree": "/StructTreeRoot" in root, "has_xmp": "/Metadata" in root,
                          "output_intents": "/OutputIntents" in root, "version_key": sval(root.get("/Version"))}
        rec["xmp"] = xmp_props(pdf)
        sizes = collections.Counter()
        tabs = collections.Counter()
        for p in pdf.pages:
            mb = [float(x) for x in p.mediabox]
            sizes[f"{mb[2]-mb[0]:.0f}x{mb[3]-mb[1]:.0f}"] += 1
            tabs[sval(p.get("/Tabs"))] += 1
        rec["page_sizes"], rec["tabs"] = dict(sizes), dict(tabs)
        rec["struct"] = walk_struct(pdf)
        rec["outline"] = outline(pdf)
        rec["named_dests"] = dests(pdf)
        rec["annots"], rec["link_hosts"] = annots(pdf)
        rec["fonts"] = pdffonts(f)
        doc = pymupdf.open(f)
        mu_pages = [pg.get_text() for pg in doc]
        pop = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace")
        rec["text_poppler"] = text_stats(pop)
        rec["text_mupdf"] = text_stats("".join(mu_pages))
        rec["empty_text_pages"] = [i + 1 for i, t in enumerate(mu_pages) if len(t.strip()) < 5]
        rec["image_only_pages"] = [i + 1 for i, pg in enumerate(doc) if len(mu_pages[i].strip()) < 5 and pg.get_images()]
        rec["layout"] = layout(doc)
        p1 = mu_pages[0]
        Path("/tmp/plop2025/tx").mkdir(exist_ok=True)
        Path(f"/tmp/plop2025/tx/{stem}.p1.txt").write_text(p1)
        rec["furniture"] = furniture(p1, num)
        rec["footer_pubdate_pages"] = sum(1 for t in mu_pages if "Publication date" in t)
        (out / f"{stem}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
        print(stem, "ok", rec["pages"], "pp", flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
````

</details>

<details><summary>summarize_vera.py (reduce the validator reports to rule IDs and counts)</summary>

````python
#!/usr/bin/env python3
"""Reduce veraPDF JSON reports in ua/ to json/vera_summary.json (rule IDs, counts, descriptions)."""
import json, glob, re, os
out, rules = {}, {}
for f in sorted(glob.glob('/tmp/plop2025/ua/*.json')):
    stem, prof = re.match(r'.*/(.+)\.(ua[12])\.json$', f).groups()
    d = json.load(open(f))['report']
    job = d['jobs'][0]
    vr = job.get('validationResult')
    ent = {'build': {b['id']: b['version'] for b in d['buildInformation']['releaseDetails']},
           'exit_status': job.get('itemDetails', {}).get('name', '')}
    if not vr:
        ent.update(error=json.dumps(job.get('taskResult') or job)[:300])
        out.setdefault(stem, {})[prof] = ent
        continue
    v = vr[0]
    det = v['details']
    ent.update(profile=v['profileName'], compliant=v['compliant'], job_end=v['jobEndStatus'],
               passed_rules=det['passedRules'], failed_rules=det['failedRules'],
               passed_checks=det['passedChecks'], failed_checks=det['failedChecks'], failed=[])
    for r in det.get('ruleSummaries', det.get('rules', [])):
        if r.get('status') != 'failed' and r.get('ruleStatus') != 'FAILED':
            continue
        rid = f"§{r['clause']}-{r['testNumber']}"
        ent['failed'].append({'id': rid, 'checks': r['failedChecks']})
        rules.setdefault(prof, {})[rid] = {'spec': r.get('specification'), 'description': r['description'], 'test': r.get('test')}
    out.setdefault(stem, {})[prof] = ent
json.dump({'per_file': out, 'rules': rules}, open('/tmp/plop2025/json/vera_summary.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'files;', {p: len(r) for p, r in rules.items()}, 'distinct failing rules')
````

</details>

<details><summary>citations.py (citation-marker heuristic)</summary>

````python
#!/usr/bin/env python3
"""Heuristic citation-marker counts from Poppler full-text extraction (indicative only)."""
import glob, json, re, subprocess
from pathlib import Path
B = Path('/tmp/plop2025')
NUM = re.compile(r'\[\d{1,3}(?:\s*[,–-]\s*\d{1,3})*\]')
AY = re.compile(r"\((?!PLoP)(?:[A-Z][\w'’\-]+(?: et al\.?)?(?:,? (?:and|&) [A-Z][\w'’\-]+)?),? (?:19|20)\d\d[a-z]?(?:[;,][^)]{0,80})?\)")
NARR = re.compile(r"[A-Z][a-z][\w'’\-]+(?: et al\.?)? \((?:19|20)\d\d[a-z]?\)")
LAB = re.compile(r"\[[A-Z][A-Za-z+&\-]{1,12}\d{2,4}[a-z]?(?:[;,] ?[A-Z][A-Za-z+&\-]{1,12}\d{2,4}[a-z]?)*\]")
out = {}
for f in sorted(glob.glob(str(B / 'pdf/[0-9]*.pdf'))):
    stem = Path(f).stem
    t = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout
    t = re.sub(r'\s+', ' ', t)
    i = max(t.rfind('REFERENCES'), t.rfind('References'))
    body = t[:i] if i > len(t) // 3 else t
    n = len(NUM.findall(body)); a = len(AY.findall(body)) + len(NARR.findall(body)); l = len(LAB.findall(body))
    c = {'bracketed numeric': n, 'author-year': a, 'bracketed label': l}
    top = max(c, key=c.get)
    style = top if c[top] >= 5 and c[top] > 2 * sorted(c.values())[-2] else ('none detected' if max(c.values()) < 5 else 'mixed/unclear')
    out[stem] = {'bracket_numeric': n, 'author_year': a, 'bracket_label': l, 'refs_heading_found': i > len(t) // 3, 'style': style}
json.dump(out, open(B / 'json/citations.json', 'w'), indent=1)
for k, v in out.items(): print(k, v)
````

</details>

<details><summary>render.py (page renders for the visual review; renders are not published)</summary>

````python
#!/usr/bin/env python3
"""Scratch renders (never committed): first-page contact sheets and detail pages via PyMuPDF."""
import glob, sys
from pathlib import Path
import fitz
from PIL import Image, ImageDraw
B = Path('/tmp/plop2025'); (B / 'render').mkdir(exist_ok=True)
def page_img(pdf, pno, dpi):
    d = fitz.open(pdf); pix = d[pno].get_pixmap(dpi=dpi); im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples); d.close(); return im
files = sorted(glob.glob(str(B / 'pdf/[0-9]*.pdf')), key=lambda f: int(Path(f).stem.split('-')[0]))
W, H, cols = 425, 550, 4
for k in range(0, len(files), 8):
    chunk = files[k:k + 8]; sheet = Image.new('RGB', (cols * W, 2 * (H + 18)), 'white'); dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        im = page_img(f, 0, 50); im.thumbnail((W - 6, H)); x, y = (i % cols) * W + 3, (i // cols) * (H + 18)
        sheet.paste(im, (x, y + 16)); dr.text((x + 2, y + 2), Path(f).stem, fill='black')
    sheet.save(B / 'render' / f'sheet{k // 8 + 1}.png')
details = [('16-vranic', 0), ('16-vranic', 3), ('13-ureel', 0), ('13-ureel', 9), ('28-vranic', 0), ('22-vranic', 0), ('04-reid', 0), ('44-ayloo', 0), ('24-corneli', 0)]
for stem, p in details:
    page_img(B / 'pdf' / f'{stem}.pdf', p, 80).save(B / 'render' / f'{stem}.p{p + 1}.png')
for stem, p in [('5-basil', 0), ('5-basil', 3), ('5-basil', 9)]:
    page_img(B / 'pdf_c3' / f'{stem}.pdf', p, 80).save(B / 'render' / f'{stem}.p{p + 1}.png')
print('done')
````

</details>

<details><summary>make_report.py (engine and family classification, detail tables A, A2, B1 to B4b, appendices)</summary>

````python
#!/usr/bin/env python3
"""Assemble report tables from json/inspect/*.json, json/vera_summary.json, json/browser_meta.json,
json/index_scrape_raw.json and json/titles.json. Writes Markdown fragments to out/."""
import collections, glob, json, re
from pathlib import Path

B = Path('/tmp/plop2025'); OUT = B / 'out'; OUT.mkdir(exist_ok=True)
R = {Path(f).stem: json.load(open(f)) for f in glob.glob(str(B / 'json/inspect/*.json'))}
V = json.load(open(B / 'json/vera_summary.json'))
META = json.load(open(B / 'json/browser_meta.json'))
for _r in R.values():
    _r['catalog'] = {k: (None if v == 'None' else v) for k, v in _r['catalog'].items()}
IDX = json.load(open(B / 'json/index_scrape_raw.json'))
TITLES = {t['number']: t['title'].strip('"') for t in json.load(open(B / 'json/titles.json'))}
NOT_PAPER = {'5-basil', 'circle3-paper', 'PLoP2025ProceedingsFrontmatter'}
STEMS = sorted((s for s in R if s not in NOT_PAPER), key=lambda s: int(s.split('-')[0]))
num = lambda s: int(s.split('-')[0])
esc = lambda x: str(x).replace('|', '\\|')
IDX_ORDER = [e['number'] for e in IDX['entries']]
GROUP = {e['number']: re.sub(r'^Group (.+?)led by.*$', r'\1', e['group']).strip() for e in IDX['entries']}
STEM_OF = {num(s): s for s in STEMS}

def meta_for(stem):
    m = META.get(stem) or META.get(stem + '.pdf') or {}
    return m
def norm(s): return re.sub(r'[^a-z0-9]+', '', (s or '').lower())
def p1(stem): return re.sub(r'\s+', ' ', (B / 'tx' / f'{stem}.p1.txt').read_text())

def classify(stem):
    r = R[stem]; i = r['info']; c = i.get('Creator') or ''; p = i.get('Producer') or ''
    acm = re.search(r'acmart (\d{4}/\d\d/\d\d) (v[\d.]+)', c)
    if 'LaTeX' in c or re.search(r'pdfTeX|LuaHBTeX|XeTeX|LuaTeX', p, re.I):
        eng = 'LaTeX'
        if re.search(r'LuaHBTeX', p, re.I): tex = 'LuaHBTeX ' + re.search(r'(?:Version |-)([\d.]+)', p).group(1)
        elif 'MiKTeX' in p: tex = 'MiKTeX-pdfTeX ' + re.search(r'\(([\d.]+)\)', p).group(1)
        else: tex = 'pdfTeX ' + (re.search(r'1\.40\.\d+', p).group(0) if re.search(r'1\.40\.\d+', p) else p)
    elif 'Google Docs' in p: eng, tex = 'Google Docs', 'Skia/PDF'
    elif 'Quartz' in p: eng, tex = ('Quartz (Creator "Word")' if c == 'Word' else 'Quartz (no Creator)'), 'macOS Quartz'
    elif 'Word' in c or 'Word' in p: eng, tex = 'Word', ('Acrobat PDFMaker' if 'PDFMaker' in c else ('iLovePDF post-processed' if 'ilovepdf' in p else 'Word export'))
    else: eng, tex = 'unknown', ''
    cols = (r['layout'] or {}).get('columns')
    if acm: fam = 'acmart-1col' if cols == 1 else 'acmart-2col'; ev = 'D'
    elif eng == 'LaTeX': fam, ev = 'LaTeX-hyperref', 'P'
    elif stem in ('02-xiong', '07-brown'): fam, ev = 'custom/unknown', 'U'
    else: fam, ev = 'Word-style', 'P'
    return {'engine': eng, 'tex': tex, 'acmart': (acm.group(1) + ' ' + acm.group(2)) if acm else None, 'family': fam, 'evidence': ev}

C = {s: classify(s) for s in STEMS}
for s in NOT_PAPER: C[s] = classify(s)

def types(r): return collections.Counter(f['type'] for f in r['fonts'])
def t1only(r): return all(f['type'] == 'Type 1' for f in r['fonts'])
def anomalies(r):
    out = []
    for lab, k in (('Poppler', 'text_poppler'), ('MuPDF', 'text_mupdf')):
        t = r[k]; a = []
        for key, name in (('fffd', 'U+FFFD'), ('cid', '(cid:'), ('pua', 'PUA'), ('ctrl', 'ctrl chars'), ('lig', 'ligature codepoints')):
            if t[key]: a.append(f'{name}×{t[key]}')
        if t['E_circ'] >= 10: a.append(f'Ê×{t["E_circ"]}')
        if t['mid_dot'] >= 10: a.append(f'·×{t["mid_dot"]}')
        if a: out.append((lab, a))
    if r['empty_text_pages']: out.append(('empty pages', [str(r['empty_text_pages'])]))
    if len(out) == 2 and out[0][1] == out[1][1] and out[0][0] == 'Poppler': return 'both: ' + ', '.join(out[0][1])
    return '; '.join(f'{l}: ' + ', '.join(a) for l, a in out) or 'clean'

def ref_family(stem):
    """Return (style, deviation) for the first-page reference line."""
    r = R[stem]; t = p1(stem)
    if 'ACM Reference Format' not in t: return 'none (no ACM Reference Format)', None
    if re.search(r'In Proceedings of (?:the )?\d+\w\w Conference on Pattern Languages', t) or re.search(r'In Proceedings of (?:the )?\d*\w*\s*Conference on Pattern Languages', t) and not re.search(r'HILLSIDE (?:32nd )?Proc', t) and 'HILLSIDE Proceedings of' not in t and not re.search(r'Proceedings of the 32nd Conference on Pattern Languages of Programs, People, and Practices \(October', t):
        return 'In Proceedings of (acmart default)', None
    if re.search(r'HILLSIDE Proc\.', t) and not re.search(r'HILLSIDE 32nd', t):
        m = re.search(r'HILLSIDE Proc\..{0,120}?\b(\d{1,2}) \(([A-Z][a-z]+) (\d{4})\)', t)
        flag = None if m and m.groups() == ('32', 'October', '2025') else (f'{m.group(1)} ({m.group(2)} {m.group(3)})' if m else 'no vol/date matched')
        return 'HILLSIDE Proc. (abbreviated legacy)', flag
    if re.search(r'HILLSIDE Proceedings of', t): return 'HILLSIDE Proceedings of (spelled out)', None
    return 'custom', None

def info_title_status(stem):
    r = R[stem]; t = r['info'].get('Title')
    if not t: return 'absent'
    return 'matches' if norm(t) == norm(TITLES[num(stem)]) else 'differs'

def vstat(stem, prof):
    e = V['per_file'][stem][prof]; return e['failed_rules'], e['failed_checks'], e['compliant']

AGG = {}
# ---------------- Table A (inventory) ----------------
rows = ['| # | Group | Title (as listed in the official index) | PDF | HTTP | Bytes | Pages | Last-Modified (UTC) |', '|---|---|---|---|---|---|---|---|']
for n in IDX_ORDER:
    s = STEM_OF[n]; m = meta_for(s)
    rows.append(f"| {n} | {esc(GROUP[n])} | {esc(TITLES[n])} | `{s}.pdf` | {m.get('status')} | {R[s]['bytes']:,} | {R[s]['pages']} | {esc((m.get('last_modified') or '').replace(' GMT', ''))} |")
(OUT / 'tableA.md').write_text('\n'.join(rows) + '\n')
h = ['| File | Bytes | SHA-256 (of the bytes inspected; equals the browser-side hash) |', '|---|---|---|']
for s in sorted(STEMS, key=num) + ['PLoP2025ProceedingsFrontmatter']:
    m = meta_for(s)
    assert m.get('sha256') == R[s]['sha256'], s
    h.append(f"| `{s}.pdf` | {R[s]['bytes']:,} | `{R[s]['sha256']}` |")
(OUT / 'tableA2_hashes.md').write_text('\n'.join(h) + '\n')
AGG['bytes_total_papers'] = sum(R[s]['bytes'] for s in STEMS); AGG['pages_total'] = sum(R[s]['pages'] for s in STEMS)

# ---------------- B1 engine / template ----------------
def short_prod(s):
    r = R[s]; p = r['info'].get('Producer') or '(none)'
    p = re.sub(r' kpathsea version [\d.]+', '', p); p = re.sub(r'Version 3\.141592653-2\.6-', '', p)
    return p
rows = ['| # | Engine (Creator/Producer) | TeX / export detail | acmart (Creator, verbatim date/version) | PDF | Template family | Ev. |', '|---|---|---|---|---|---|---|']
for s in STEMS:
    c = C[s]; r = R[s]
    rows.append(f"| {num(s)} | {esc(c['engine'])} | {esc(c['tex'])}; Producer: {esc(short_prod(s))} | {c['acmart'] or '—'} | {r['pdf_version']} | {c['family']} | {c['evidence']} |")
(OUT / 'tableB1.md').write_text('\n'.join(rows) + '\n')

# ---------------- B2 fonts / extraction ----------------
rows = ['| # | Font objects | By pdffonts type | Non-embedded | No ToUnicode | Type 3 | Type-1-only | Text extraction anomalies |', '|---|---|---|---|---|---|---|---|']
for s in STEMS:
    r = R[s]; t = types(r)
    rows.append(f"| {num(s)} | {len(r['fonts'])} | {', '.join(f'{k} {v}' for k, v in sorted(t.items()))} | {sum(1 for f in r['fonts'] if not f['emb'])} | {sum(1 for f in r['fonts'] if not f['uni'])} | {t.get('Type 3', 0)} | {'yes' if t1only(r) else 'no'} | {esc(anomalies(r))} |")
(OUT / 'tableB2.md').write_text('\n'.join(rows) + '\n')

# ---------------- B3 layout / furniture ----------------
def isbn_label(r):
    labs = [x['label'] or '(none)' for x in r['furniture']['isbn']]
    return ' + '.join(sorted(set(labs))) + (f' (×{len(labs)})' if len(labs) > 1 and len(set(labs)) == 1 else '')
def doi_state(r, n):
    f = r['furniture']
    if f['doi_strict']: return 'ok'
    return esc(f['doi_printed'].replace('https://doi.org/10.64346/', '…/') if f['doi_printed'] else 'absent')
rows = ['| # | Pages | Page (pt) | Cols | Body font @ pt | Chars/line (median) | Margins L/R (pt) | ISBN label | Printed DOI | Reference-line family (deviation) | Ref. format yr / © yr | CCS / CSD |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
for s in STEMS:
    r = R[s]; l = r['layout']; f = r['furniture']; fam, flag = ref_family(s)
    cy = '+'.join(sorted(set(f['copyright_years'])))
    cc = ('CCS' if f['ccs'] else '') + ('CSD' if f['csd'] else '')
    rows.append(f"| {num(s)} | {r['pages']} | {', '.join(r['page_sizes'])} | {l.get('columns')} | {esc(l.get('body_font'))} @ {l.get('body_size')} | {l.get('cpl_median'):g} | {l.get('margin_left')}/{l.get('margin_right')} | {esc(isbn_label(r))} | {doi_state(r, num(s))} | {esc(fam)}{' (' + esc(flag) + ')' if flag else ''} | {f['ref_format_year'] or '—'} / {cy} | {cc or ('General Terms only' if f['general_terms'] else 'none')} |")
(OUT / 'tableB3.md').write_text('\n'.join(rows) + '\n')

# ---------------- B4a tagging / navigation ----------------
def alt(st, role):
    a = (st or {}).get('alt', {}).get(role)
    if not a: return '—'
    tot = sum(a.values()) - a.get('actualtext', 0)
    return f"{a.get('alt', 0)}/{tot}" + (f" (+{a['alt_empty']} empty)" if a.get('alt_empty') else '')
rows = ['| # | Tagged | Struct. elements | Headings (skips) | Figure alt/total | Formula alt/total | Links tagged/total (ext/int) | Link /Contents | Bookmarks (depth) | Named dests | /Lang | DisplayDocTitle | /Tabs S pages |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for s in STEMS:
    r = R[s]; st = r['struct']; a = r['annots']; c = r['catalog']
    tabs = r['tabs'].get('/S', 0)
    rows.append(f"| {num(s)} | {'yes' if c['marked'] == 'True' else 'no'} | {st['elements'] if st else '—'} | {(str(st['headings']) + ' (' + str(st['heading_skips']) + ')') if st else '—'} | {alt(st, '/Figure')} | {alt(st, '/Formula')} | {a.get('links_with_structparent', 0)}/{a.get('links', 0)} ({a.get('links_external', 0)}/{a.get('links_internal', 0)}) | {a.get('links_with_contents', 0)} | {r['outline']['items'] or '—'}{(' (' + str(r['outline']['depth']) + ')') if r['outline']['items'] else ''} | {r['named_dests'] or '—'} | {c['lang'] or 'unset'} | {c['display_doc_title'] or '—'} | {tabs}/{r['pages']} |")
(OUT / 'tableB4a.md').write_text('\n'.join(rows) + '\n')

# ---------------- B4b metadata / validation ----------------
rows = ['| # | Info Title vs index | Info Subject / Keywords | XMP | XMP claims | veraPDF UA-1 failed rules / checks | veraPDF UA-2 failed rules / checks |', '|---|---|---|---|---|---|---|']
for s in STEMS:
    r = R[s]; x = r['xmp']; i = r['info']
    claims = []
    if x:
        if 'pdfaid:part' in x: claims.append('pdfaid:part ' + x['pdfaid:part'] + x.get('pdfaid:conformance', ''))
        if 'pdfuaid:part' in x: claims.append('pdfuaid:part ' + x['pdfuaid:part'])
    u1 = vstat(s, 'ua1'); u2 = vstat(s, 'ua2')
    rows.append(f"| {num(s)} | {info_title_status(s)} | {'S' if i.get('Subject') else '–'} / {'K' if i.get('Keywords') else '–'} | {len(x) if x else 'none'} props | {', '.join(claims) or '—'} | {u1[0]} / {u1[1]:,} | {u2[0]} / {u2[1]:,} |")
(OUT / 'tableB4b.md').write_text('\n'.join(rows) + '\n')

# ---------------- acmart XMP audit ----------------
EXP_PUB = 'Proceedings of 32nd Conference on Pattern Languages of Programs, People, and Practices (PLoP 2025)'
rows = ['| # | prism:doi | prism:isbn | pageCount = pages | dc:title = Info Title | volume / number | publicationName | aggregationType | dc:source |', '|---|---|---|---|---|---|---|---|---|']
acm_stems = [s for s in STEMS if C[s]['acmart']]
for s in acm_stems:
    r = R[s]; x = r['xmp']; n = num(s)
    pub = x.get('prism:publicationName', '')
    pubs = 'expected' if pub == EXP_PUB else esc(pub)
    rows.append(f"| {n} | {'ok' if x.get('prism:doi') == f'10.64346/PLoP2025p{n:02d}' else esc(x.get('prism:doi'))} | {'ok' if x.get('prism:isbn') == '978-1-941652-22-0' else esc(x.get('prism:isbn'))} | {'ok' if x.get('prism:pageCount') == str(r['pages']) else esc(x.get('prism:pageCount'))} | {'ok' if x.get('dc:title') == r['info'].get('Title') else 'differs'} | {x.get('prism:volume', '—')} / {x.get('prism:number', '—')} | {pubs} | {x.get('prism:aggregationType', '—')} | {esc(x.get('dc:source', '—'))} |")
(OUT / 'xmp_audit.md').write_text('\n'.join(rows) + '\n')

# ---------------- veraPDF appendices ----------------
for prof, name in (('ua1', 'UA-1'), ('ua2', 'UA-2')):
    rows = [f'| # | Failed rule IDs (checks) — {name} |', '|---|---|']
    for s in STEMS:
        e = V['per_file'][s][prof]
        rows.append(f"| {num(s)} | {', '.join(f'{x['id']} ({x['checks']:,})' for x in sorted(e['failed'], key=lambda x: x['id'])) or 'none'} |")
    (OUT / f'appendixA_{prof}.md').write_text('\n'.join(rows) + '\n')
    rows = [f'| Rule ID | Papers failing (of 31) | Description (verbatim from the {name} profile, veraPDF 1.30.4) |', '|---|---|---|']
    cnt = collections.Counter(x['id'] for s in STEMS for x in V['per_file'][s][prof]['failed'])
    for rid, n in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])):
        rows.append(f"| {rid} | {n} | {esc(V['rules'][prof][rid]['description'])} |")
    (OUT / f'appendixB_{prof}.md').write_text('\n'.join(rows) + '\n')
    AGG[f'rule_counts_{prof}'] = cnt.most_common()

# ---------------- verbatim Creator/Producer ----------------
rows = ['| File | Creator (verbatim) | Producer (verbatim) |', '|---|---|---|']
for s in sorted(R, key=lambda s: (s in NOT_PAPER, num(s) if s[0].isdigit() else 999)):
    i = R[s]['info']
    rows.append(f"| `{s}.pdf` | {esc(i.get('Creator') or '(absent)')} | {esc(i.get('Producer') or '(absent)')} |")
(OUT / 'appendixC.md').write_text('\n'.join(rows) + '\n')

# ---------------- aggregates ----------------
A = AGG
A['engine'] = collections.Counter(C[s]['engine'] for s in STEMS)
A['engine_members'] = {k: [num(s) for s in STEMS if C[s]['engine'] == k] for k in A['engine']}
A['tex'] = collections.Counter(C[s]['tex'].split(' ')[0] for s in STEMS if C[s]['engine'] == 'LaTeX')
A['family'] = {k: [num(s) for s in STEMS if C[s]['family'] == k] for k in sorted(set(C[s]['family'] for s in STEMS))}
A['acmart_versions'] = {v: [num(s) for s in STEMS if C[s]['acmart'] and C[s]['acmart'].endswith(v)] for v in sorted(set(C[s]['acmart'].split(' ')[1] for s in STEMS if C[s]['acmart']))}
A['pdf_versions'] = collections.Counter(R[s]['pdf_version'] for s in STEMS)
A['pdf_version_members'] = {k: [num(s) for s in STEMS if R[s]['pdf_version'] == k] for k in A['pdf_versions']}
A['page_sizes'] = collections.Counter(next(iter(R[s]['page_sizes'])) for s in STEMS)
A['fonts_total'] = collections.Counter(f['type'] for s in STEMS for f in R[s]['fonts'])
A['font_objects'] = sum(len(R[s]['fonts']) for s in STEMS)
A['fonts_nonemb'] = [(num(s), f['name']) for s in STEMS for f in R[s]['fonts'] if not f['emb']]
A['fonts_nouni_objects'] = sum(1 for s in STEMS for f in R[s]['fonts'] if not f['uni'])
A['papers_nouni'] = [num(s) for s in STEMS if any(not f['uni'] for f in R[s]['fonts'])]
A['type1_only'] = [num(s) for s in STEMS if t1only(R[s])]
A['type3_total'] = sum(1 for s in STEMS for f in R[s]['fonts'] if f['type'] == 'Type 3')
A['type1_only_full_clean'] = [num(s) for s in STEMS if t1only(R[s]) and all(f['emb'] and f['uni'] for f in R[s]['fonts']) and anomalies(R[s]) == 'clean']
A['cid_type0c'] = [num(s) for s in STEMS if any(f['type'] == 'CID Type 0C' for f in R[s]['fonts'])]
A['text_anomalous'] = {num(s): anomalies(R[s]) for s in STEMS if anomalies(R[s]) != 'clean'}
A['tagged'] = [num(s) for s in STEMS if R[s]['catalog']['marked'] == 'True']
A['structtree'] = [num(s) for s in STEMS if R[s]['catalog']['struct_tree']]
A['links_any'] = sum(1 for s in STEMS if R[s]['annots'].get('links'))
A['links_with_contents'] = sum(R[s]['annots'].get('links_with_contents', 0) for s in STEMS)
A['bookmarks'] = [num(s) for s in STEMS if R[s]['outline']['items']]
A['bookmarks_by_engine'] = {k: [num(s) for s in STEMS if R[s]['outline']['items'] and C[s]['engine'].startswith(k)] for k in ('LaTeX', 'Word', 'Quartz', 'Google')}
A['dests'] = [num(s) for s in STEMS if R[s]['named_dests']]
A['lang'] = collections.Counter(R[s]['catalog']['lang'] or 'unset' for s in STEMS)
A['ddt_true'] = [num(s) for s in STEMS if R[s]['catalog']['display_doc_title'] == 'True']
A['pagemode_outlines'] = [num(s) for s in STEMS if R[s]['catalog']['page_mode'] == '/UseOutlines']
A['tabs_S'] = [num(s) for s in STEMS if R[s]['tabs'].get('/S') == R[s]['pages']]
A['xmp'] = [num(s) for s in STEMS if R[s]['xmp']]
A['pdfaid'] = [num(s) for s in STEMS if R[s]['xmp'] and 'pdfaid:part' in R[s]['xmp']]
A['pdfuaid'] = [num(s) for s in STEMS if R[s]['xmp'] and 'pdfuaid:part' in R[s]['xmp']]
A['info_title'] = collections.Counter(info_title_status(s) for s in STEMS)
A['info_title_differs'] = [(num(s), R[s]['info'].get('Title')) for s in STEMS if info_title_status(s) == 'differs']
A['info_subject'] = sum(1 for s in STEMS if R[s]['info'].get('Subject')); A['info_keywords'] = sum(1 for s in STEMS if R[s]['info'].get('Keywords'))
A['struct_totals'] = {'headings': sum(R[s]['struct']['headings'] for s in STEMS if R[s]['struct']),
                      'fig': collections.Counter(k for s in STEMS if R[s]['struct'] for k, v in R[s]['struct']['alt'].get('/Figure', {}).items() for _ in range(v) if k != 'actualtext'),
                      'formula': collections.Counter(k for s in STEMS if R[s]['struct'] for k, v in R[s]['struct']['alt'].get('/Formula', {}).items() for _ in range(v) if k != 'actualtext')}
A['author_groups'] = collections.Counter(R[s]['info_author_sha'] for s in STEMS if R[s]['info_author_sha'])
A['author_groups_members'] = {g[:8]: [num(s) for s in STEMS if R[s]['info_author_sha'] == g] for g in A['author_groups']}
A['isbn_all'] = all(R[s]['furniture']['isbn'] for s in STEMS); A['permission_all'] = all(R[s]['furniture']['permission'] for s in STEMS)
A['doi_strict'] = [num(s) for s in STEMS if R[s]['furniture']['doi_strict']]
A['doi_dev'] = {num(s): R[s]['furniture']['doi_printed'] for s in STEMS if not R[s]['furniture']['doi_strict']}
A['ref_family'] = collections.Counter(ref_family(s)[0] for s in STEMS)
A['ref_flags'] = {num(s): ref_family(s)[1] for s in STEMS if ref_family(s)[1]}
A['acm_ref_format'] = [num(s) for s in STEMS if R[s]['furniture']['acm_ref_format']]
A['ccs'] = [num(s) for s in STEMS if R[s]['furniture']['ccs']]; A['csd'] = [num(s) for s in STEMS if R[s]['furniture']['csd']]
A['neither_ccs_csd'] = [num(s) for s in STEMS if not R[s]['furniture']['ccs'] and not R[s]['furniture']['csd']]
A['columns'] = collections.Counter((R[s]['layout'] or {}).get('columns') for s in STEMS)
A['pubdate_footer'] = {num(s): R[s]['footer_pubdate_pages'] for s in STEMS if R[s]['footer_pubdate_pages']}
A['vol_no_article'] = {num(s): R[s]['furniture']['vol_no_article'] for s in STEMS if R[s]['furniture']['vol_no_article']}
A['isbn_labels'] = {num(s): isbn_label(R[s]) for s in STEMS}
A['copyright_years'] = {num(s): R[s]['furniture']['copyright_years'] for s in STEMS}
A['ref_format_year'] = collections.Counter(R[s]['furniture']['ref_format_year'] for s in STEMS)
ws = [s for s in STEMS if C[s]['family'] == 'Word-style' or C[s]['family'] == 'custom/unknown']
A['word_margin_cluster'] = [num(s) for s in STEMS if not C[s]['engine'] == 'LaTeX' and abs(R[s]['layout']['margin_left'] - 69) < 1.0 and abs(R[s]['layout']['margin_right'] - 66.7) < 1.0]
A['vera'] = {}
for prof in ('ua1', 'ua2'):
    rs = [V['per_file'][s][prof] for s in STEMS]
    A['vera'][prof] = {'compliant': sum(1 for e in rs if e['compliant']), 'failed_rules': sorted(e['failed_rules'] for e in rs), 'failed_checks': sorted(e['failed_checks'] for e in rs),
                       'lowest_checks': sorted((e['failed_checks'], num(s)) for s, e in zip(STEMS, rs))[:5]}
A['ua2_only_6_1_1'] = [num(s) for s in STEMS if [x['id'] for x in V['per_file'][s]['ua2']['failed']] == ['§6.1-1']]
A['ua2_61_1'] = sum(1 for s in STEMS if any(x['id'] == '§6.1-1' for x in V['per_file'][s]['ua2']['failed']))
A['versions'] = V['per_file']['16-vranic']['ua1']['build']
A['circle3'] = {s: {'ua1': V['per_file'][s]['ua1'], 'ua2': V['per_file'][s]['ua2']} for s in ('5-basil', 'circle3-paper')}
A['front'] = {'ua1': V['per_file']['PLoP2025ProceedingsFrontmatter']['ua1'], 'ua2': V['per_file']['PLoP2025ProceedingsFrontmatter']['ua2']}
(OUT / 'aggregates.json').write_text(json.dumps(A, indent=1, default=str, ensure_ascii=False))
print('tables written:', sorted(p.name for p in OUT.glob('*.md')))
````

</details>

<details><summary>make_compact.py (compact one-row-per-paper table)</summary>

````python
#!/usr/bin/env python3
"""One-row-per-paper comparison table (reuses the helpers of make_report.py). Writes out/tableC_compact.md."""
import sys
sys.path.insert(0, '/tmp/plop2025/gen')
import make_report as M
R, C, V = M.R, M.C, M.V
ABBR = {'Type 1': 'T1', 'TrueType': 'TT', 'CID TrueType': 'CID-TT', 'CID Type 0C': 'CID-T0C', 'Type 3': 'T3'}
FAM = {'acmart-1col': 'acmart 1-col', 'acmart-2col': 'acmart 2-col', 'LaTeX-hyperref': 'LaTeX + hyperref only',
       'Word-style': 'Word-style', 'custom/unknown': 'custom/unknown'}
ENG = {'Quartz (Creator "Word")': 'macOS Quartz (Creator "Word")', 'Quartz (no Creator)': 'macOS Quartz (no Creator)'}
URL = 'https://plopcon.org/proceedings/plop/2025/papers/{}.pdf'
rows = ['| # | Paper (official PDF) | Engine | Template family (evidence) | Fonts: types; embedding; ToUnicode | Layout | Tagging | veraPDF UA-1 / UA-2 (failed rules / checks) | Metadata and navigation |',
        '|---|---|---|---|---|---|---|---|---|']
for s in M.STEMS:
    n = M.num(s); r = R[s]; c = C[s]; l = r['layout']; st = r['struct']; f = r['furniture']; k = r['catalog']
    t = M.types(r); nf = len(r['fonts'])
    ty = ', '.join(f'{ABBR[a]} {b}' for a, b in sorted(t.items()))
    nonemb = sum(1 for x in r['fonts'] if not x['emb']); nouni = sum(1 for x in r['fonts'] if not x['uni'])
    fonts = f"{ty}; {'all embedded' if not nonemb else str(nonemb) + ' not embedded'}; {'all mapped' if not nouni else f'{nouni}/{nf} unmapped'}"
    ver = f" v{c['acmart'].split(' v')[1]}" if c['acmart'] else ''
    tmpl = f"{FAM[c['family']]}{ver} ({c['evidence']})"
    layout = f"{l.get('columns')}-col, {r['page_sizes'] and list(r['page_sizes'])[0]}, {l.get('body_font')} {l.get('body_size')} pt, ~{l.get('cpl_median'):g} cpl"
    if st:
        tag = f"tagged; {st['elements']} elems, {st['headings']} H; Fig alt {M.alt(st, '/Figure')}"
        if M.alt(st, '/Formula') != '—': tag += f"; Formula alt {M.alt(st, '/Formula')}"
    else: tag = 'untagged'
    u1 = V['per_file'][s]['ua1']; u2 = V['per_file'][s]['ua2']
    vv = f"{u1['failed_rules']} / {u1['failed_checks']:,} · {u2['failed_rules']} / {u2['failed_checks']:,}"
    o = r['outline']; nd = r['named_dests']
    meta = [f"Lang {k['lang'] or 'unset'}", 'DisplayDocTitle' if k['display_doc_title'] == 'True' else 'no DisplayDocTitle',
            f"{o['items']} bookmarks" if o and o.get('items') else 'no bookmarks', f"{nd} dests" if nd else 'no dests',
            f"{r['annots'].get('links', 0)} links", 'XMP' if k['has_xmp'] else 'no XMP', f"Info Title {M.info_title_status(s)}"]
    rows.append(f"| {n}{' (IRW)' if 'IRW' in M.GROUP[n] or 'Report' in M.GROUP[n] else ''} | [{M.esc(M.TITLES[n])}]({URL.format(s)}) | {M.esc(c['tex'] if c['engine'] == 'LaTeX' else ENG.get(c['engine'], c['engine']))} | {tmpl} | {fonts} | {layout} | {tag} | {vv} | {'; '.join(meta)} |")
(M.OUT / 'tableC_compact.md').write_text('\n'.join(rows) + '\n')
print(len(rows) - 2, 'rows')
````

</details>

<details><summary>make_counts.py (counts by engine, family, feature and rule)</summary>

````python
#!/usr/bin/env python3
"""Counts-by-category tables and top-rule tables (reuses make_report.py helpers and out/aggregates.json).
Writes out/counts_engine.md, counts_family.md, counts_features.md, rules_ua1.md, rules_ua2.md, vera_dist.md."""
import collections, contextlib, io, json, statistics, sys
sys.path.insert(0, '/tmp/plop2025/gen')
with contextlib.redirect_stdout(io.StringIO()):
    import make_report as M
R, C, V, STEMS, num = M.R, M.C, M.V, M.STEMS, M.num
A = json.load(open(M.OUT / 'aggregates.json'))
N = len(STEMS)
lst = lambda xs: ', '.join(f'P{x:02d}' for x in sorted(xs)) if xs else '—'
FAM = {'acmart-1col': 'acmart, single column', 'acmart-2col': 'acmart, two column', 'LaTeX-hyperref': 'LaTeX + hyperref only (legacy-style)',
       'Word-style': 'Word-style', 'custom/unknown': 'custom / unknown'}
ENG = {'LaTeX': 'LaTeX', 'Word': 'Microsoft Word', 'Quartz (Creator "Word")': 'macOS Quartz, Creator "Word"',
       'Quartz (no Creator)': 'macOS Quartz, no Creator', 'Google Docs': 'Google Docs'}
tagged, bookm, t1only = set(A['tagged']), set(A['bookmarks']), set(A['type1_only'])

def w(name, text): (M.OUT / name).write_text(text)

# engine table
rows = ['| Production technology | Papers | Count (of 31) | Tagged | With bookmarks | Type-1-only fonts | Paper numbers |', '|---|---|---|---|---|---|---|']
for k in ('LaTeX', 'Word', 'Quartz (Creator "Word")', 'Quartz (no Creator)', 'Google Docs'):
    mem = A['engine_members'][k]
    rows.append(f"| {ENG[k]} | {len(mem)} | {len(mem)}/{N} | {len(tagged & set(mem))} | {len(bookm & set(mem))} | {len(t1only & set(mem))} | {lst(mem)} |")
rows.append(f"| **All** | **{N}** | **{N}/{N}** | **{len(tagged)}** | **{len(bookm)}** | **{len(t1only)}** | |")
lat = A['tex']
rows += ['', f"LaTeX engines (of 14): pdfTeX {lat['pdfTeX']}, MiKTeX-pdfTeX {lat['MiKTeX-pdfTeX']}, LuaHBTeX {lat['LuaHBTeX']}. "
         'Quartz = Producer "macOS … Quartz PDFContext". Word-engine variants: P14 (Creator is Acrobat PDFMaker), P43 (Producer names iLovePDF; its Arial object is the only non-embedded font in the corpus), P10 (no Producer).']
w('counts_engine.md', '\n'.join(rows) + '\n')

# family table
ev = collections.defaultdict(list)
for s in STEMS: ev[C[s]['evidence']].append(num(s))
rows = ['| Template family [I] | Evidence level | Papers | Count (of 31) | Paper numbers | Declared acmart versions |', '|---|---|---|---|---|---|']
lv = {'acmart-1col': 'D', 'acmart-2col': 'D', 'LaTeX-hyperref': 'P', 'Word-style': 'P', 'custom/unknown': 'U'}
for k in ('acmart-1col', 'acmart-2col', 'LaTeX-hyperref', 'Word-style', 'custom/unknown'):
    mem = A['family'][k]
    vers = collections.defaultdict(list)
    for s in STEMS:
        if num(s) in mem and C[s]['acmart']: vers[C[s]['acmart'].split(' ')[1]].append(num(s))
    vtxt = '; '.join(f"{v}: {lst(p)}" for v, p in sorted(vers.items())) or '—'
    rows.append(f"| {FAM[k]} | {lv[k]} | {len(mem)} | {len(mem)}/{N} | {lst(mem)} | {vtxt} |")
rows.append(f"| **All** | D {len(ev['D'])} · P {len(ev['P'])} · U {len(ev['U'])} · **S {len(ev.get('S', []))}** | **{N}** | **{N}/{N}** | | |")
rows += ['', 'Evidence levels (§3.4): **S** source-confirmed, **D** declared by generator metadata, **P** plausible from fingerprints, **U** unknown. '
         'No paper reaches S. The family label of D rows is the generator\'s own claim about class and version; the class option is not revealed by it.']
w('counts_family.md', '\n'.join(rows) + '\n')

# feature table
tf = A['fonts_total']
pv = A['pdf_version_members']
feat = []
def f(label, n, mem=None, note=''): feat.append(f"| {label} | {n if isinstance(n, str) else f'{n}/{N}'} | {lst(mem) if mem is not None else ''} | {note} |")
f('PDF header 1.3', len(pv['1.3']), pv['1.3']); f('PDF header 1.4', len(pv['1.4']), pv['1.4']); f('PDF header 1.5', len(pv['1.5']), pv['1.5'])
f('PDF header 1.6', len(pv['1.6']), pv['1.6']); f('PDF header 1.7', len(pv['1.7']), pv['1.7']); f('PDF 2.0', 0, [], 'none of the 31')
ps = collections.defaultdict(list)
for s in STEMS: ps[next(iter(R[s]['page_sizes']))].append(num(s))
f('Letter 612×792 pt', len(ps['612x792']), None); f('630×810 pt', len(ps['630x810']), ps['630x810']); f('A4 595×842 pt', len(ps['595x842']), ps['595x842'])
col = A['columns']; two = [num(s) for s in STEMS if (R[s]['layout'] or {}).get('columns') == 2]
f('Single-column body (heuristic)', col['1'], None); f('Two-column body (heuristic)', col['2'], two)
f('Type 3 font objects', 0, [], f"0 of {A['font_objects']} font objects")
f('Fonts: all objects Type 1', len(t1only), t1only, 'all LaTeX')
f('Fonts: all Type 1, embedded, ToUnicode, clean text', len(A['type1_only_full_clean']), A['type1_only_full_clean'])
f('Papers with at least one non-Type-1 font object', N - len(t1only), None, 'Poppler classification')
f('Papers with CID Type 0C font objects', len(A['cid_type0c']), A['cid_type0c'], 'LuaHBTeX output; Poppler lists it apart from Type 1')
f('Papers with a non-embedded font', len({n for n, _ in A['fonts_nonemb']}), [n for n, _ in A['fonts_nonemb']], 'one object (Arial)')
f('Papers with font objects lacking ToUnicode', len(A['papers_nouni']), A['papers_nouni'], f"{A['fonts_nouni_objects']} of {A['font_objects']} objects")
f('Text extraction anomalies (either extractor)', len(A['text_anomalous']), [int(k) for k in A['text_anomalous']], 'no U+FFFD, `(cid:`, private-use or empty-text pages anywhere')
f('Tagged (MarkInfo Marked true and structure tree)', len(tagged), tagged)
f('Any link annotation', A['links_any'], None, f"link /Contents on 0 links")
f('Bookmarks (outline)', len(bookm), bookm, f"{len(bookm & set(A['engine_members']['LaTeX']))}/14 LaTeX, {len(bookm & set(A['engine_members']['Word']))}/9 Word, 0/7 Quartz, 1/1 Google Docs")
f('Named destinations', len(A['dests']), A['dests'])
f('/Lang set', N - A['lang']['unset'], None, f"en {A['lang']['en']}, en-US {A['lang']['en-US']}, unset {A['lang']['unset']}")
f('DisplayDocTitle true', len(A['ddt_true']), A['ddt_true'])
f('/PageMode /UseOutlines', len(A['pagemode_outlines']), A['pagemode_outlines'])
f('/Tabs /S on every page', len(A['tabs_S']), A['tabs_S'], 'not on the four tagged Word files P04, P26, P38, P39')
f('XMP packet', len(A['xmp']), A['xmp'])
f('`pdfaid` conformance claim in XMP', len(A['pdfaid']), A['pdfaid'], 'a claim, not verified')
f('`pdfuaid:part` in XMP', len(A['pdfuaid']), [], 'none')
f('Info /Title equals the official title', A['info_title']['matches'], None, f"differs {A['info_title']['differs']}, absent {A['info_title']['absent']}")
f('Info /Subject present', A['info_subject'], None, 'the 10 acmart files (equals the CCS string)')
f('Info /Keywords present', A['info_keywords'], [], 'none; keywords live in XMP for the acmart files')
f('Permission notice on page 1', N, None); f('ISBN printed on page 1', N, None, 'all `978-1-941652-22-0`')
f('Printed DOI exactly `https://doi.org/10.64346/PLoP2025p<NN>`', len(A['doi_strict']), None,
  'deviations: ' + '; '.join(f"P{int(k):02d} " + ('prints none' if v is None else ('placeholder' if 'pNN' in v else ('`http://`' if v.startswith('http:') else 'mis-cased'))) for k, v in A['doi_dev'].items()))
f('ACM Reference Format on page 1', len(A['acm_ref_format']), None, 'absent in P02')
f('Reference-format year 2025 / 2026 / none (counts)', f"{A['ref_format_year']['2025']} / {A['ref_format_year']['2026']} / {A['ref_format_year']['null']}", None, 'of 31; P43 has a custom reference format, P02 has none')
f('CCS concepts', len(A['ccs']), A['ccs']); f('Categories and Subject Descriptors', len(A['csd']), A['csd']); f('Neither', len(A['neither_ccs_csd']), A['neither_ccs_csd'])
f('Journal-style "Publication date" footer on every page', len(A['pubdate_footer']), list(map(int, A['pubdate_footer'])), 'acmart journal-style footer')
hdr = ['| Feature [O] | Papers | Paper numbers | Note |', '|---|---|---|---|']
w('counts_features.md', '\n'.join(hdr + feat) + '\n')

# rules
for prof, key in (('ua1', 'rule_counts_ua1'), ('ua2', 'rule_counts_ua2')):
    desc = V['rules'][prof]
    chk = collections.Counter()
    for s in STEMS:
        for x in V['per_file'][s][prof]['failed']: chk[x['id']] += x['checks']
    rows = ['| Rule ID | Papers failing (of 31) | Failed checks (all 31) | veraPDF description |', '|---|---|---|---|']
    rest = []
    for rid, n in A[key]:
        d = ' '.join(desc[rid]['description'].split())
        if n >= 3:
            rows.append(f"| `{rid}` | {n} | {chk[rid]:,} | {M.esc(d[:170] + ('…' if len(d) > 170 else ''))} |")
        else: rest.append((rid, n))
    rows += ['', f"{len(A[key])} distinct rule IDs fail in at least one of the 31 papers; {len(rest)} of them fail in fewer than 3 papers "
             '(all rule IDs with descriptions: Appendix B).' + (' `§8.8-1` and `§8.8-2` carry identical description text in this veraPDF profile; the report does not interpret the difference.' if prof == 'ua2' else '')]
    w(f'rules_{prof}.md', '\n'.join(rows) + '\n')

# validator distribution
rows = ['| Validator profile | Compliant | Failed rules per paper (min / median / max) | Failed checks per paper (min / median / max) | Distinct failing rule IDs |', '|---|---|---|---|---|']
for prof in ('ua1', 'ua2'):
    fr = [V['per_file'][s][prof]['failed_rules'] for s in STEMS]; fc = [V['per_file'][s][prof]['failed_checks'] for s in STEMS]
    comp = sum(1 for s in STEMS if V['per_file'][s][prof]['compliant'])
    rows.append(f"| {'UA-1' if prof == 'ua1' else 'UA-2'} (`{prof}`) | {comp}/{N} | {min(fr)} / {statistics.median(fr):g} / {max(fr)} | {min(fc):,} / {statistics.median(fc):,.0f} / {max(fc):,} | {len(A['rule_counts_' + prof])} |")
rows += ['', '| Profile | Fewest failed checks (paper: checks; engine; tagged?) |', '|---|---|']
for prof in ('ua1', 'ua2'):
    low = sorted(STEMS, key=lambda s: V['per_file'][s][prof]['failed_checks'])[:5]
    rows.append(f"| {'UA-1' if prof == 'ua1' else 'UA-2'} | " + '; '.join(f"P{num(s):02d}: {V['per_file'][s][prof]['failed_checks']:,} ({ENG[C[s]['engine']]}; {'tagged' if num(s) in tagged else 'untagged'})" for s in low) + ' |')
w('vera_dist.md', '\n'.join(rows) + '\n')
print('ok')
for n in ('counts_engine', 'counts_family', 'counts_features', 'rules_ua1', 'rules_ua2', 'vera_dist'):
    print('==', n); print((M.OUT / f'{n}.md').read_text())
````

</details>
