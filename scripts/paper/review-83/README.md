# Circle3 Academic edition review checkpoint

- [Academic edition preview](circle3-academic-preview.pdf)
- [Author edition comparison](circle3-author-preview.pdf)

Both previews use the approved manuscript on `main` at `8c2cfaf8b806a8f8b9d215e56ff42bd6868aaf80`. The Academic build reads the existing configuration and section planner, including the same pattern cleanup, citation annotations, and link rewriting. It maps the Markdown hierarchy to the class’s native sections and omits illustration pages and Author front matter. The three AI acknowledgements retain their original wording. The image acknowledgement refers to illustrations present in the Author edition.

## Template and metadata findings

| Check | Observed result |
| --- | --- |
| Supplied class | The ZIP contains legacy `acmlarge.cls` dated July 2010 with Hillside’s PLoP options. The build verifies the class hash and uses the sample’s `prodmode,hillsideplop` options. |
| Academic page size | All 20 pages are 630 × 810 pt (8.75 × 11.25 in), the size of the supplied sample PDF and class defaults. The US Letter requirement is 612 × 792 pt. This preview preserves the supplied page geometry for review. |
| Hillside patch | The downloaded patch replaces `\maketitle` using `acmart` internals. Loading the actual patch after the supplied class and compiling a minimal document stops at `\maketitle` on undefined `\@beginmaketitlehook`. The legacy preview uses the sample’s `\copyr` interface. Organizer confirmation is needed on the intended class and Letter treatment. |
| Rights, year, and ISBN | The Academic PDF prints the legacy author-retained copyright notice, 2027, and Hillside ISBN `978-1-941652-24-4`. The class receives `\acmYear{2027}`. The prescribed modern rights-retained setting depends on resolving the class mismatch. The Academic PDF carries no separate CC notice. The Author PDF keeps CC BY-SA 4.0 on page 2. |
| Conference and PDF metadata | PDF title, author, subject, English language, and five shared keywords are populated. The conference name, October 19–22, 2026, and Ottawa, Ontario, Canada come from the organizer’s site. The exact final-paper metadata string still needs confirmation. [Organizer’s conference page](https://plopcon.org/plop2026/) |
| ACM CCS and DOI | The supplied class implements the old Categories and Subject Descriptors interface. The 2012 CCS selection needs author confirmation and a compatible representation. No Pasture paper number was confirmed, so no DOI was emitted. [ACM Classification System](https://www.acm.org/publications/class-2012) |
| Academic fonts | Six fonts, all embedded Type 1 with Unicode mappings in `pdffonts`. The two Computer Modern fonts initially fell back to Type 3 bitmaps. CM-Super supplies Type 1 outlines for the same font metrics. |

There are two isolated class compatibility adaptations. The document driver restores the current LaTeX kernel’s `\document` entry point because the class’s legacy implementation fails at `\begin{document}`. The build modifies the verified class in its temporary directory so that an empty legacy category field does not suppress the abstract. The abstract remains in the sample’s title block. The driver supplies PDF text mappings and lets the class determine list spacing. Title size, paragraph and heading styles, typefaces and geometry use the supplied defaults.

Inputs downloaded from the issue were verified by SHA-256. The class hash is for the original ZIP entry before the build-time adaptation. [Template ZIP](https://www.hillside.net/plop/2023/ACM-single-column-plop-tex.zip) · [Hillside patch](https://drive.google.com/file/d/1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS/view?usp=sharing)

| Input | SHA-256 |
| --- | --- |
| Template ZIP | `c97eeb6646c80ed1b2022b12d6702b729a53dc3c3c8d942b7618bf2a470fd1f7` |
| `acmlarge.cls` | `194482185311e3d0859adf2ef440165ff06bd53af110cb228c14041bb343ca18` |
| Hillside patch | `dbe00fd48f565e70978e3b0a6c16445d6d569daaf374b14cc8e4bb7b87bf86cd` |

## PDF review

- **Academic render.** Poppler rendered all 20 pages with nonblank output. The title fits on one line and the compact abstract is visible on page 1. All three Move headings, Alex stories, Forces sections, nested lists, references, and acknowledgements were inspected in the PDF. Lists use the class’s dash marks and deeper headings run into their paragraphs. The references continue from page 13 to 14. The final TeX log reports a 2 pt overfull vertical box on page 1 and an empty anchor associated with the legacy end-of-document copyright footer. The title-page notice and footer text are visible. The class stretches the short author email line across the footer.
- **Academic content.** All 488 normalized source lines with at least 14 alphanumeric characters were found in PDF text across the abstract and ten manuscript blocks. The output contains all three full bibliography entries and the same citation-marker counts as the shared assembly (`[1]` × 3, `[2]` × 1, `[3]` × 2). All 13 internal links resolve to in-document pages, including the three Lens links from the Moves. The PDF contains zero embedded images.
- **Sense Making, pages 14–16.** All prompts and arrows render. The bold domain labels have little separation from preceding text. Native section numbering sits alongside the manuscript’s prompt numbering, which makes the prompt sequence harder to scan.
- **Energy Awareness, pages 17–18.** The four energy labels and rating lists are legible. The sadness ratings straddle the page break, with two options on each page.
- **Paradigm Awareness, pages 18–20.** The three paradigms and both threshold arrows are visible. The class runs the paradigms heading into “Survival” and compacts the concept labels. The paradigm-choice prompt starts at the end of page 19, with two of its three choices on page 20.
- **Author comparison.** Poppler rendered all 48 pages. All pages are US Letter. The PDF contains the expected 12 illustrations. An independent clean build of the base commit matched extracted text and 72 dpi page rasters on all 48 pages. The existing Author builder, template, configuration, artwork, and manuscript files have no diff. The Author PDF retains its original embedded font mix, including TrueType fonts.
- **Existing checks.** Author Paper Content Integrity passed. All 98 local Paper tests passed with the fresh Author PDF provided through `PAPER_PDF_PATH`. Both PDFs passed Paper Rendering Integrity.

## Reproduce locally

Use Pandoc, pdfLaTeX with LaTeX Recommended, CM-Super, and Poppler. The Author build also uses XeLaTeX and the Noto fonts from the [existing build guide](../../README.md). The tool versions used for this preview were Pandoc 3.1.11.1 and pdfTeX 1.40.26.

```sh
curl -fL https://www.hillside.net/plop/2023/ACM-single-column-plop-tex.zip -o /tmp/plop-template.zip
python3 scripts/paper/build_academic_preview.py /tmp/plop-template.zip /tmp/circle3-83
python3 scripts/build-pdf.py scripts/plop.paper.config.yaml
python3 scripts/paper/check_content.py scripts/plop.paper.config.yaml assets/pdfs/circle3-paper.pdf
python3 scripts/paper/check_rendering.py assets/pdfs/circle3-paper.pdf
python3 scripts/paper/check_rendering.py /tmp/circle3-83/circle3-academic-preview.pdf
pdfinfo -box /tmp/circle3-83/circle3-academic-preview.pdf
pdffonts /tmp/circle3-83/circle3-academic-preview.pdf
pdfimages -list /tmp/circle3-83/circle3-academic-preview.pdf
PAPER_PDF_PATH="$PWD/assets/pdfs/circle3-paper.pdf" python3 -m unittest discover -s tests/paper
```

To reproduce the patch conflict, load the original class with the same class options, save and restore the kernel’s `\document` as in the driver, and input the downloaded patch before the document. Calling `\maketitle` then surfaces the undefined class hook.

| Preview | SHA-256 |
| --- | --- |
| Academic | `8c76d633424f55d1b8d8d49fe6feda2ed6146fa219d2e00246d091e225abbcde` |
| Author | `6afb5086159849ce8784612b46df3115b3a1a2dbc8e59b3cd3160ab92ad07f25` |
