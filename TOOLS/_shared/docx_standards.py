# -*- coding: utf-8 -*-
"""
docx_standards.py
─────────────────
Shared post-processor enforcing the repo's §6 standing output rules
(DESIGN.md → "Document Output Standards (standing orders)"; also summarised in
README.md → "Standing Instructions — Generated Document Output"):

  • A4 page size on every section
  • §6 margins: top 0.748" · bottom 0.590" · left/right 0.748"
  • Mangal on docDefaults (w:ascii/w:hAnsi/w:cs) and the Normal style
  • Exact leading: 15 pt body (190500 EMU) · 14 pt date/reference lines (177800 EMU)
  • Space before 0; space after 2 pt (§6 allows 2–5 pt contextual)
  • Body size inherited from document defaults (12 pt); headings 12 pt bold;
    table cell runs 10 pt
  • Black-only run colouring (bold/italic preserved)
  • No horizontal rules: paragraph borders removed, table borders nil
  • Table header-row shading preserved only when it is the §6-permitted
    #D9E1F2 fill (DOCX concession)
  • Headers stripped; footers stripped except for the HindiFormalLetter
    exception, which must keep its centred PAGE field footer

Usage — call AFTER the document is fully built, BEFORE doc.save():

    from docx_standards import apply_standards
    ...
    apply_standards(doc)                      # §6 Hindi formal letter defaults
    apply_standards(doc, keep_page_footer=True)   # HindiFormalLetter template
    apply_standards(doc, font_size=12, top_margin=Cm(1.5), bottom_margin=Cm(1.5))
    # ^ notesheet standing-order overrides still honoured
"""

from docx.shared import Cm, Inches, Pt, RGBColor
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── §6 constants (DESIGN.md §6, Python helper contract) ─────────────────────
FONT = "Mangal"
A4_W, A4_H = Cm(21.0), Cm(29.7)
MARGIN_TOP = Inches(0.748)
MARGIN_BOTTOM = Inches(0.590)
MARGIN_LEFT = MARGIN_RIGHT = Inches(0.748)

BODY_SIZE = Pt(12)        # document default; runs inherit, not re-set
HEADING_SIZE = Pt(12)     # headings are 12 pt bold, explicit
TABLE_CELL_SIZE = Pt(10)  # table cell runs, explicit

BODY_LEADING = Pt(15)     # §6 exact body line spacing (190500 EMU)
DATE_REF_LEADING = Pt(14) # §6 exact date/reference line spacing (177800 EMU)

SPACE_AFTER = Pt(2)       # §6: space after 2–5 pt, contextual

BLACK = RGBColor(0x00, 0x00, 0x00)
PERMITTED_SHD_FILL = "D9E1F2"  # §6 DOCX-only table header fill

_DATE_REF_PREFIXES = ("दिनांक", "क्रमांक", "क्र.", "संदर्भ", "सं.",
                      "ref", "date", "dated", "no.")


def _is_heading(p):
    try:
        name = (p.style.name or "").lower()
    except Exception:
        name = ""
    if "heading" in name or "title" in name:
        return True
    runs = [r for r in p.runs if r.text and r.text.strip()]
    return bool(runs) and all(r.bold for r in runs) and len(p.text.strip()) < 120


def _is_date_ref_line(p):
    text = p.text.strip().lower()
    return text.startswith(_DATE_REF_PREFIXES)


def _set_doc_default_font(doc, font):
    """Set `font` on w:docDefaults → w:rPrDefault and on the Normal style,
    on w:ascii/w:hAnsi/w:cs (§6 requires all three slots)."""
    styles_el = doc.styles.element

    rpr_default = styles_el.find(qn('w:docDefaults'))
    if rpr_default is None:
        rpr_default = OxmlElement('w:docDefaults')
        styles_el.insert(0, rpr_default)
    rpr = rpr_default.find(qn('w:rPrDefault'))
    if rpr is None:
        rpr = OxmlElement('w:rPrDefault')
        rpr_default.insert(0, rpr)
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.insert(0, rfonts)
    for slot in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rfonts.set(qn(slot), font)

    try:
        normal = doc.styles['Normal']
        normal.font.name = font
        rpr_el = normal.element.get_or_add_rPr()
        rfonts_el = rpr_el.get_or_add_rFonts()
        for slot in ('w:ascii', 'w:hAnsi', 'w:cs'):
            rfonts_el.set(qn(slot), font)
    except KeyError:
        pass


