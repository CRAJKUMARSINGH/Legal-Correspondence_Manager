# -*- coding: utf-8 -*-
"""
generate_premlata_gist.py
==========================
One-page discussion gist — Premlata Jain harassment case
Compact A4, Hindi, tight spacing, no decorative elements.
Output: OUTPUT/PREMLATA-U02/premlata_gist_2026-12-18.docx / .pdf
"""

import os, sys, shutil, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

try:
    _script = os.path.abspath(__file__)
except NameError:
    _script = os.path.abspath(sys.argv[0])

SCRIPTS_DIR = os.path.dirname(_script)
REPO_ROOT   = os.path.normpath(os.path.join(SCRIPTS_DIR, ".."))
OUTPUT_DIR  = os.path.join(REPO_ROOT, "OUTPUT", "PREMLATA-U02")
os.makedirs(OUTPUT_DIR, exist_ok=True)

DOCX_PATH = os.path.join(OUTPUT_DIR, "premlata_gist_2026-12-18.docx")
PDF_PATH  = os.path.join(OUTPUT_DIR, "premlata_gist_2026-12-18.pdf")

MANGAL = "Mangal"
BLACK  = RGBColor(0,0,0)

def sf(run, bold=False, size=11, underline=False):
    run.font.name      = MANGAL
    run.font.size      = Pt(size)
    run.font.bold      = bold
    run.font.color.rgb = BLACK
    run.font.underline = underline
    rPr = run._r.get_or_add_rPr()
    rF  = OxmlElement('w:rFonts')
    for attr in ('w:hint','w:cs','w:ascii','w:hAnsi'):
        rF.set(qn(attr), MANGAL if attr != 'w:hint' else 'cs')
    rPr.insert(0, rF)

def P(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=2, ls=14, li=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(sa)
    p.paragraph_format.line_spacing = Pt(ls)
    p.paragraph_format.left_indent  = Cm(li)
    return p

def line(doc, text, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         sa=2, ls=14, li=0, underline=False):
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    r = p.add_run(text)
    sf(r, bold=bold, size=size, underline=underline)
    return p

def mixed(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=2, ls=14, li=0):
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    for item in parts:
        r = p.add_run(item[0])
        sf(r, bold=item[1], size=item[2] if len(item)>2 else 11)
    return p

def set_tbl_borders(table):
    tpr = table._tbl.tblPr
    if tpr is None:
        tpr = OxmlElement('w:tblPr'); table._tbl.insert(0, tpr)
    for ex in tpr.findall(qn('w:tblBorders')): tpr.remove(ex)
    be = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4')
        el.set(qn('w:space'),'0');   el.set(qn('w:color'),'555555')
        be.append(el)
    tpr.append(be)

def shade(cell, fill='DDDDDD'):
    tcPr = cell._tc.get_or_add_tcPr()
    for s in tcPr.findall(qn('w:shd')): tcPr.remove(s)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),'clear'); shd.set(qn('w:color'),'auto')
    shd.set(qn('w:fill'), fill); tcPr.append(shd)

def tc(cell, text, bold=False, size=10,
       align=WD_ALIGN_PARAGRAPH.LEFT):
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.line_spacing = Pt(13)
        p.alignment = align
    if cell.paragraphs:
        r = cell.paragraphs[0].add_run(text)
        sf(r, bold=bold, size=size)

