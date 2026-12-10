# EDD format specification

Format authority for Legacy Logic Labs engineering design documents. Derived from the reference build
`PCM-EDD-001 Rev 0` (Per-Cylinder Condition Monitoring for Heated Platen Presses, 2026-10-08).
`edd_print_format.py` in this folder implements §6 and §7.

## 1 Document skeleton

| Order | Block | Contents |
|---|---|---|
| 1 | Title | `<Title> — Engineering Design Document`, then date and author on one line |
| 2 | Document control | Field / Value table: Document number, Title, Document type, Revision, Status, Prepared by, Reviewed by, Approved by, Distribution, Classification |
| 3 | Revision history | Rev, Date, Description, Author |
| 4 | Source documents consolidated | Document, Content carried into this document (only when earlier documents are merged) |
| 5 | Contents | Numbered section list, then appendices on one line |
| 6 | List of figures, List of tables | No., Title, Section |
| 7 | Sections 1–14 | See the template `templates/docs/edd_e_pre_d_01.md` |
| 8 | Appendices A–F | Glossary, Nomenclature, Assumptions and data to confirm, Reference data, Methods considered and set aside, Index |

| Rule | Reason |
|---|---|
| Section 1 is self-contained and holds a key-facts table | A manager can stop after one page |
| Section 2.3 names which sections serve which reader | One document serves two audiences |
| Every section opens with its conclusion sentence | Skimming the openers still gives the argument |
| Rejected alternatives live in Appendix E | The body argues for one design; the history stays on record |
| Appendix C lists every assumption with "How to confirm" and "Effect if different" | It becomes the pilot or survey checklist |

## 2 Identity and revision

| Item | Rule |
|---|---|
| Doc ID | `<PROJ>-EDD-NNN`, e.g. `PCM-EDD-001` |
| Rev 0 | Pre-design, initial release. Status reads "Not released for design or construction" |
| Rev A | First design release, issued after pilot or survey data is incorporated |
| Rev B+ | ECN table; superseded text struck through, not deleted |
| Business name | Legacy Logic Labs (document control, byline, footer) |
| Prepared by | Patrick Osborne |
| File names | `<DOC-ID> Rev <X> (<Stage>) - <Short title>.docx` and `.pdf` |

## 3 Formulas

| Rule | Detail |
|---|---|
| Form | Display equation on its own line, authored in LaTeX (`$$ … $$` in markdown) |
| Before | A lead-in sentence that ends in a colon |
| After | A sentence stating what the result means for the design |
| Selection | Only equations that carry the argument; no derivations |
| Worked examples | Numbers substituted with units, so a reviewer can check by hand |
| Symbols | Defined once in Appendix B (Symbol, Meaning, Units), not under each equation |
| Provenance | Results tagged `(calculated)`; inputs that are guesses tagged `(assumed)` |
| Units | State the unit system of any empirical equation next to it |
| Numbering | Unnumbered in the reference build |
| Print | Kept on the same page as the lead-in sentence |

## 4 Figures

| Rule | Detail |
|---|---|
| Types | Schematic (layout, P&ID, placement), chart (margin, trend), flowchart (sequence) |
| Source | Drawn as vector code or generated from the model, never a pasted screenshot, so they can be revised |
| Colour | One colour per path across all figures (reference build: air path blue, strain path orange) |
| Placement | Directly after the paragraph that makes the claim; the next sentence says what to take from it |
| Caption | Below: `Figure n — Title (provenance; key assumptions)` |
| Provenance words | illustrative, simulated, calculated, schematic |
| Charts | Name the model in the caption; thresholds that are placeholders are labelled as such |
| Print | Centred; figure and caption stay on one page; caption italic 8 pt |

## 5 Tables

| Rule | Detail |
|---|---|
| Title | Bold line above: `Table n — Title`. Appendix tables may be `Table E1` or untitled |
| Lead sentence | The sentence before the table states its conclusion |
| Columns | Key item first; short phrases; one idea per cell |
| Recurring patterns | Risk: Risk / Likelihood / Effect / Mitigation. Alarm: State / Meaning / Response / Timeframe. Phases: Phase / Scope / Duration / Approx. cost / Go–no-go criterion. Components: Tag / Component / Function |
| Costs | Ranges, never single points; subtotal and total rows; a "Not included" sentence after the table |
| Derived values | A `Basis` row or a tag in the cell says how each column was obtained |
| Cross-reference | By number in the text, in the List of tables, and in the index |
| Print | 8 pt; rows never split; a table stays on one page with its title; header row bold and repeated if a long table must break |