def _strip_header_footer(section, keep_page_footer=False):
    """Blank every header/footer part. When keep_page_footer is True the
    section footers are left intact so the HindiFormalLetter centred PAGE
    field survives (§6 footer exception)."""
    parts = [section.header,
             section.first_page_header, section.even_page_header]
    if not keep_page_footer:
        parts += [section.footer,
                  section.first_page_footer, section.even_page_footer]
    for hf in parts:
        if hf is None:
            continue
        for p in hf.paragraphs:
            for r in p.runs:
                r.text = ""


def _fix_paragraph(p, size=None, leading=None, space_after=None):
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = SPACE_AFTER if space_after is None else space_after
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = BODY_LEADING if leading is None else leading

    # remove paragraph borders (horizontal rules) and shading (colour fills)
    pPr = p._p.find(qn('w:pPr'))
    if pPr is not None:
        for tag in ('w:pBdr',):
            el = pPr.find(qn(tag))
            if el is not None:
                pPr.remove(el)
        shd = pPr.find(qn('w:shd'))
        if shd is not None and (shd.get(qn('w:fill')) or '').upper() != PERMITTED_SHD_FILL:
            pPr.remove(shd)

    for r in p.runs:
        r.font.color.rgb = BLACK
        if size is not None:
            r.font.size = size
        if r.font.highlight_color is not None:
            r.font.highlight_color = None


def _nil_table_borders(tbl):
    """Force every table border to nil (§6: no rules except where the letter
    format requires them — generators opt back in per template)."""
    tblPr = tbl._tbl.tblPr
    if tblPr is None:
        return
    for tag in ('w:tblBorders', 'w:tblCellSpacing', 'w:tblCellMar'):
        for el in tblPr.findall(qn(tag)):
            tblPr.remove(el)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'nil')
        borders.append(el)
    tblPr.append(borders)

    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.tcPr
            if tcPr is None:
                continue
            for tag in ('w:tcBorders',):
                for el in tcPr.findall(qn(tag)):
                    tcPr.remove(el)
            # shading: strip everything except the §6-permitted header fill
            for el in tcPr.findall(qn('w:shd')):
                fill = (el.get(qn('w:fill')) or '').upper()
                if fill != PERMITTED_SHD_FILL:
                    tcPr.remove(el)
            for p in cell.paragraphs:
                _fix_paragraph(p, size=TABLE_CELL_SIZE, leading=Pt(12), space_after=Pt(0))
            for nested in cell.tables:
                _nil_table_borders(nested)
                for nr in nested.rows:
                    for nc in nr.cells:
                        for p in nc.paragraphs:
                            _fix_paragraph(p, size=TABLE_CELL_SIZE, leading=Pt(12), space_after=Pt(0))


def apply_standards(doc, font_size=None, top_margin=None, bottom_margin=None,
                    keep_page_footer=False, font=None):
    """
    Normalise an entire python-docx Document to §6.

    font_size        : notesheet standing-order body override (12). Body runs
                      get this size explicitly; table cells always get 10 pt.
    top_margin       : override top margin (notesheet standing order: 15 mm)
    bottom_margin    : override bottom margin (notesheet standing order: 15 mm)
    keep_page_footer : True for the HindiFormalLetter template class — the
                      centred PAGE field footer is §6-required and is preserved.
    font             : override docDefaults font (default: §6 Mangal)
    """
    _set_doc_default_font(doc, font or FONT)

    for sec in doc.sections:
        sec.page_width = A4_W
        sec.page_height = A4_H
        sec.top_margin = top_margin if top_margin is not None else MARGIN_TOP
        sec.bottom_margin = bottom_margin if bottom_margin is not None else MARGIN_BOTTOM
        sec.left_margin = MARGIN_LEFT
        sec.right_margin = MARGIN_RIGHT
        _strip_header_footer(sec, keep_page_footer=keep_page_footer)

    body_size = Pt(font_size) if font_size is not None else None

    for p in doc.paragraphs:
        if _is_heading(p):
            _fix_paragraph(p, size=HEADING_SIZE)
            continue
        leading = DATE_REF_LEADING if _is_date_ref_line(p) else BODY_LEADING
        _fix_paragraph(p, size=body_size, leading=leading)

    for tbl in doc.tables:
        _nil_table_borders(tbl)

    return doc
