# -*- coding: utf-8 -*-
"""
docx_standards.py
─────────────────
Shared post-processor enforcing the repo's standing output rules
(see README.md → "Standing Instructions — Generated Document Output"):

  • A4 page size on every section
  • No header / no footer content
  • Zero space before/after every paragraph, single line spacing
  • Black-only run colouring (bold/italic preserved)
  • No horizontal rules: paragraph borders removed, table cell
    shading removed, table borders forced to nil

Usage — call AFTER the document is fully built, BEFORE doc.save():

    from docx_standards import apply_standards
    ...
    apply_standards(doc)
    doc.save(out_path)
"""

from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BLACK = RGBColor(0x00, 0x00, 0x00)

# A4 portrait; margins match the existing house style
_PAGE_W, _PAGE_H = Cm(21.0), Cm(29.7)
_M_TOP, _M_BOTTOM = Cm(2.5), Cm(2.5)
_M_LEFT, _M_RIGHT = Cm(3.0), Cm(2.5)


def _strip_header_footer(section):
    """Remove all paragraphs content from header/footer parts."""
    for hf in (section.header, section.footer,
               section.first_page_header, section.first_page_footer,
               section.even_page_header, section.even_page_footer):
        if hf is None:
            continue
        for p in hf.paragraphs:
            for r in p.runs:
                r.text = ""


def _fix_paragraph(p, font_size=None):
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.line_spacing = 1.0
    # remove paragraph borders (horizontal rules) and shading (colour fills)
    pPr = p._p.find(qn('w:pPr'))
    if pPr is not None:
        for tag in ('w:pBdr', 'w:shd'):
            el = pPr.find(qn(tag))
            if el is not None:
                pPr.remove(el)
    for r in p.runs:
        r.font.color.rgb = BLACK
        if font_size is not None:
            r.font.size = Pt(font_size)
        if r.font.highlight_color is not None:
            r.font.highlight_color = None


def _nil_table_borders(tbl, font_size=None):
    """Force every table border to nil and strip cell shading/borders."""
    tblPr = tbl._tbl.tblPr
    if tblPr is None:
        return
    # remove existing borders then write explicit nil borders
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
            for tag in ('w:shd', 'w:tcBorders'):
                for el in tcPr.findall(qn(tag)):
                    tcPr.remove(el)
            # paragraphs inside the cell
            for p in cell.paragraphs:
                _fix_paragraph(p, font_size)
            # nested tables (one level is enough for these docs)
            for nested in cell.tables:
                _nil_table_borders(nested, font_size)
                for nr in nested.rows:
                    for nc in nr.cells:
                        for p in nc.paragraphs:
                            _fix_paragraph(p, font_size)


def apply_standards(doc, font_size=None, top_margin=None, bottom_margin=None):
    """
    Normalise an entire python-docx Document to the standing rules.

    font_size      : if set, forces every run to this point size
                     (notesheet standing order: 12)
    top_margin     : override top margin (notesheet standing order: 15 mm)
    bottom_margin  : override bottom margin (notesheet standing order: 15 mm)
    """
    for sec in doc.sections:
        sec.page_width = _PAGE_W
        sec.page_height = _PAGE_H
        sec.top_margin = top_margin if top_margin is not None else _M_TOP
        sec.bottom_margin = bottom_margin if bottom_margin is not None else _M_BOTTOM
        sec.left_margin = _M_LEFT
        sec.right_margin = _M_RIGHT
        _strip_header_footer(sec)

    # body-level paragraphs
    for p in doc.paragraphs:
        _fix_paragraph(p, font_size)

    # paragraphs inside tables (incl. borders/shading removal)
    for tbl in doc.tables:
        _nil_table_borders(tbl, font_size)

    return doc
