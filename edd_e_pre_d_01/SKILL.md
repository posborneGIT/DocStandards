---
name: edd_e_pre_d_01
description: Produce a Legacy Logic Labs engineering design document (EDD) — controlled front matter, summary-first numbered sections, typeset formulas, captioned figures, numbered tables, appendices and index, with the fixed print header and footer; load when writing or reformatting a design, feasibility or proposal document for engineering and maintenance management
surfaces: [claude-code, cowork, claude-ai]
status: active
last_validated: 2026-12-10
category: docs
model_tested: [claude-fable-5-2]
kb_refs: []
templates: [docs/edd_e_pre_d_01.md]
---
## When to use
A design, feasibility or proposal document that both decision-makers and engineers will read and that
must survive technical review. Reference build: `PCM-EDD-001 Rev 0`, Per-Cylinder Condition Monitoring
for Heated Platen Presses (34 pages, 10 figures, 15 tables, 12 equations).

Not for technician paperwork (`maintenance-doc`), manuals (`equipment-manual`) or wiring (`wiring-guide`).

## Inputs
| Input | Required | Default |
|---|---|---|
| Source notes, calculations, drawings, earlier documents | Yes | — |
| Project code for the doc ID (`<PROJ>-EDD-NNN`) | Yes | ask |
| Audience | No | Engineering and maintenance management, plus engineers |
| Stage | No | Rev 0, pre-design |
| Business name | No | Legacy Logic Labs |
| Prepared by | No | Patrick Osborne |

## Steps
1. Read `refs/edd_e_pre_d_01.md`. It is the format authority for this document type.
2. Copy `templates/docs/edd_e_pre_d_01.md`; fill the document control block first.
3. Write section 1 last, from the finished body. Every other section opens with its conclusion sentence.
4. Number every table and figure; build the lists of figures and tables and the index from the final numbering.
5. Tag every unmeasured value `(calculated)`, `(assumed)` or `(TBC)` and collect them in Appendix C.
6. Build print files and apply the header and footer with `refs/edd_print_format.py`:

```
pandoc <doc>.md -o raw.docx
python refs/edd_print_format.py raw.docx -o "PCM-EDD-001 Rev 0 (Pre-design) - Short Title.docx" \
    --doc-id PCM-EDD-001 --rev 0 --stage Pre-design --short-title "Short Title"
```

7. Export the PDF from the formatted docx in Word. LibreOffice drops the equations unless its Math component is installed.

## Outputs
| File | Name pattern |
|---|---|
| Master (markdown or online doc) | `<DOC-ID> - <Short title>` |
| Print docx and PDF | `<DOC-ID> Rev <X> (<Stage>) - <Short title>.docx` / `.pdf` |

## Header and footer (fixed)
| Zone | Left | Right |
|---|---|---|
| Header | `Engineering Design Document` | `<Status line> · <Month YYYY>` |
| Footer | `<DOC-ID> Rev <X> (<Stage>) · <Short title> · Legacy Logic Labs` | `Page X of Y` |

8 pt, grey `595959`, 0.5 pt rule `A6A6A6` (below the header, above the footer), same on every page
including the first. Do not hand-edit them; rerun the script. Full dimensions are in `refs/edd_e_pre_d_01.md` §7.

## Relation to epi-doc-standards
| House rule | In an EDD |
|---|---|
| Doc ID | `<PROJ>-EDD-NNN` |
| Revision | Rev 0 = pre-design, not for construction; Rev A = first design release; Rev B+ with ECN table |
| `[VERIFY]` tag | Replaced by `(calculated)` / `(assumed)` / `(TBC)`; `(TBC)` is the `[VERIFY]` equivalent |
| `[VERIFY] items` table | Appendix C — Assumptions and data to confirm |
| Tables over prose | Unchanged |
| Never invent tags, part numbers, setpoints | Unchanged |

## Verification
| Check | Pass condition |
|---|---|
| Header and footer | Text matches the table above on every page; `Page X of Y` total is correct |
| Numbering | Every table and figure is cited in the text, listed in the front matter, and indexed under its current number |
| Figures | Every caption carries a provenance word: illustrative, simulated, calculated or schematic |
| Values | No unmeasured number without a tag; every `(TBC)` has a row in Appendix C |
| Costs | Ranges only; subtotals and totals add up; the summary figure equals the cost table |
| Consistency | Counts, cost totals and names agree between the summary, body, conclusions, glossary and index |
| Business name | `Legacy Logic Labs` only; no earlier business name anywhere in the file set |
