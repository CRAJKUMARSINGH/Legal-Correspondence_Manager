# -*- coding: utf-8 -*-
"""
Generate DOC + PDF for all 4 PREMLATA-U02 drafts.

Page layout (all documents):
  Size   : A4 Portrait (210 × 297 mm)
  Margins: 20 mm on all four sides
  Font   : Mangal 11pt (Hindi)
  Align  : Fully justified (horizontal)
  Spacing: 1.15 line spacing, 4pt space-after paragraph
"""

import os
import re
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ── Paths ──────────────────────────────────────────────────────────────────
BASE    = r"e:\Rajkumar\Legal-Correspondence_Manager\MATTERS\PREU02_PREMLATA-VS-ANIL-KHICHI"
SRC_DIR = os.path.join(BASE, "02_DRAFTS")
OUT_DIR = os.path.join(BASE, "03_FINAL")
FONTS   = r"C:\Windows\Fonts"

DOCS = [
    ("DOC1_MAHILA_POLICE_STATION_211226.txt",
     "DOC1_MAHILA_POLICE_STATION_211226"),
    ("DOC2_CONFIDENTIAL_SE_RECONVENE_211226.txt",
     "DOC2_CONFIDENTIAL_SE_RECONVENE_211226"),
    ("DOC3_UPDATED_COMMITTEE_REPRESENTATION_211226.txt",
     "DOC3_UPDATED_COMMITTEE_REPRESENTATION_211226"),
    ("DOC4_ACE_PROGRESS_DEEPAK_PAREEK_CASE_211226.txt",
     "DOC4_ACE_PROGRESS_DEEPAK_PAREEK_CASE_211226"),
]

# ── Page layout constants ───────────────────────────────────────────────────
MARGIN_MM  = 20          # 20 mm on every side
MARGIN_CM  = Cm(2.0)     # for python-docx
MARGIN_PT  = MARGIN_MM * mm   # for ReportLab (mm → pt)

FONT_NAME  = "Mangal"
FONT_SIZE  = Pt(11)
FONT_SIZE_H = Pt(12)
LINE_SPACE = 1.15


# ══════════════════════════════════════════════════════════════════════════
#  DOCX GENERATION
# ══════════════════════════════════════════════════════════════════════════

def _set_run_font(run, font_name=FONT_NAME):
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'),    font_name)
    rFonts.set(qn('w:hAnsi'),    font_name)
    rFonts.set(qn('w:cs'),       font_name)
    rFonts.set(qn('w:eastAsia'), font_name)
    rPr.insert(0, rFonts)


def _set_spacing(paragraph, spacing=LINE_SPACE, space_after=Pt(4)):
    pf = paragraph.paragraph_format
    pf.line_spacing = spacing
    pf.space_after  = space_after
    pf.space_before = Pt(0)


def add_para(doc, text, bold=False, center=False, justify=True,
             size=None, indent=False, font=FONT_NAME):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = font
    run.font.size = size or FONT_SIZE
    run.font.bold = bold
    _set_run_font(run, font)

    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if indent:
        p.paragraph_format.left_indent = Cm(1.0)
    _set_spacing(p)
    return p


def txt_to_docx(txt_path, docx_path):
    with open(txt_path, encoding='utf-8') as f:
        raw = f.read()

    doc = Document()

    # Page size & margins — A4, 20 mm all sides
    sec = doc.sections[0]
    sec.page_width    = Cm(21.0)
    sec.page_height   = Cm(29.7)
    sec.top_margin    = MARGIN_CM
    sec.bottom_margin = MARGIN_CM
    sec.left_margin   = MARGIN_CM
    sec.right_margin  = MARGIN_CM

    # Default paragraph style
    style = doc.styles['Normal']
    style.font.name  = FONT_NAME
    style.font.size  = FONT_SIZE
    pfmt = style.paragraph_format
    pfmt.line_spacing = LINE_SPACE
    pfmt.space_after  = Pt(4)

    lines = raw.split('\n')

    for line in lines:
        stripped = line.rstrip()

        # Decorative border lines
        if re.match(r'^[═─\s]{10,}$', stripped):
            add_para(doc, '─' * 72, center=True, justify=False)
            continue

        # Section spacer lines (══ / ──)
        if stripped.startswith('══') or stripped.startswith('──'):
            add_para(doc, '')
            continue

        # Table / box lines — fixed-width, Courier New
        if stripped.startswith('│') or stripped.startswith('┌') or \
           stripped.startswith('├') or stripped.startswith('└'):
            p   = doc.add_paragraph()
            run = p.add_run(stripped)
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
            p.alignment   = WD_ALIGN_PARAGRAPH.LEFT
            _set_spacing(p, spacing=1.0, space_after=Pt(0))
            continue

        # Bold centred headings (★ markers or all-caps lines)
        if '★' in stripped or (stripped.isupper() and len(stripped) > 10):
            add_para(doc, stripped, bold=True, center=True,
                     justify=False, size=FONT_SIZE_H)
            continue

        # Numbered section headings  e.g. "1.  परिचय"
        if re.match(r'^\s{0,3}[0-9]+[\.\)]\s+\S', stripped):
            add_para(doc, stripped.strip(), bold=True,
                     size=FONT_SIZE_H, justify=True)
            continue

        # Indented sub-items
        if re.match(r'^\s{3,}[•\-\(\w]', stripped):
            add_para(doc, stripped.strip(), indent=True, justify=True)
            continue

        # Normal paragraph — justified
        add_para(doc, stripped)

    doc.save(docx_path)
    print(f"  DOCX → {os.path.basename(docx_path)}")