# ══════════════════════════════════════════════════════════════════════════════
def build(out_path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height   = Cm(29.7); sec.page_width    = Cm(21.0)
    sec.left_margin   = Cm(1.9);  sec.right_margin  = Cm(1.9)
    sec.top_margin    = Cm(1.7);  sec.bottom_margin = Cm(1.5)

    # ── TITLE ─────────────────────────────────────────────────────────────────
    line(doc,
         "कार्यस्थल उत्पीड़न — संक्षिप्त विवरण (चर्चा हेतु)",
         bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, sa=1, ls=16)
    mixed(doc, [
        ("पीड़िता : ", True, 10),
        ("श्रीमती प्रेमलता जैन, अति.प्र.अधि., सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर  |  ", False, 10),
        ("आरोपी : ", True, 10),
        ("श्री अनिल खिची, अधिशाषी अभियन्ता, वही कार्यालय", False, 10),
    ], align=WD_ALIGN_PARAGRAPH.CENTER, sa=0, ls=12)
    mixed(doc, [
        ("सम्पर्क परिवाद : ", True, 10),
        ("122607129678238  |  दि. 07.12.2026  |  ", False, 10),
        ("सुनवाई : ", True, 10),
        ("18.12.2026, 15:00 बजे, महिला उत्पीड़न जाँच समिति", False, 10),
    ], align=WD_ALIGN_PARAGRAPH.CENTER, sa=3, ls=12)

    # ── SECTION A — WHO IS PETITIONER ────────────────────────────────────────
    line(doc, "अ.  पीड़िता का परिचय",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    line(doc,
         "• विधि स्नातकोत्तर (LL.M.)  • मई 2026 में पदोन्नति पर नए कार्यालय में आईं  "
         "• 25 कार्मिकों में एकमात्र महिला अधिकारी  • बिना प्रशिक्षण IFMS 3.0, GST, "
         "SNA, EMB, Waam सभी नए पोर्टल स्वयं सीखे  • शनिवार-रविवार घर से भी कार्य किया।",
         bold=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=13)

    # ── SECTION B — CHRONOLOGY TABLE ─────────────────────────────────────────
    line(doc, "ब.  उत्पीड़न की प्रमुख घटनाएँ — कालक्रम",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)

    COL = [1.0, 4.4, 4.4, 2.5]
    tbl = doc.add_table(rows=1, cols=4)
    tbl.style = 'Table Grid'
    set_tbl_borders(tbl)
    for i, (cell, hw) in enumerate(zip(tbl.rows[0].cells, COL)):
        cell.width = Cm(hw); shade(cell)
        tc(cell, ["दिनांक","घटना","स्वरूप / प्रभाव","उपस्थित"][i],
           bold=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)

    rows = [
        ("मई 2026\n(प्रवेश दिवस)",
         "बिना सहयोग कैशियर दायित्व थोपा — 'आप करोगी'",
         "अपमान; बिना प्रशिक्षण कार्यभार",
         "Manohar, Dilip, Surendra"),
        ("मई–अक्टूबर 2026\n(5 बार)",
         "IFMS Password 5 बार बदला — प्रार्थिनी को अनभिज्ञ रखा; configuration बार-बार बदला",
         "कार्य ठप; Contractor का दबाव; प्रार्थिनी दोषी",
         "XEN, Operator"),
        ("जुलाई–अगस्त 2026",
         "बजट — अचानक PDF भेजी, अगले दिन हस्ताक्षर माँगे; प्रार्थिनी ने तत्काल बनाया — XEN ने 45 दिन रोका, फिर Jaipur भेजा",
         "सोची-समझी प्रताड़ना सिद्ध",
         "XEN, MSJ"),
        ("जुलाई–नवम्बर 2026\n(न्यूनतम 25 बार)",
         "बेगार — DA/EE के GST व Treasury objection का काम प्रार्थिनी पर थोपा; Contractor को झगड़ने भेजा",
         "Finance Rules का उल्लंघन; अनुचित कार्यभार",
         "DA, XEN, Contractor"),
        ("नवम्बर–दिसम्बर 2026",
         "बदतमीजी, बुरा-भला, 'छोड़ दो' — नियमित verbal abuse; meetings में अकेला रखा",
         "Isolation; मानसिक पीड़ा",
         "समस्त स्टाफ"),
        ("07.12.2026",
         "सम्पर्क पोर्टल पर परिवाद 122607129678238 दर्ज — परिवाद की सूचना आरोपी तक लीक",
         "अपमान सार्वजनिक",
         "Dilip, Surendra\n(12:30 बजे)"),
        ("08.12.2026",
         "XEN ने सीधे धमकी — 'शिकायत करोगी तो सब काम छीन लूँगा'",
         "प्रत्यक्ष धमकी; प्रतिशोध सिद्ध",
         "XEN (एकांत में)"),
        ("09.12.2026",
         "प्रतिशोधात्मक कार्य-विभाजन आदेश क्र. 1165/66 — असंगत कार्यभार",
         "धमकी की पूर्ति; दमन",
         "समस्त स्टाफ"),
        ("15.12.2026",
         "DA के साथ XEN-प्रेरित मुख-विवाद — 12 बजे, कार्यालय में",
         "सार्वजनिक असम्मान",
         "DA, स्टाफ"),
        ("16.12.2026",
         "Official WhatsApp Group से XEN ने Admin के रूप में प्रार्थिनी को हटाया",
         "डिजिटल तिरस्कार; isolation पराकाष्ठा",
         "समस्त Group सदस्य"),
    ]

    for rd in rows:
        row = tbl.add_row()
        for i, (cell, cw) in enumerate(zip(row.cells, COL)):
            cell.width = Cm(cw)
            tc(cell, rd[i], bold=False, size=10)

    P(doc, sa=3, ls=8)

    # ── SECTION C — LEGAL POINTS ──────────────────────────────────────────────
    line(doc, "स.  विधिक आधार (Legal Grounds)",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    line(doc,
         "① POSH Act 2013 / Vishakha 1997 — Hostile Work Environment  "
         "② Rajasthan Govt Servants' Conduct Rules 1971, Rule 3 — Misconduct  "
         "③ प्राकृतिक न्याय — परिवाद लम्बित रहते प्रतिशोधात्मक आदेश (Audi alteram partem का उल्लंघन)  "
         "④ Finance Rules — XEN का Approver दायित्व, अधीनस्थ पर थोपना अनुचित।",
         bold=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=13)

    # ── SECTION D — CONTEXT ───────────────────────────────────────────────────
    line(doc, "द.  विशेष सन्दर्भ",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    line(doc,
         "• PWD की Cabinet Minister माननीया श्रीमती दिया कुमारी जी एवं राज्य मंत्री — दोनों महिलाएँ।  "
         "• संसद द्वारा महिला आरक्षण विधेयक पारित।  "
         "• गुलाब बाग परिसर में आरोपी के उपर के 2 वरिष्ठ अधिकारी — फिर भी प्रार्थिनी को "
         "सीधे सम्पर्क पोर्टल जयपुर जाना पड़ा — उच्चाधिकारियों की संवेदनहीनता का प्रमाण।",
         bold=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=13)

    # ── SECTION E — PRAYER SUMMARY ────────────────────────────────────────────
    line(doc, "न.  माँगें (Prayer)",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    line(doc,
         "① स्वतन्त्र एवं निष्पक्ष जाँच  "
         "② आदेश क्र. 1165/66 पर तत्काल रोक एवं कार्यस्थल संरक्षण  "
         "③ श्री अनिल खिची के विरुद्ध विभागीय दण्ड  "
         "④ गुलाब बाग परिसर के सभी 16 PWD कार्यालयों में Gender Sensitisation एवं POSH Compliance  "
         "⑤ प्रतिष्ठा की पुनर्स्थापना।",
         bold=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4, ls=13)

    # ── FOOTER LINE ───────────────────────────────────────────────────────────
    mixed(doc, [
        ("सम्पूर्ण साक्ष्य सहित विस्तृत अभ्यावेदन (12 घटनाएँ, 9 संलग्नक) पृथक से प्रस्तुत है।  |  "
         "मो. : ", False, 9),
        ("7568777171", True, 9),
        ("  |  दिनांक : 18.12.2026", False, 9),
    ], align=WD_ALIGN_PARAGRAPH.CENTER, sa=0, ls=12)

    for s in doc.sections:
        s.page_width=Cm(21.0); s.page_height=Cm(29.7)
        s.left_margin=Cm(1.9); s.right_margin=Cm(1.9)
        s.top_margin=Cm(1.7);  s.bottom_margin=Cm(1.5)

    doc.save(out_path)
    print(f"[DOCX] Saved → {out_path}")


# ══════════════════════════════════════════════════════════════════════════════
def to_pdf(docx_path, pdf_path):
    try:
        import win32com.client
    except ImportError:
        print("pywin32 missing"); return False
    _t = tempfile.mkdtemp()
    dt = os.path.join(_t,"g.docx"); pt = os.path.join(_t,"g.pdf")
    shutil.copy2(docx_path, dt); os.chmod(dt, 0o666)
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        d = word.Documents.Open(dt)
        d.ExportAsFixedFormat(OutputFileName=pt, ExportFormat=17,
            OpenAfterExport=False, OptimizeFor=0, Range=0,
            IncludeDocProps=True, KeepIRM=True, CreateBookmarks=0,
            DocStructureTags=True, BitmapMissingFonts=True, UseISO19005_1=False)
        d.Close(False)
        shutil.copy2(pt, pdf_path)
        print(f"[PDF]  Saved → {pdf_path}  ({os.path.getsize(pdf_path):,} bytes)")
        return True
    except Exception as e:
        print(f"ERROR: {e}"); return False
    finally:
        word.Quit(); shutil.rmtree(_t, ignore_errors=True)


if __name__ == "__main__":
    print("Building one-page gist...")
    build(DOCX_PATH)
    print("Converting to PDF...")
    ok = to_pdf(DOCX_PATH, PDF_PATH)
    print()
    print("="*60)
    print("  GIST OUTPUT")
    print("="*60)
    print(f"  DOCX : {DOCX_PATH}")
    print(f"  PDF  : {PDF_PATH}" if ok else "  PDF  : FAILED")
    print("="*60)
