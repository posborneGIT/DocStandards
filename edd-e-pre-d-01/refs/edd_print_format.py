#!/usr/bin/env python3
"""Apply the Legacy Logic Labs EDD print format to a .docx (edd-e-pre-d-01.md sections 6 and 7).

Sets US Letter page geometry, the fixed running header and footer, compact typography,
navy headings, a new page per numbered section, and keep-together rules for tables,
figures and equations.

Usage:
    python edd_print_format.py raw.docx -o out.docx --doc-id PCM-EDD-001 --rev 0 \
        --stage Pre-design --short-title "Per-Cylinder Condition Monitoring"

Requires: python-docx
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from docx import Document
from docx.document import Document as DocumentT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph

COMPANY = "Legacy Logic Labs"
DOC_TYPE = "Engineering Design Document"
STATUS_REV0 = "Pre-design · Initial release · Not for construction"
SEP = " · "

NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x59, 0x59, 0x59)
CAPTION_GREY = RGBColor(0x40, 0x40, 0x40)
RULE = "A6A6A6"
GRID = "BFBFBF"
HEAD_FILL = "F2F2F2"
TEXT_WIDTH = Inches(7.5)
KEEP_TABLE_MAX_ROWS = 45  # longer tables may break between rows; the header row repeats

TABLE_TITLE_RE = re.compile(r"^Table\s+[A-Z]?\d+\s+—")
FIGURE_RE = re.compile(r"^Figure\s+[A-Z]?\d+\s+—")

# Children that must follow <w:pBdr> inside <w:pPr> (schema order).
_AFTER_PBDR = (
    "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
    "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
    "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
    "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
    "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
)
_AFTER_TBLBORDERS = ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption",
                     "w:tblDescription", "w:tblPrChange")
_AFTER_TCSHD = ("w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark",
                "w:headers", "w:cellIns", "w:cellDel", "w:cellMerge", "w:tcPrChange")


def _el(tag: str, **attrs: str) -> OxmlElement:
    el = OxmlElement(tag)
    for key, val in attrs.items():
        el.set(qn(f"w:{key}"), val)
    return el


def _set_border(ppr: OxmlElement, side: str, size_eighths: int, color: str, space: int) -> None:
    """Put a single rule on one side of a paragraph (or paragraph style)."""
    for old in ppr.findall(qn("w:pBdr")):
        ppr.remove(old)
    pbdr = _el("w:pBdr")
    pbdr.append(_el(f"w:{side}", val="single", sz=str(size_eighths), space=str(space), color=color))
    ppr.insert_element_before(pbdr, *_AFTER_PBDR)


def _grey_run(par: Paragraph, text: str = ""):
    run = par.add_run(text)
    run.font.size = Pt(8)
    run.font.color.rgb = GREY
    return run


def _field(par: Paragraph, instr: str) -> None:
    """Append a live Word field (PAGE, NUMPAGES) as its own grey 8 pt runs."""
    for kind in ("begin", None, "separate", "1", "end"):
        run = _grey_run(par)
        if kind is None:
            it = _el("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {instr} "
            run._r.append(it)
        elif kind == "1":
            run.text = "1"
        else:
            run._r.append(_el("w:fldChar", fldCharType=kind))


def _one_line(part, doc: DocumentT, border_side: str) -> Paragraph:
    """Reduce a header/footer to one empty Normal paragraph with a right tab and a rule."""
    part.is_linked_to_previous = False
    for extra in part.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    for tbl in part.tables:
        tbl._tbl.getparent().remove(tbl._tbl)
    par = part.paragraphs[0]
    for child in list(par._p):
        if child.tag != qn("w:pPr"):
            par._p.remove(child)
    par.style = _find(doc, "Normal")  # drops the Header/Footer styles' centre tab
    fmt = par.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.tab_stops.add_tab_stop(TEXT_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    _set_border(par._p.get_or_add_pPr(), border_side, 4, RULE, 4)
    return par


def set_page_and_running_lines(doc: DocumentT, header_left: str, header_right: str,
                               footer_left: str) -> None:
    for sec in doc.sections:
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.left_margin = sec.right_margin = Inches(0.5)
        sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(0.70)
        sec.header_distance, sec.footer_distance = Inches(0.35), Inches(0.30)
        sec.gutter = Inches(0)
        sec.different_first_page_header_footer = False

        head = _one_line(sec.header, doc, "bottom")
        _grey_run(head, header_left)
        _grey_run(head, "\t" + header_right)

        foot = _one_line(sec.footer, doc, "top")
        _grey_run(foot, footer_left)
        _grey_run(foot, "\tPage ")
        _field(foot, "PAGE")
        _grey_run(foot, " of ")
        _field(foot, "NUMPAGES")


def _find(doc: DocumentT, name: str):
    """Look a paragraph style up by its displayed name (docx built-in name mapping is not reliable)."""
    for st in doc.styles:
        if st.type == WD_STYLE_TYPE.PARAGRAPH and st.name == name:
            return st
    return None


def _style(doc: DocumentT, name: str, base: str = "Normal"):
    st = _find(doc, name)
    if st is None:
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = _find(doc, base)
    return st


def set_styles(doc: DocumentT, section_style: str, sub_style: str, font: str | None) -> None:
    normal = _style(doc, "Normal")
    normal.font.size = Pt(9.5)
    if font:
        normal.font.name = font
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.05
    for name, after in (("Body Text", 5), ("First Paragraph", 5), ("Compact", 2)):
        if _find(doc, name) is not None:
            pf = _find(doc, name).paragraph_format
            pf.space_before, pf.space_after = Pt(0), Pt(after)

    title = _style(doc, "Title")
    title.font.size, title.font.bold, title.font.color.rgb = Pt(20), True, NAVY
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.space_after = Pt(6)
    title.paragraph_format.keep_with_next = True

    sec = _style(doc, section_style)
    sec.font.size, sec.font.bold, sec.font.color.rgb = Pt(14), True, NAVY
    sec.paragraph_format.space_before, sec.paragraph_format.space_after = Pt(0), Pt(8)
    sec.paragraph_format.keep_with_next = True
    _set_border(sec.element.get_or_add_pPr(), "bottom", 6, "1F3864", 2)

    sub = _style(doc, sub_style)
    sub.font.size, sub.font.bold, sub.font.color.rgb = Pt(11), True, NAVY
    sub.paragraph_format.space_before, sub.paragraph_format.space_after = Pt(10), Pt(3)
    sub.paragraph_format.keep_with_next = True

    ttext = _style(doc, "Table Text")
    ttext.font.size = Pt(8)
    ttext.paragraph_format.space_before = ttext.paragraph_format.space_after = Pt(0)
    ttext.paragraph_format.line_spacing = 0.95

    ttitle = _style(doc, "Table Title")
    ttitle.font.size, ttitle.font.bold, ttitle.font.color.rgb = Pt(9), True, NAVY
    ttitle.paragraph_format.space_before, ttitle.paragraph_format.space_after = Pt(6), Pt(3)
    ttitle.paragraph_format.keep_with_next = True

    cap = _style(doc, "Caption")
    cap.font.size, cap.font.italic, cap.font.bold, cap.font.color.rgb = Pt(8), True, False, CAPTION_GREY
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before, cap.paragraph_format.space_after = Pt(2), Pt(10)


def pick_heading_styles(doc: DocumentT, section_level: int | None) -> tuple[str, str, bool]:
    """Return (section style, subsection style, retitle_first_h1)."""
    if section_level:
        return f"Heading {section_level}", f"Heading {section_level + 1}", section_level == 2
    names = [p.style.name for p in doc.paragraphs]
    h1 = names.count("Heading 1")
    if h1 == 1 and "Heading 2" in names and "Title" not in names:
        return "Heading 2", "Heading 3", True
    return "Heading 1", "Heading 2", False


def format_table(tbl: Table, doc: DocumentT) -> None:
    tblpr = tbl._tbl.tblPr
    for tag in ("w:tblW", "w:tblBorders", "w:tblCellMar"):
        for old in tblpr.findall(qn(tag)):
            tblpr.remove(old)
    tblpr.insert_element_before(_el("w:tblW", w="5000", type="pct"), "w:jc", "w:tblCellSpacing",
                                "w:tblInd", "w:tblBorders", *_AFTER_TBLBORDERS)
    borders = _el("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_el(f"w:{side}", val="single", sz="4", space="0", color=GRID))
    tblpr.insert_element_before(borders, *_AFTER_TBLBORDERS)
    mar = _el("w:tblCellMar")
    for side, w in (("top", "30"), ("left", "70"), ("bottom", "30"), ("right", "70")):
        mar.append(_el(f"w:{side}", w=w, type="dxa"))
    tblpr.insert_element_before(mar, "w:tblLook", "w:tblCaption", "w:tblDescription", "w:tblPrChange")

    rows = tbl.rows
    keep_whole = len(rows) <= KEEP_TABLE_MAX_ROWS
    for i, row in enumerate(rows):
        trpr = row._tr.get_or_add_trPr()
        if trpr.find(qn("w:cantSplit")) is None:
            trpr.append(_el("w:cantSplit"))
        if i == 0 and trpr.find(qn("w:tblHeader")) is None:
            trpr.append(_el("w:tblHeader"))
        for cell in row.cells:
            if i == 0:
                tcpr = cell._tc.get_or_add_tcPr()
                for old in tcpr.findall(qn("w:shd")):
                    tcpr.remove(old)
                tcpr.insert_element_before(_el("w:shd", val="clear", color="auto", fill=HEAD_FILL),
                                           *_AFTER_TCSHD)
            for par in cell.paragraphs:
                par.style = _find(doc, "Table Text")
                par.paragraph_format.keep_with_next = keep_whole and i < len(rows) - 1
                if i == 0:
                    for run in par.runs:
                        run.font.bold = True


def _has(el, *tags: str) -> bool:
    return any(el.find(f".//{qn(t)}") is not None for t in tags)


def format_body(doc: DocumentT, section_style: str, retitle: bool) -> dict[str, int]:
    counts = {"sections": 0, "tables": 0, "figures": 0, "equations": 0}
    blocks = [c for c in doc.element.body.iterchildren() if c.tag in (qn("w:p"), qn("w:tbl"))]
    seen_section = False
    retitled = False
    for idx, el in enumerate(blocks):
        nxt = blocks[idx + 1] if idx + 1 < len(blocks) else None
        if el.tag == qn("w:tbl"):
            format_table(Table(el, doc), doc)
            counts["tables"] += 1
            continue
        par = Paragraph(el, doc)
        name, text = par.style.name, par.text.strip()

        if retitle and not retitled and name == "Heading 1":
            par.style = _find(doc, "Title")
            retitled = True
            continue
        if name == section_style:
            par.paragraph_format.page_break_before = seen_section
            seen_section = True
            counts["sections"] += 1
            continue

        is_eq = _has(el, "m:oMathPara") or (_has(el, "m:oMath") and not text)
        is_pic = _has(el, "w:drawing", "w:pict")
        if is_eq:
            counts["equations"] += 1
        if FIGURE_RE.match(text) and not is_pic:
            par.style = _find(doc, "Caption")
            counts["figures"] += 1
        elif is_pic:
            par.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.keep_with_next = True
        elif nxt is not None and nxt.tag == qn("w:tbl") and (TABLE_TITLE_RE.match(text) or len(text) < 90):
            # a table title, or a short bold label such as "Revision history"
            if TABLE_TITLE_RE.match(text) or all(r.bold for r in par.runs if r.text.strip()):
                par.style = _find(doc, "Table Title")
            par.paragraph_format.keep_with_next = True
        elif text.endswith(":") and nxt is not None and nxt.tag == qn("w:p") and (
                _has(nxt, "m:oMathPara", "m:oMath", "w:drawing")):
            par.paragraph_format.keep_with_next = True  # lead-in stays with its equation or figure
    return counts


def build_lines(args: argparse.Namespace) -> tuple[str, str, str]:
    date = args.date or datetime.date.today().strftime("%B %Y")
    rev = f"Rev {args.rev}" + (f" ({args.stage})" if args.stage else "")
    footer_left = SEP.join([f"{args.doc_id} {rev}", args.short_title, args.company])
    return args.doc_type, SEP.join([args.status, date]), footer_left


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("input", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--doc-id", required=True, help="e.g. PCM-EDD-001")
    ap.add_argument("--short-title", required=True, help="footer title, e.g. 'Per-Cylinder Condition Monitoring'")
    ap.add_argument("--rev", default="0")
    ap.add_argument("--stage", default="Pre-design", help="shown as '(Stage)' after the rev; pass '' from Rev A on")
    ap.add_argument("--status", default=STATUS_REV0, help="header right text before the date")
    ap.add_argument("--date", default=None, help="'Month YYYY'; default is the current month")
    ap.add_argument("--doc-type", default=DOC_TYPE, help="header left text")
    ap.add_argument("--company", default=COMPANY)
    ap.add_argument("--section-level", type=int, choices=(1, 2), default=None,
                    help="heading level of numbered sections; default auto-detects")
    ap.add_argument("--font", default=None, help="body typeface; default keeps the source font")
    args = ap.parse_args(argv)

    if not args.input.is_file():
        print(f"error: {args.input} not found", file=sys.stderr)
        return 2
    doc = Document(str(args.input))
    header_left, header_right, footer_left = build_lines(args)
    section_style, sub_style, retitle = pick_heading_styles(doc, args.section_level)

    set_styles(doc, section_style, sub_style, args.font)
    counts = format_body(doc, section_style, retitle)
    set_page_and_running_lines(doc, header_left, header_right, footer_left)
    doc.save(str(args.output))

    print(f"header: {header_left}  |  {header_right}")
    print(f"footer: {footer_left}  |  Page X of Y")
    print(f"sections on '{section_style}': {counts['sections']}, tables: {counts['tables']}, "
          f"figures: {counts['figures']}, equations: {counts['equations']}")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
