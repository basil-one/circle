# Provisional acmart comparison for issue #83

- [Modern acmart preview](circle3-acmart-preview.pdf)
- [Legacy Academic baseline](circle3-academic-preview.pdf)
- [Illustrated Author comparison](circle3-author-preview.pdf)
- [Original checkpoint and reproduction evidence](README.md)

The 20-page modern preview uses the same approved manuscript and section assembly as the legacy preview. It uses `\documentclass[acmlarge]{acmart}`, the modern class’s native large single-column format. No geometry, typeface, heading, list, or spacing overrides were applied. Organizer confirmation of the intended final class is still pending.

## Input and patch compatibility

The exact [ACM primary ZIP endpoint](https://www.acm.org/binaries/content/assets/publications/consolidated-tex-template/acmart-primary.zip) returned HTTP 403 on the linked URL, a query-string variant, and the apex hostname. This test uses the maintained [CTAN acmart distribution](https://ctan.math.illinois.edu/macros/latex/contrib/acmart.zip) as the fallback. Running `latex acmart.ins` produced `acmart.cls` with `2026/11/24 v2.22` at lines 42–43. Compatibility with the exact ACM download remains unverified.

The unmodified [Hillside patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing) compiled with this class. The patch’s title override starts on line 7 with `\@beginmaketitlehook`. Modern `acmart.cls` defines the hook at lines 2207–2210 and calls it in its own title routine at line 2216. The legacy `acmlarge.cls` declares its title routine at line 937 and lacks the hook. The first patch-specific diagnostic in the legacy sample was `! Undefined control sequence.` at `\maketitle ->\@beginmaketitlehook`, after applying the same kernel workaround to both the passing control and patched sample.

The modern build and its unpatched control both compiled with pdfLaTeX 1.40.26. The control used the class’s `\acmISBN` and `\acmDOI`. The patched build used the patch’s setters at lines 3–4. It changed the printed label from **ACM ISBN** to **Hillside ISBN** and added the conference dates to the rights block. Those changes correspond to patch lines 67 and 99 and the stock class’s lines 2277 and 2311. Both outputs left the DOI empty. Patch line 100 routes a nonempty value through the class’s `\@formatdoi`, defined at line 2042. A live DOI is pending the confirmed Pasture paper number.

The first modern compile stopped at `! LaTeX Error: File 'binhex.tex' not found.` from `newtxmath.sty:44`. Installing TeX Live’s `kastrup` package in the user-local tree resolved it. The final log reports the expected missing CCS warning. There are no undefined-control-sequence, missing-character, or overfull-box diagnostics in the final run.

| Input | SHA-256 |
| --- | --- |
| CTAN acmart ZIP | `dca99bd254bb40a419dc9fe034d7db39b1a22e428604e241c0474c31463f9574` |
| Generated `acmart.cls` | `240f8f02aeda394e2912b75751d0cbb671f59159001fc09d6bef682093df4f1b` |
| Hillside DOI patch | `dbe00fd48f565e70978e3b0a6c16445d6d569daaf374b14cc8e4bb7b87bf86cd` |
| Modern preview PDF | `b8dd6e0382c7f47c19da0f607410b8b5de660689b0de14ef3b99ec607042806c` |

## Comparison

| Check | Legacy baseline | Modern experiment |
| --- | --- | --- |
| Pages | 20, 630 × 810 pt | 20, all 612 × 792 pt (US Letter). The MediaBox, CropBox, and TrimBox agree. |
| Fonts | Six embedded Type 1 fonts | Nine embedded Type 1 font entries, all with Unicode mapping and zero Type 3. Native pdfLaTeX Libertine/Biolinum and math fonts. |
| Conference and rights | Legacy retained-rights notice, public conference details, Hillside ISBN | Full conference name in the reference block, dates and Ottawa in the rights block, Hillside ISBN `978-1-941652-24-4`, and native `rightsretained` output © 2027 with no separate CC BY-SA line. The PDF shows the organizer’s public event details. Exact final-paper wording awaits confirmation. |
| PDF metadata | Title, author, subject, keywords, and language in PDF metadata | Title, XMP author and keywords, English language, proceedings title, and ISBN verified. The basic document-info Subject is empty. |
| Publication placeholders | No DOI or 2012 CCS selection | DOI and 2012 CCS selection remain pending. The class also prints **ACM, New York, NY, USA** in its reference block and the default **Vol. 1, No. 1, Article . Publication date: December 2027.** footer. These are class defaults, not Hillside publication details. The native reference publisher is hardcoded at `acmart.cls:2947` and the journal footer is generated in the large-format page-style code at lines 3081–3089. The patch does not replace either. |

## Page inspection and fidelity

- The modern title fits on one line. The abstract, all three Move stories and Forces sections, references, and acknowledgements are readable. One Forces heading ends page 6 and its first item begins page 7. The references span pages 13–14. The native bullets and unnumbered fourth-level prompts make the exercise lists easier to scan than the legacy dash markers and doubled numbering.
- **Sense Making, pages 14–16.** The Framing heading ends page 14, and the first framing paragraph begins on page 15. The last choice for “Default sense-making” sits alone at the top of page 16.
- **Energy Awareness, pages 16–18.** The heading and subtitle end page 16 and the opening paragraph starts on page 17. The Sadness rating list split across pages 17–18 in the legacy PDF. All four Sadness ratings now fit on modern page 17, and Fear starts on page 18.
- **Paradigm Awareness, pages 18–20.** The paradigm-choice prompt spans pages 19–20. The legacy PDF carried Neutrality and Generative to the next page. The modern PDF carries Generative and the follow-up question. The concept labels still sit close to the surrounding paragraphs.
- Poppler rendered all 20 pages without blank output. Zero images and 14 resolving internal links were found. Text extraction matched all 488 checked source lines after normalizing punctuation, running furniture, and line wrapping across 11 manuscript blocks. All three reference entries and the source citation counts matched (`[1]` × 3, `[2]` × 1, `[3]` × 2). All three AI acknowledgements matched.
- The legacy PDF, illustrated Author PDF, and original evidence retain their original repository blobs. The illustrated PDF keeps its CC BY-SA 4.0 notice. All 98 Paper tests passed with that PDF supplied as `PAPER_PDF_PATH`.

## Reproduce the experimental PDF

Use Pandoc, pdfLaTeX, Poppler, and TeX Live’s `libertine`, `newtx`, `inconsolata`, and `kastrup` packages with the font maps enabled. Use the inputs whose hashes are listed above. Generate the class with `latex acmart.ins` in the extracted CTAN directory.

```sh
python3 scripts/paper/build_acmart_preview.py /path/to/acmart.cls /path/to/HillsidePatch-doi.tex /tmp/circle3-acmart
python3 scripts/paper/check_rendering.py /tmp/circle3-acmart/circle3-acmart-preview.pdf
pdfinfo -box /tmp/circle3-acmart/circle3-acmart-preview.pdf
pdfinfo -meta /tmp/circle3-acmart/circle3-acmart-preview.pdf
pdffonts /tmp/circle3-acmart/circle3-acmart-preview.pdf
```