## 6 Print layout (US Letter)

| Element | Setting |
|---|---|
| Page | 8.5 × 11 in portrait |
| Margins | Left and right 0.5 in; top 0.75 in; bottom 0.70 in |
| Header / footer distance | 0.35 in / 0.30 in from the page edge |
| Text width | 7.5 in; tables run full width |
| Body text | 9.5 pt, 1.05 line spacing, 5 pt after |
| Title | 20 pt bold, navy `1F3864` |
| Section heading | 14 pt, navy `1F3864`, 0.75 pt navy rule below, starts a new page (except the first, which stays under the title) |
| Subsection heading | 11 pt, navy `1F3864`, 10 pt before, 3 pt after |
| Table title | 9 pt bold, navy `1F3864`, kept with its table |
| Table text | 8 pt, 0.95 line spacing, no space after |
| Table rules | 0.5 pt `BFBFBF` grid; header row bold on `F2F2F2` [VERIFY against the reference PDF] |
| Caption | 8 pt italic, `404040`, centred |
| Typeface | Not changed by the script unless `--font` is given [VERIFY the reference typeface] |

## 7 Header and footer

Identical on every page, first page included. One line each.

| Zone | Left | Right (right tab at 7.5 in) |
|---|---|---|
| Header | `Engineering Design Document` | `<Status line> · <Month YYYY>` |
| Footer | `<DOC-ID> Rev <X> (<Stage>) · <Short title> · Legacy Logic Labs` | `Page X of Y` (live fields) |

| Property | Value |
|---|---|
| Size and colour | 8 pt, grey `595959` |
| Header rule | 0.5 pt `A6A6A6` below the text, 4 pt clear |
| Footer rule | 0.5 pt `A6A6A6` above the text, 4 pt clear |
| Separator | Middle dot with a space each side: ` · ` |
| Status line, Rev 0 | `Pre-design · Initial release · Not for construction` |
| Status line, review draft | `Draft for review` |
| `(<Stage>)` | Shown for Rev 0 as `(Pre-design)`; omitted from Rev A onward |

Reference strings from `PCM-EDD-001 Rev 0`, with the business name updated:

```
Header:  Engineering Design Document                 Pre-design · Initial release · Not for construction · October 2026
Footer:  PCM-EDD-001 Rev 0 (Pre-design) · Per-Cylinder Condition Monitoring · Legacy Logic Labs          Page 1 of 34
```

## 8 Build

| Step | Command |
|---|---|
| Markdown to docx | `pandoc <doc>.md -o raw.docx` (equations become editable Word equations) |
| Apply §6 and §7 | `python edd_print_format.py raw.docx -o out.docx --doc-id … --rev … --stage … --short-title …` |
| PDF | Word "Save as PDF", or `soffice --headless --convert-to pdf out.docx` |

Equations are native Word equations. Export the PDF from Word; LibreOffice drops them unless its Math component is installed.

The script needs `python-docx`. It accepts any docx whose sections use Word heading styles; if the
document title is the only Heading 1, sections are taken as Heading 2.

## [VERIFY] items

| Item | Where used | How to confirm |
|---|---|---|
| Table grid colour and header shading | §6 | Compare against the `PCM-EDD-001 Rev 0` PDF |
| Body typeface | §6 | Read the font from the `PCM-EDD-001 Rev 0` docx; then set `--font` as the default |

## Validation

| Checked | Against |
|---|---|
| Skeleton, section order, table and figure conventions | Live `PCM-EDD-001 Rev 0` online document, read in full 2026-12-10 |
| Margins, sizes, colours, header and footer text and rules | The formatting script recorded in the originating session, 2026-10-08/09 |
| Script output | Sample build rendered to PDF with LibreOffice and inspected, 2026-12-10: header, footer, page breaks, tables, figure caption. Not yet opened in Word; equation rendering not verified |
