# -*- coding: utf-8 -*-
"""
Generate DOC + PDF for all 4 PREMLATA-U02 drafts.
Rajasthan Government specifications (reams.rajasthan.gov.in):
  Page   : A4 Portrait (8.27" × 11.69")
  Margins: Top 0.9", Bottom 1", Left 1", Right 0.9"
  Font   : Mangal 11pt (Hindi)
  Spacing: 1.15 line spacing, 6pt space-after paragraph
"""

import os
import re
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch, cm

# ── Paths ──────────────────────────────────────────────────────────────────
BASE    = r"e:\Rajkumar\Legal-Correspondence_Manager\MATTERS\PREU02_PREMLATA-VS-ANIL-KHICHI"
SRC_DIR = os.path.join(BASE, "02_DRAFTS")    # working .txt drafts
OUT_DIR = os.path.join(BASE, "03_FINAL")     # .docx + .pdf finals
FONTS   = r"C:\Windows\Fonts"

# Source .txt files live in SOURCE_TXT; .docx and .pdf go to BASE directly
SRC_DIR = os.path.join(BASE, "SOURCE_TXT")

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

# ── Rajasthan Govt page specs ───────────────────────────────────────────────
PAGE_W   = Inches(8.27)
PAGE_H   = Inches(11.69)
MAR_TOP  = Inches(0.9)
MAR_BOT  = Inches(1.0)
MAR_LEFT = Inches(1.0)
MAR_RGT  = Inches(0.9)

FONT_NAME   = "Mangal"
FONT_SIZE   = Pt(11)
FONT_SIZE_H = Pt(12)   # section headings
LINE_SPACE  = 1.15


# ── helpers ────────────────────────────────────────────────────────────────
def set_line_spacing(paragraph, spacing=LINE_SPACE, space_after=Pt(4)):
    pf = paragraph.paragraph_format
    pf.line_spacing = spacing
    pf.space_after  = space_after
    pf.space_before = Pt(0)


def add_para(doc, text, bold=False, center=False,
             size=None, indent=False, font=FONT_NAME):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name   = font
    run.font.size   = size or FONT_SIZE
    run.font.bold   = bold
    # Force Unicode font
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'),    font)
    rFonts.set(qn('w:hAnsi'),    font)
    rFonts.set(qn('w:cs'),       font)
    rFonts.set(qn('w:eastAsia'), font)
    rPr.insert(0, rFonts)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if indent:
        p.paragraph_format.left_indent = Inches(0.4)
    set_line_spacing(p)
    return p


def txt_to_docx(txt_path, docx_path):
    with open(txt_path, encoding='utf-8') as f:
        raw = f.read()

    doc = Document()

    # Page size & margins
    sec = doc.sections[0]
    sec.page_width    = PAGE_W
    sec.page_height   = PAGE_H
    sec.top_margin    = MAR_TOP
    sec.bottom_margin = MAR_BOT
    sec.left_margin   = MAR_LEFT
    sec.right_margin  = MAR_RGT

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

        # Decorative border lines → thin rule rendered as centred dashes
        if re.match(r'^[═─\s]{10,}$', stripped):
            add_para(doc, '─' * 72, center=True)
            continue

        # Section headings (all caps lines or lines starting with ══)
        if stripped.startswith('══') or stripped.startswith('──'):
            # just add spacing paragraph
            add_para(doc, '')
            continue

        # Table lines — render as monospace-ish; use Courier New for tables
        if stripped.startswith('│') or stripped.startswith('┌') or \
           stripped.startswith('├') or stripped.startswith('└'):
            p   = doc.add_paragraph()
            run = p.add_run(stripped)
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
            set_line_spacing(p, spacing=1.0, space_after=Pt(0))
            continue

        # Bold centred headings (★ markers or box-title lines)
        if '★' in stripped or (stripped.isupper() and len(stripped) > 10):
            add_para(doc, stripped, bold=True, center=True, size=FONT_SIZE_H)
            continue

        # Section number headings  e.g. "1.  परिचय"
        if re.match(r'^\s{0,3}[0-9]+[\.\)]\s+\S', stripped):
            add_para(doc, stripped.strip(), bold=True, size=FONT_SIZE_H)
            continue

        # Indented sub-items (spaces + bullet / letter)
        if re.match(r'^\s{3,}[•\-\(\w]', stripped):
            add_para(doc, stripped.strip(), indent=True)
            continue

        # Normal paragraph
        add_para(doc, stripped)

    doc.save(docx_path)
    print(f"  DOCX → {os.path.basename(docx_path)}")