# ══════════════════════════════════════════════════════════════════════════
#  PDF GENERATION  (ReportLab Platypus — proper justification)
# ══════════════════════════════════════════════════════════════════════════

def _register_fonts():
    mangal_path  = os.path.join(FONTS, 'mangal.ttf')
    mangalb_path = os.path.join(FONTS, 'mangalb.ttf')
    if not pdfmetrics.getFont.__doc__ or 'Mangal' not in str(pdfmetrics._fonts):
        try:
            pdfmetrics.registerFont(TTFont('Mangal',  mangal_path))
        except Exception:
            pass
        try:
            pdfmetrics.registerFont(TTFont('MangalB', mangalb_path))
        except Exception:
            pass
        try:
            pdfmetrics.registerFontFamily('Mangal',
                                          normal='Mangal', bold='MangalB')
        except Exception:
            pass


def _make_styles():
    """Return a dict of named ParagraphStyle objects."""
    base = dict(
        fontName='Mangal',
        fontSize=11,
        leading=11 * LINE_SPACE + 2,   # leading = line height
        spaceAfter=4,
        spaceBefore=0,
        wordWrap='RTL',                # correct for Devanagari
    )

    normal = ParagraphStyle('Normal', alignment=TA_JUSTIFY, **base)

    heading = ParagraphStyle('Heading', alignment=TA_JUSTIFY,
                             fontName='MangalB', fontSize=12,
                             leading=12 * LINE_SPACE + 2,
                             spaceAfter=4, spaceBefore=0,
                             wordWrap='RTL')

    centred = ParagraphStyle('Centred', alignment=TA_CENTER,
                             fontName='MangalB', fontSize=12,
                             leading=12 * LINE_SPACE + 2,
                             spaceAfter=4, spaceBefore=0,
                             wordWrap='RTL')

    table_line = ParagraphStyle('Table', alignment=TA_LEFT,
                                fontName='Courier', fontSize=8,
                                leading=9, spaceAfter=0, spaceBefore=0)

    indent_style = ParagraphStyle('Indent', alignment=TA_JUSTIFY,
                                  fontName='Mangal', fontSize=11,
                                  leading=11 * LINE_SPACE + 2,
                                  leftIndent=28,   # ~1 cm
                                  spaceAfter=4, spaceBefore=0,
                                  wordWrap='RTL')

    return dict(normal=normal, heading=heading, centred=centred,
                table_line=table_line, indent=indent_style)


def txt_to_pdf(txt_path, pdf_path):
    _register_fonts()
    styles = _make_styles()

    with open(txt_path, encoding='utf-8') as f:
        raw = f.read()

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        topMargin=MARGIN_PT,
        bottomMargin=MARGIN_PT,
        leftMargin=MARGIN_PT,
        rightMargin=MARGIN_PT,
        title=os.path.splitext(os.path.basename(pdf_path))[0],
    )

    story = []

    for raw_line in raw.split('\n'):
        stripped = raw_line.rstrip()

        # Decorative border lines → horizontal rule
        if re.match(r'^[═─\s]{10,}$', stripped):
            story.append(HRFlowable(width='100%', thickness=0.5,
                                    color='grey', spaceAfter=4, spaceBefore=4))
            continue

        # Section spacer markers — just a small vertical gap
        if stripped.startswith('══') or stripped.startswith('──'):
            story.append(Spacer(1, 4))
            continue

        # Table / box lines — monospace, left-aligned
        if stripped.startswith(('│', '┌', '├', '└')):
            # escape XML special chars
            safe = stripped.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(safe, styles['table_line']))
            continue

        # Empty line → small spacer
        if stripped == '':
            story.append(Spacer(1, 7))
            continue

        # Escape XML special characters for all text paragraphs
        safe = stripped.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

        # Bold centred headings (★ or all-caps)
        if '★' in stripped or (stripped.isupper() and len(stripped) > 10):
            story.append(Paragraph(safe, styles['centred']))
            continue

        # Numbered section headings  e.g. "1.  परिचय"
        if re.match(r'^\s{0,3}[0-9]+[\.\)]\s+\S', stripped):
            story.append(Paragraph(safe.strip(), styles['heading']))
            continue

        # Indented sub-items (3+ leading spaces then bullet/bracket/word)
        if re.match(r'^\s{3,}[•\-\(\w]', stripped):
            story.append(Paragraph(safe.strip(), styles['indent']))
            continue

        # Normal paragraph — fully justified
        story.append(Paragraph(safe, styles['normal']))

    doc.build(story)
    print(f"  PDF  → {os.path.basename(pdf_path)}")


# ── Main ────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)

    for txt_name, out_stem in DOCS:
        txt  = os.path.join(SRC_DIR, txt_name)
        docx = os.path.join(OUT_DIR, out_stem + '.docx')
        pdf  = os.path.join(OUT_DIR, out_stem + '.pdf')

        print(f"\nProcessing: {txt_name}")
        if not os.path.exists(txt):
            print(f"  !! source not found — skipping")
            continue

        txt_to_docx(txt, docx)
        txt_to_pdf(txt, pdf)

    print("\nAll done.")