# ── PDF generation via ReportLab ────────────────────────────────────────────
def txt_to_pdf(txt_path, pdf_path):
    # Register Mangal
    pdfmetrics.registerFont(TTFont('Mangal',  FONTS + r'\mangal.ttf'))
    pdfmetrics.registerFont(TTFont('MangalB', FONTS + r'\mangalb.ttf'))
    pdfmetrics.registerFontFamily('Mangal', normal='Mangal', bold='MangalB')

    with open(txt_path, encoding='utf-8') as f:
        raw = f.read()

    # Page dimensions
    PW, PH = A4          # 595.27 × 841.89 pt
    MT  = 0.9  * inch
    MB  = 1.0  * inch
    ML  = 1.0  * inch
    MR  = 0.9  * inch
    TW  = PW - ML - MR   # text width

    FS       = 11        # font size pt
    FS_HEAD  = 12
    FS_TABLE = 8
    LS       = FS * 1.15 + 2   # line height

    c = canvas.Canvas(pdf_path, pagesize=A4)
    c.setTitle(os.path.splitext(os.path.basename(pdf_path))[0])

    y    = PH - MT       # current y position
    bot  = MB            # bottom boundary

    def new_page():
        nonlocal y
        c.showPage()
        y = PH - MT

    def draw_line(text, font='Mangal', size=FS, indent=0, center=False, bold=False):
        nonlocal y
        if y < bot + size + 4:
            new_page()
        fn = 'MangalB' if bold else font
        c.setFont(fn, size)
        x = ML + indent
        if center:
            tw = c.stringWidth(text, fn, size)
            x  = (PW - tw) / 2
        c.drawString(x, y, text)
        y -= (size * 1.15 + 2)

    def draw_wrapped(text, font='Mangal', size=FS, indent=0,
                     center=False, bold=False, max_w=None):
        """Word-wrap text to fit within text width."""
        nonlocal y
        fn   = 'MangalB' if bold else font
        mw   = max_w or (TW - indent)
        words = text.split()
        line  = ''
        for w in words:
            test = (line + ' ' + w).strip()
            if c.stringWidth(test, fn, size) <= mw:
                line = test
            else:
                if line:
                    draw_line(line, font=font, size=size,
                              indent=indent, center=center, bold=bold)
                line = w
        if line:
            draw_line(line, font=font, size=size,
                      indent=indent, center=center, bold=bold)

    lines = raw.split('\n')

    for raw_line in lines:
        stripped = raw_line.rstrip()

        # Decorative borders
        if re.match(r'^[═─\s]{10,}$', stripped):
            if y < bot + 10:
                new_page()
            c.setStrokeColorRGB(0.4, 0.4, 0.4)
            c.setLineWidth(0.5)
            c.line(ML, y, PW - MR, y)
            y -= 8
            continue

        # Section spacer lines
        if stripped.startswith('══') or stripped.startswith('──'):
            y -= 4
            continue

        # Table lines
        if stripped.startswith('│') or stripped.startswith('┌') or \
           stripped.startswith('├') or stripped.startswith('└'):
            if y < bot + FS_TABLE + 2:
                new_page()
            c.setFont('Courier', FS_TABLE)
            c.drawString(ML, y, stripped)
            y -= (FS_TABLE * 1.0 + 1)
            continue

        # Empty line
        if stripped == '':
            y -= FS * 0.6
            continue

        # Section number headings
        if re.match(r'^\s{0,3}[0-9]+[\.\)]\s+\S', stripped):
            draw_wrapped(stripped.strip(), size=FS_HEAD, bold=True)
            y -= 2
            continue

        # Centred heading
        if '★' in stripped or stripped.startswith('   ') and len(stripped.strip()) < 60:
            draw_wrapped(stripped.strip(), size=FS_HEAD, bold=True, center=True)
            continue

        # Indented items
        if re.match(r'^\s{3,}', stripped):
            draw_wrapped(stripped.strip(), indent=Inches(0.35))
            continue

        # Normal
        draw_wrapped(stripped)

    c.save()
    print(f"  PDF  → {os.path.basename(pdf_path)}")


# ── Main ────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    for txt_name, out_stem in DOCS:
        txt  = os.path.join(SRC_DIR, txt_name)   # source from 02_DRAFTS
        docx = os.path.join(OUT_DIR, out_stem + '.docx')
        pdf  = os.path.join(OUT_DIR, out_stem + '.pdf')

        print(f"\nProcessing: {txt_name}")
        if not os.path.exists(txt):
            print(f"  !! source not found, skipping")
            continue

        txt_to_docx(txt, docx)
        txt_to_pdf(txt, pdf)

    print("\nAll done.")
