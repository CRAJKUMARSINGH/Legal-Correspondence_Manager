# -*- coding: utf-8 -*-
"""
generate_docs.py  — PREU02  (explicit builder, v2)
===================================================
Builds all 4 final documents as proper python-docx files and converts
to PDF via MS Word (win32com) — identical approach to the reference
generate_premlata_hearing_representation.py.

Page layout (matches reference):
  A4 portrait  |  L=1.9 cm  R=1.9 cm  T=1.9 cm  B=1.5 cm
  Mangal 11 pt body  |  Mangal 12 pt headings / subject
  Line spacing Pt(15) body, Pt(13) address lines
  Body paragraphs: JUSTIFY  |  Address lines: LEFT
  Tables: real python-docx tables, Mangal 10 pt, bordered
"""

import os, sys, shutil, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Paths ──────────────────────────────────────────────────────────────────
BASE    = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\PREU02_PREMLATA-VS-ANIL-KHICHI"
OUT_DIR = os.path.join(BASE, "03_FINAL")
os.makedirs(OUT_DIR, exist_ok=True)

MANGAL = "Mangal"
BLACK  = RGBColor(0x00, 0x00, 0x00)

# ── Low-level helpers (identical to reference script) ─────────────────────

def sf(run, bold=False, size=11, underline=False, font=MANGAL):
    run.font.name      = font
    run.font.size      = Pt(size)
    run.font.bold      = bold
    run.font.color.rgb = BLACK
    run.font.underline = underline
    rPr    = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:hint'),  'cs')
    rFonts.set(qn('w:cs'),    font)
    rFonts.set(qn('w:ascii'), font)
    rFonts.set(qn('w:hAnsi'), font)
    rPr.insert(0, rFonts)

def P(doc, sa=3, ls=15, li=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(sa)
    p.paragraph_format.line_spacing = Pt(ls)
    p.paragraph_format.left_indent  = Cm(li)
    return p

def line(doc, text, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT,
         sa=3, ls=15, li=0, underline=False):
    p = P(doc, sa=sa, ls=ls, li=li)
    p.alignment = align
    r = p.add_run(text)
    sf(r, bold=bold, size=size, underline=underline)
    return p

def jline(doc, text, bold=False, size=11, sa=3, ls=15, li=0):
    """Justified paragraph — standard body text."""
    return line(doc, text, bold=bold, size=size,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=sa, ls=ls, li=li)

def mixed(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15, li=0):
    p = P(doc, sa=sa, ls=ls, li=li)
    p.alignment = align
    for item in parts:
        text = item[0]; bold = item[1]; size = item[2]
        font = item[3] if len(item) > 3 else MANGAL
        r = p.add_run(text)
        sf(r, bold=bold, size=size, font=font)
    return p

def section_heading(doc, text, sa=2):
    """Bold left-aligned section heading, 12 pt."""
    return line(doc, text, bold=True, size=12,
                align=WD_ALIGN_PARAGRAPH.LEFT, sa=sa, ls=15)

def divider(doc):
    """Thin horizontal rule as a paragraph border — no decorative dash lines."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'),   'single')
    bot.set(qn('w:sz'),    '4')
    bot.set(qn('w:space'), '1')
    bot.set(qn('w:color'), '888888')
    pBdr.append(bot)
    pPr.append(pBdr)
    return p

def page_setup(doc):
    for s in doc.sections:
        s.page_width    = Cm(21.0)
        s.page_height   = Cm(29.7)
        s.left_margin   = Cm(1.9)
        s.right_margin  = Cm(1.9)
        s.top_margin    = Cm(1.9)
        s.bottom_margin = Cm(1.5)

# ── Table helpers ──────────────────────────────────────────────────────────

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        table._tbl.insert(0, tblPr)
    for existing in tblPr.findall(qn('w:tblBorders')):
        tblPr.remove(existing)
    bel = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'),   'single')
        el.set(qn('w:sz'),    '4')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '444444')
        bel.append(el)
    tblPr.append(bel)

def shade_cell(cell, fill='D9D9D9'):
    tcPr = cell._tc.get_or_add_tcPr()
    for s in tcPr.findall(qn('w:shd')):
        tcPr.remove(s)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  fill)
    tcPr.append(shd)

def set_cell_width(cell, cm_val):
    tcPr = cell._tc.get_or_add_tcPr()
    for w in tcPr.findall(qn('w:tcW')):
        tcPr.remove(w)
    tcW = OxmlElement('w:tcW')
    # convert cm to twentieths of a point (twips)
    twips = int(cm_val * 567)   # 1 cm = 567 twips
    tcW.set(qn('w:w'),    str(twips))
    tcW.set(qn('w:type'), 'dxa')
    tcPr.append(tcW)

def tbl_cell(cell, text, bold=False, size=10,
             align=WD_ALIGN_PARAGRAPH.LEFT):
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.line_spacing = Pt(13)
        p.alignment = align
        if p.runs:
            for r in p.runs:
                r.text = ''
    if cell.paragraphs:
        rr = cell.paragraphs[0].add_run(text)
        sf(rr, bold=bold, size=size)
    else:
        p  = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.line_spacing = Pt(13)
        p.alignment = align
        rr = p.add_run(text)
        sf(rr, bold=bold, size=size)

def add_table_row(tbl, col_widths, values, bold=False, size=10,
                  header=False):
    row = tbl.add_row()
    for i, (cell, cw, val) in enumerate(zip(row.cells, col_widths, values)):
        set_cell_width(cell, cw)
        if header:
            shade_cell(cell)
        tbl_cell(cell, val, bold=(bold or header), size=size,
                 align=WD_ALIGN_PARAGRAPH.CENTER if header and i == 0
                 else WD_ALIGN_PARAGRAPH.LEFT)
    return row

def add_pn(doc):
    section = doc.sections[0]
    footer  = section.footer
    for p in footer.paragraphs:
        for r in p.runs:
            r.text = ""
    fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after  = Pt(0)
    run = fp.add_run()
    sf(run, size=10)
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); run._r.append(b)
    t = OxmlElement('w:instrText'); t.set(qn('xml:space'), 'preserve')
    t.text = 'PAGE'; run._r.append(t)
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end');   run._r.append(e)

# ── Closing block (same for all 4 docs) ───────────────────────────────────

def closing_block(doc, place='उदयपुर', date='21.12.2026'):
    P(doc, sa=5, ls=8)
    line(doc, "भवदीया,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=10, ls=13)
    line(doc, "हस्ताक्षर : ___________________________",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)
    line(doc, "(श्रीमती प्रेमलता जैन)", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)
    line(doc, "सा.नि.वि. जिला खण्ड द्वितीय, उदयपुर।",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)
    line(doc, "मो. : 7568777171",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)
    line(doc, f"स्थान : {place}          दिनांक : {date}",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13)

# ══════════════════════════════════════════════════════════════════════════
#  DOC 1 — महिला पुलिस थाना शिकायत
# ══════════════════════════════════════════════════════════════════════════

def build_doc1(out_path):
    doc = Document()
    page_setup(doc)
    add_pn(doc)

    # ── Title ──
    line(doc, "प्रार्थना-पत्र — महिला पुलिस थाना, उदयपुर",
         bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=4, ls=16)
    divider(doc)
    P(doc, sa=2, ls=8)

    # ── Addressee ──
    line(doc, "सेवा में,",   align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "थानाध्यक्ष,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "महिला पुलिस थाना,",   align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "उदयपुर (राजस्थान)",   align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    # ── Sender ──
    line(doc, "प्रेषक :", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "श्रीमती प्रेमलता जैन,", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "सार्व.नि.वि., जिला खण्ड द्वितीय, उदयपुर।",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "मो. : 7568777171",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    mixed(doc, [("दिनांक : ", True, 11), ("21 दिसम्बर 2026", False, 11),
                ("     सम्पर्क परिवाद सं. : ", True, 11),
                ("122607129678238, दि. 07.12.2026", False, 11)],
          align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=13)

    # ── Subject ──
    mixed(doc, [("विषय : ", True, 12),
                ("श्री अनिल खिची, अधिशाषी अभियन्ता, सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर "
                 "द्वारा कार्यस्थल पर नियोजित उत्पीड़न, अपमान, असहयोग, बेगार, "
                 "प्रतिशोधात्मक कार्यवाही, दमन एवं महिला उत्पीड़न समिति-सुनवाई को "
                 "विधिक रूप से शून्यकरणीय (Vitiated) करने के विरुद्ध — शिकायत एवं "
                 "कार्यवाही की प्रार्थना।", False, 12)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)
    divider(doc)

    # ── Section 1 ──
    section_heading(doc, "1.  प्रार्थिनी का परिचय एवं सेवा-निष्ठा")
    jline(doc,
          "प्रार्थिनी श्रीमती प्रेमलता जैन, अतिरिक्त प्रशासनिक अधिकारी, सार्व.नि.वि., "
          "जिला खण्ड द्वितीय, उदयपुर, विधि स्नातकोत्तर (LL.M.) हैं। उन्होंने मई 2026 में "
          "पदोन्नति पर Electric खण्ड से जिला खण्ड द्वितीय में प्रवेश किया। नए कार्यालय में "
          "ये 15 कार्मिकों में एकमात्र महिला अधिकारी हैं।", sa=3, ls=15)
    jline(doc,
          "प्रार्थिनी ने IFMS 3.0, Waam, GST Portal, SNA, IFMS Payment, E-Grass, Eproc, "
          "Paymanager, DIPR Web सहित 10 से अधिक प्रकार के ऑनलाइन कार्य बिना किसी औपचारिक "
          "प्रशिक्षण के, केवल अपनी लगन एवं कर्तव्यबोध से सीखे और सम्पन्न किए। "
          "शनिवार–रविवार को भी घर से कार्य करने के प्रमाण उपलब्ध हैं।", sa=3, ls=15)
    mixed(doc, [("सेवा-संकल्प : ", True, 11),
                ("प्रार्थिनी इन विपरीत परिस्थितियों में भी पद नहीं छोड़ना चाहतीं, क्योंकि नया "
                 "सॉफ्टवेयर सीखकर, राज्य-हित में, कर्तव्यनिष्ठ सेवा देना उनका संकल्प है। "
                 "भ्रष्ट अथवा असहयोगी तत्त्वों के लिए स्थान रिक्त करना राज्य एवं जनता के "
                 "साथ विश्वासघात होगा।", False, 11)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    jline(doc,
          "उल्लेखनीय सन्दर्भ : (क) राजस्थान सरकार PWD की कैबिनेट मंत्री माननीया "
          "श्रीमती दिया कुमारी जी एवं राज्य मंत्री दोनों महिलाएँ हैं; (ख) संसद के दोनों "
          "सदनों द्वारा महिला आरक्षण विधेयक पारित हो चुका है। ऐसे प्रगतिशील परिवेश में "
          "15 कार्मिकों के कार्यालय की एकमात्र महिला अधिकारी का यह अनुभव विभागीय संस्कृति "
          "पर गम्भीर प्रश्न उठाता है।", sa=3, ls=15)
    jline(doc,
          "यह प्रार्थना-पत्र केवल श्री अनिल खिची के विरुद्ध है। (प्रार्थिनी की पूर्व "
          "पोस्टिंग में एक अन्य अधिकारी द्वारा भी दुर्व्यवहार हुआ था — वह एक पृथक "
          "प्रकरण है।)", sa=5, ls=15)
    divider(doc)

    # ── Section 2 — Chronological Table ──
    section_heading(doc, "2.  उत्पीड़न की कालानुक्रमिक घटना-तालिका")
    line(doc, "(हस्तलिखित नोट्स, सम्पर्क परिवाद एवं कार्यालयीन अभिलेखों पर आधारित)",
         size=10, align=WD_ALIGN_PARAGRAPH.LEFT, sa=3, ls=13)

    COL_W = [0.9, 2.3, 6.5, 2.8, 2.6]  # total ≈ 15.1 cm (fits 17.2 cm text width)
    headers = ["क्र.", "दिनांक / अवधि", "घटना का विवरण",
               "उपस्थित व्यक्ति", "तात्कालिक प्रभाव"]
    tbl = doc.add_table(rows=1, cols=5)
    tbl.style = 'Table Grid'
    set_table_borders(tbl)
    for i, (cell, hw) in enumerate(zip(tbl.rows[0].cells, COL_W)):
        set_cell_width(cell, hw)
        shade_cell(cell)
        tbl_cell(cell, headers[i], bold=True, size=10,
                 align=WD_ALIGN_PARAGRAPH.CENTER)

    rows = [
        ("1", "मई–जुलाई 2026",
         "IFMS 3.0 लॉन्च, Waam बन्द। XEN ने न Helpline से बात की, न email forward किया, "
         "न FDR/रसीदों का लिखित ब्यौरा दिया। Bhagwati Computer operator को उन्होंने "
         "निर्देश दिया — प्रार्थिनी को किनारे रखकर।",
         "XEN, स्टाफ",
         "अकेलेपन में नई प्रणाली; कार्य ठप; अनावश्यक खिंचाई"),
        ("2", "मई–अक्टूबर 2026 (5 माह, ~12 बार)",
         "IFMS 3.0 में बार-बार Password बदला — प्रार्थिनी को अनभिज्ञ रखा। "
         "Work allotment में बार-बार configuration changes। "
         "Maker-Checker-Approver की धारणा XEN ने कभी नहीं सीखी।",
         "XEN, Configuration-operator",
         "बिलों में देरी; Contractor का दबाव; प्रार्थिनी दोषी ठहराई गईं"),
        ("3", "जुलाई–अगस्त 2026",
         "बजट तैयारी — XEN ने न previous budget की soft/hard copy दी, न TA का सहयोग। "
         "एक शाम PDF भेजकर अगली सुबह हस्ताक्षर करने को कहा। "
         "बजट प्रस्तुत होने के 45 दिन बाद जयपुर भेजा — दबाव सिद्ध।",
         "XEN, Bhagwati Computer (MSJ)",
         "45 दिन अकेले बजट से संघर्ष; सोची-समझी प्रताड़ना"),
        ("4", "जुलाई–नवम्बर 2026 (~25 बार)",
         "बेगार (Forced Labour) — GST objection, Treasury objection DA और EE के विषय। "
         "XEN ने Contractor को 'Madam के पास जाओ' कहकर भेजा। "
         "Earnest Money DD-प्रकरण में Contractor को प्रार्थिनी से झगड़ने के लिए प्रेरित किया।",
         "DA, XEN, एक Contractor",
         "अन्य अधिकारियों का कार्य प्रार्थिनी पर; अपमान एवं विवाद"),
        ("5", "अक्टूबर–नवम्बर 2026",
         "Tender opening, Technical Evaluation — XEN के कार्यक्षेत्र के कार्य "
         "प्रार्थिनी पर थोपे। DSC (Digital Signature Certificate) हमेशा गायब — "
         "Finance Rules के विरुद्ध XEN का दायित्व प्रार्थिनी पर थोपा।",
         "XEN, DA, Dilip",
         "सार्वजनिक अपमान; DSC-विवाद; अनुचित कार्यभार"),
        ("6", "नवम्बर–दिसम्बर 2026 (नियमित)",
         "XEN बिना कारण बदतमीजी; बुरा-भला कहना; 'नहीं आता तो छोड़ दो' — अनगिनत बार। "
         "Division staff meetings से प्रार्थिनी को नियमित रूप से बाहर रखना।",
         "DA, Manohar, Dilip, Surendra",
         "Isolation; लगातार मानसिक पीड़ा; कार्यक्षमता पर प्रतिकूल प्रभाव"),
        ("7", "07.12.2026 (12:30 बजे)",
         "प्रार्थिनी ने असहनीय अपमान सहते हुए सम्पर्क पोर्टल पर परिवाद सं. "
         "122607129678238 दर्ज कराया। परिवाद की सूचना दुर्भावनापूर्वक आरोपी को पहुँचाई गई।",
         "Dilip, Surendra",
         "अपमान सार्वजनिक; परिवाद की सूचना आरोपी तक लीक हुई"),
        ("8", "08.12.2026",
         "XEN ने बुलाकर सीधी धमकी दी — 'तुम ऐसी शिकायत करोगी तो मैं तुमसे "
         "सब काम छीन लूँगा।'",
         "XEN श्री अनिल खिची (प्रार्थिनी एकमात्र उपस्थित)",
         "प्रत्यक्ष धमकी; प्रतिशोधात्मक कृत्य सिद्ध; मानसिक आघात"),
        ("9", "09.12.2026",
         "कार्यालय आदेश क्र. 1165/66 जारी — बड़गाँव ऑडिटर, तारांकित-अतारांकित प्रश्न, "
         "आपदा रिपेयर, MP/MLA/LAD, वर्कचार्ज शाखा — समस्त कार्यभार प्रार्थिनी पर थोपा।",
         "कार्यालय के समस्त कार्मिक",
         "कार्यभार में अनुपातहीन वृद्धि; धमकी की पूर्ति; दमन स्पष्ट"),
        ("10", "15.12.2026 (12:00 बजे)",
         "DA के साथ XEN की प्रेरणा से कार्यालय में मुख-विवाद की स्थिति। "
         "पुरुष-बहुल वातावरण में सार्वजनिक अपमान।",
         "DA, कार्यालय स्टाफ",
         "महिला अधिकारी का सार्वजनिक असम्मान; isolation का हिस्सा"),
        ("11", "16.12.2026",
         "XEN ने Official WhatsApp Group Admin के रूप में प्रार्थिनी को Group से हटाया — "
         "परिवाद के 9 दिन बाद, सुनियोजित तिरस्कार।",
         "कार्यालय के समस्त स्टाफ",
         "डिजिटल माध्यम से सार्वजनिक तिरस्कार; isolation की पराकाष्ठा"),
        ("12", "18.12.2026, 3:00 बजे (सुनवाई)",
         "समिति-सुनवाई में आरोपी अपने अनाहूत अधीनस्थों — राहुल मीना (DA), दिलीप, "
         "मनोहर गमेती, सुरेन्द्र, शशि सेन — को लेकर आए। समिति के समक्ष प्रार्थिनी से "
         "बहस; शक्ति-प्रदर्शन। अपने मोबाइल से महिला अधीनस्थों को कॉल कर "
         "समिति-अध्यक्षा को फोन सौंपा। POSH Act एवं प्राकृतिक न्याय का उल्लंघन।",
         "समिति-अध्यक्षा निशा व्यास; आरोपी; राहुल मीना, दिलीप, मनोहर, सुरेन्द्र, शशि सेन",
         "प्राकृतिक न्याय का उल्लंघन; सुनवाई शून्यकरणीय; निष्पक्ष सुनवाई का अधिकार नहीं मिला"),
        ("13", "18.12.2026 (सुनवाई, 3:00 बजे)",
         "(क) आरोपी ने असत्य कथन कहा — \"इनका पुराने कार्यालय का रिकॉर्ड खराब है।\" "
         "यह Pre-formed Bias का प्रमाण है। "
         "(ख) बिना अनुमति महिला अधीनस्थों की कॉल रिकॉर्डिंग सुनवाई-कक्ष में "
         "सार्वजनिक रूप से चलाई — अनु. 21 (Right to Privacy) का उल्लंघन।",
         "समिति-अध्यक्षा निशा व्यास; आरोपी; उपस्थित अधीनस्थ कर्मी",
         "आरोपी का पूर्वाग्रह स्वयंसिद्ध; POSH Act 2013 धारा 11 का उल्लंघन; सुनवाई शून्यकरणीय"),
    ]
    for rv in rows:
        add_table_row(tbl, COL_W, rv)
    P(doc, sa=4, ls=8)
    divider(doc)

    # ── Section 3 ──
    section_heading(doc, "3.  सम्पर्क परिवाद एवं प्रतिशोधात्मक कार्य-विभाजन आदेश")
    jline(doc,
          "दिनांक 07.12.2026 को प्रार्थिनी ने सम्पर्क पोर्टल जयपुर पर परिवाद संख्या "
          "122607129678238 दर्ज कराया। शिकायत दर्ज करते समय प्रार्थिनी को असहनीय अपमान, "
          "शर्म एवं मानसिक कमजोरी का बोध हुआ; यह भाव उनके सहकर्मियों ने प्रत्यक्ष देखा। "
          "परिवाद की सूचना दुर्भावनापूर्वक आरोपी को दी गई।", sa=3, ls=15)
    jline(doc,
          "दिनांक 08.12.2026 को XEN ने बुलाकर धमकी दी — "
          "'तुम ऐसी शिकायत करोगी तो मैं तुमसे सब काम छीन लूँगा।' "
          "दिनांक 09.12.2026 को कार्यालय आदेश क्रमांक 1165/66 जारी हुआ — "
          "परिवाद के विषयवस्तु से पूर्णतः असम्बन्धित, केवल धमकी की पूर्ति मात्र।",
          sa=3, ls=15)
    mixed(doc, [("उल्लेखनीय : ", True, 11),
                ("आरोपी के उपर के 2 वरिष्ठ अधिकारी गुलाब बाग परिसर में ही उपस्थित हैं — "
                 "फिर भी प्रार्थिनी को सम्पर्क पोर्टल जयपुर से सम्पर्क क्यों करना पड़ा? "
                 "यह उच्चाधिकारियों की संवेदनहीनता एवं Supervision-विफलता का स्पष्ट साक्ष्य है।",
                 False, 11)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)
    divider(doc)

    # ── Section 4 ──
    section_heading(doc, "4.  विधिक वर्गीकरण (Legal Characterisation)")
    for lbl, body in [
        ("4.1  POSH / Vishakha सिद्धान्त : ",
         "यद्यपि वर्तमान उत्पीड़न प्रकृति में यौन उत्पीड़न नहीं है, तथापि Sexual Harassment "
         "of Women at Workplace (Prevention, Prohibition & Redressal) Act, 2013 तथा "
         "Vishakha Guidelines 1997 का मूल सिद्धान्त — 'safe, dignified and non-hostile "
         "work environment' — पूर्णतः लागू होता है। बदतमीजी, isolation, configuration "
         "sabotage, बेगार एवं public rebuke मिलकर 'hostile work environment' की परिभाषा "
         "में आते हैं।"),
        ("4.2  सेवा नियम / आचरण नियम : ",
         "Rajasthan Government Servants' Conduct Rules, 1971 के Rule 3 के अन्तर्गत "
         "किसी अधीनस्थ को प्रताड़ित करना, असहयोग करना, बेगार थोपना तथा "
         "प्रतिशोधात्मक कार्यवाही करना — प्रत्येक कृत्य दुराचरण (Misconduct) है।"),
        ("4.3  प्राकृतिक न्याय : ",
         "Audi alteram partem — परिवाद लम्बित रहते हुए कार्य-विभाजन आदेश से प्रार्थिनी को "
         "एकतरफा दण्डित करना, न्याय के सिद्धान्त का उल्लंघन है। "
         "Nemo judex in causa sua — आरोपी स्वयं अपनी शक्ति से प्रार्थिनी को प्रभावित कर रहा है।"),
        ("4.4  सुनवाई में अवैध कृत्य : ",
         "दिनांक 18.12.2026 की सुनवाई में आरोपी द्वारा अनाहूत अधीनस्थों को लाना, "
         "प्रार्थिनी से समिति के समक्ष ही बहस करना तथा अपने नियंत्राधीन महिला "
         "कर्मचारियों से समिति-अध्यक्षा को कॉल कराना — ये कृत्य POSH Act 2013 की "
         "धारा 11 एवं प्राकृतिक न्याय के सिद्धान्तों का सीधा उल्लंघन हैं। "
         "सुनवाई-कार्यवाही इस कारण विधिक रूप से शून्यकरणीय (Vitiated) हो गई।"),
        ("4.5  लैंगिक संवेदनशीलता : ",
         "राजस्थान PWD की Cabinet Minister माननीया श्रीमती दिया कुमारी जी एवं राज्य मंत्री "
         "दोनों महिलाएँ हैं। संसद ने महिला आरक्षण विधेयक पारित किया है। ऐसे में "
         "15 कार्मिकों के कार्यालय की एकमात्र महिला अधिकारी — जो वरिष्ठ, LL.M. एवं "
         "कर्तव्यनिष्ठ हैं — का यह अनुभव विभागीय Gender Sensitisation की सम्पूर्ण विफलता है।"),
        ("4.6  मानसिक स्वास्थ्य पर प्रभाव : ",
         "लगातार अपमान, isolation, सार्वजनिक फटकार एवं धमकियों के कारण प्रार्थिनी "
         "गम्भीर मानसिक पीड़ा की स्थिति में हैं। बार-बार पुरुष-बहुल वातावरण में "
         "सार्वजनिक रूप से शर्मिन्दा किए जाने से कोई भी नारी मानसिक रूप से दृढ़ "
         "नहीं रह सकती।"),
        ("4.7  'अनिल खिची मैनुअल' — प्रणालीगत उत्पीड़न : ",
         "कार्यालय के कर्मचारियों में यह सर्वविदित है कि यहाँ PWD Manual नहीं, "
         "'अनिल खिची मैनुअल' चलता है — जिसकी धाराएँ हैं : (i) Isolation; "
         "(ii) असभ्य व्यवहार; (iii) मनमाना IFMS Configuration (10+ बार); "
         "(iv) Password परिवर्तन बिना बताए (5 माह में 5 बार); "
         "(v) Contractor को हथियार बनाना; (vi) WhatsApp Group से निष्कासन (16.12.2026); "
         "(vii) सुनवाई-कक्ष में शक्ति-प्रदर्शन (18.12.2026)।"),
    ]:
        mixed(doc, [(lbl, True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    # ── Section 5 ──
    section_heading(doc, "5.  प्रार्थना — अनुतोष (Relief Sought)")
    for i, body in enumerate([
        "इस प्रार्थना-पत्र को शिकायत के रूप में दर्ज कर उचित पुलिस कार्यवाही प्रारंभ की जाए।",
        "श्री अनिल खिची के विरुद्ध धमकी, उत्पीड़न एवं अपमान के सन्दर्भ में "
        "आवश्यक कानूनी कार्यवाही की जाए।",
        "जाँच लम्बित रहने तक प्रार्थिनी को कार्यस्थल पर तत्काल संरक्षण सुनिश्चित किया जाए।",
        "आरोपी को प्रार्थिनी के कार्य एवं सेवा-शर्तों में कोई भी प्रतिशोधात्मक परिवर्तन "
        "करने से रोका जाए।",
        "18.12.2026 की सुनवाई में अनाहूत व्यक्तियों को लाकर समिति-कार्यवाही को "
        "शून्यकरणीय बनाने के कृत्य का भी संज्ञान लिया जाए।",
        "प्रार्थिनी की प्रतिष्ठा की पुनर्स्थापना एवं सुरक्षित, सम्मानजनक "
        "कार्य-वातावरण सुनिश्चित किया जाए।",
    ], 1):
        mixed(doc, [(f"{i}.  ", True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    # ── Annexures ──
    section_heading(doc, "संलग्नक :")
    for i, ann in enumerate([
        "सम्पर्क पोर्टल परिवाद 122607129678238 की प्रति एवं प्रगति",
        "कार्य-विभाजन आदेश क्र. 1165/66, दिनांक 09.12.2026",
        "सुनवाई नोटिस क्रमांक 2, दिनांक 17.12.2026",
        "WhatsApp संदेशों का प्रिंट (31.10.2026 एवं 02.11.2026)",
        "हस्तलिखित टिप्पणियाँ (तिथिवार)",
    ], 1):
        line(doc, f"   {i}.  {ann}",
             align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)
    jline(doc,
          "घोषणा : उपरोक्त समस्त तथ्य मेरी जानकारी एवं विश्वास के अनुसार सत्य हैं।",
          sa=3, ls=15)

    closing_block(doc)
    page_setup(doc)
    doc.save(out_path)
    print(f"  DOCX → {os.path.basename(out_path)}")


# ══════════════════════════════════════════════════════════════════════════
#  DOC 2 — गोपनीय / SE पुनः सुनवाई अनुरोध
# ══════════════════════════════════════════════════════════════════════════

def build_doc2(out_path):
    doc = Document()
    page_setup(doc)
    add_pn(doc)

    line(doc, "गोपनीय / CONFIDENTIAL",
         bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=4, ls=16)
    divider(doc)
    P(doc, sa=2, ls=8)

    line(doc, "सेवा में,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "श्रीमान् अधीक्षण अभियंता,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "सा.नि.वि. नगर वृत्त, उदयपुर",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    mixed(doc, [("विषय : ", True, 12),
                ("दिनांक 18.12.2026 की महिला उत्पीड़न समिति-सुनवाई — आरोपी के अवैध कृत्यों "
                 "एवं प्रक्रियागत विफलता के कारण सुनवाई का विधिक रूप से शून्यकरणीय (Vitiated) "
                 "होना — पुनः सुनवाई आयोजित कराने के लिए हस्तक्षेप का सादर अनुरोध।", False, 12)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4, ls=15)

    section_heading(doc, "संदर्भ :", sa=1)
    for ref in [
        "(1) सम्पर्क पोर्टल परिवाद संख्या 122607129678238, दिनांक 07.12.2026 (स्थिति : लंबित)",
        "(2) श्रीमान् का पत्रांक 1572, दिनांक 10.12.2026",
        "(3) श्रीमान् का पत्रांक 1576, दिनांक 11.12.2026",
        "(4) कार्यालय अधिशासी अभियंता नगर खण्ड उदयपुर क्रमांक 2, दिनांक 17.12.2026 "
        "(सुनवाई-नोटिस, दिनांक 18.12.2026)",
    ]:
        line(doc, f"  {ref}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)

    line(doc, "श्रीमान्,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=3, ls=14)
    jline(doc,
          "उपरोक्त संदर्भों के अनुक्रम में सविनय अभ्यावेदन निम्नानुसार है।", sa=3, ls=15)
    jline(doc,
          "सर्वप्रथम, संदर्भ (2) एवं (3) में श्रीमान् द्वारा इस प्रकरण में की गई त्वरित "
          "कार्यवाही एवं हस्तक्षेप के लिए प्रार्थिनी हृदय से आभार व्यक्त करती है। उसी "
          "हस्तक्षेप के परिणामस्वरूप दिनांक 18.12.2026 की सुनवाई आयोजित हो सकी। किंतु "
          "खेद के साथ सूचित करना है कि वह सुनवाई आरोपी के उक्त अवैध कृत्यों के कारण "
          "विधिक रूप से शून्यकरणीय हो गई।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "1.  18.12.2026 की सुनवाई में क्या हुआ")
    jline(doc, "सुनवाई में आरोपी श्री अनिल खीची, अधिशासी अभियंता, जिला खण्ड द्वितीय "
               "द्वारा निम्नलिखित तीन अवैध कृत्य किए गए —", sa=3, ls=15)
    for lbl, body in [
        ("(क) अनाहूत अधीनस्थों को सुनवाई में लाना : ",
         "आरोपी अपने पाँच अधीनस्थ कर्मचारियों — राहुल मीना (DA), दिलीप, मनोहर गमेती, "
         "सुरेन्द्र, शशि सेन — को लेकर सुनवाई-स्थल पर उपस्थित हुए। समिति ने इनमें से "
         "किसी को भी उपस्थित होने के लिए नहीं कहा था। यह POSH Act 2013 की प्रक्रिया "
         "एवं प्राकृतिक न्याय, दोनों का उल्लंघन है।"),
        ("(ख) समिति के समक्ष ही आरोप-प्रत्यारोप एवं दबाव : ",
         "आरोपी एवं उनके अधीनस्थों ने समिति की उपस्थिति में प्रार्थिनी से बहस की। "
         "सुनवाई-कक्ष दबाव-स्थल में बदल गया — ऐसा प्रतीत हुआ मानो कार्यवाही समिति नहीं, "
         "स्वयं आरोपी संचालित कर रहे हों।"),
        ("(ग) मोबाइल के माध्यम से शक्ति-प्रदर्शन : ",
         "आरोपी ने अपने मोबाइल से अपनी दो महिला अधीनस्थ कर्मचारियों को फ़ोन किया और "
         "मोबाइल समिति-अध्यक्षा को सौंप दिया। वे महिला कर्मचारी स्वयं आरोपी के प्रत्यक्ष "
         "नियंत्रण में हैं; उनकी प्रतिक्रिया पूर्वनिर्धारित थी। यह प्राकृतिक न्याय का मखौल है।"),
    ]:
        mixed(doc, [(lbl, True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    jline(doc, "उपरोक्त तीनों कृत्यों के सम्मिलित प्रभाव से —", sa=2, ls=15)
    for item in [
        "प्राकृतिक न्याय के सिद्धांत (Audi Alteram Partem) का उल्लंघन हुआ।",
        "POSH Act 2013, धारा 11 के अंतर्गत उचित प्रक्रिया का पालन नहीं हो सका।",
        "समिति-कार्यवाही शून्यकरणीय (Vitiated) हो गई।",
        "प्रार्थिनी को निष्पक्ष सुनवाई का मूल अधिकार नहीं मिला।",
    ]:
        line(doc, f"   • {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    divider(doc)

    section_heading(doc, "2.  मूल परिवाद की स्थिति एवं निरंतर उत्पीड़न")
    jline(doc,
          "सम्पर्क पोर्टल परिवाद 122607129678238 अभी तक पूर्णतः लंबित है; अपेक्षित "
          "निस्तारण तिथि 06.01.2027 है। प्रार्थिनी को कोई अनुतोष प्राप्त नहीं हुआ, "
          "जबकि आरोपी की प्रतिशोधात्मक कार्यवाही — कार्य-विभाजन आदेश (क्र. 1165, "
          "दिनांक 08.12.2026) — लागू है।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "3.  सादर अनुरोध")
    jline(doc, "श्रीमान् से विनम्र निवेदन है कि —", sa=3, ls=15)
    for i, body in enumerate([
        "दिनांक 18.12.2026 की सुनवाई-कार्यवाही को आरोपी के उक्त अवैध कृत्यों के आधार पर "
        "शून्य मानते हुए, शीघ्र पुनः सुनवाई (Re-hearing) आयोजित कराई जाए।",
        "पुनः सुनवाई में — (क) वीडियो रिकॉर्डिंग की व्यवस्था सुनिश्चित की जाए। "
        "(ख) आरोपी के किसी भी अधीनस्थ कर्मचारी को सुनवाई-स्थल पर प्रवेश की अनुमति न दी जाए। "
        "(ग) POSH Act 2013 एवं प्राकृतिक न्याय के सिद्धांतों का कड़ाई से पालन सुनिश्चित किया जाए।",
        "जाँच लंबित रहने तक आरोपी को प्रार्थिनी के कार्य एवं सेवा-शर्तों में किसी भी "
        "प्रकार का दबाव या परिवर्तन करने से तत्काल रोका जाए।",
        "कार्य-विभाजन आदेश क्रमांक 1165, दिनांक 08.12.2026 — जो परिवाद की सुनवाई से "
        "पूर्व ही प्रतिशोधस्वरूप जारी किया गया था — की क्रियान्विति पर रोक लगाई जाए।",
    ], 1):
        mixed(doc, [(f"{i}.  ", True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    section_heading(doc, "संलग्नक :")
    for i, ann in enumerate([
        "सम्पर्क पोर्टल परिवाद 122607129678238 की प्रति एवं प्रगति",
        "कार्य-विभाजन आदेश क्र. 1165, दिनांक 08.12.2026",
        "सुनवाई नोटिस क्रमांक 2, दिनांक 17.12.2026",
        "पूर्व प्रार्थना-पत्र दिनांक 11.12.2026 की प्रति",
    ], 1):
        line(doc, f"   {i}.  {ann}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)
    jline(doc,
          "प्रार्थिनी को पूर्ण विश्वास है कि श्रीमान् इस विषय में पुनः त्वरित हस्तक्षेप "
          "कर न्याय सुनिश्चित करेंगे।", sa=3, ls=15)

    closing_block(doc)
    P(doc, sa=2, ls=8)
    line(doc, "[ गोपनीय ]", bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, sa=0, ls=14)
    page_setup(doc)
    doc.save(out_path)
    print(f"  DOCX → {os.path.basename(out_path)}")


# ══════════════════════════════════════════════════════════════════════════
#  DOC 3 — अद्यतन समिति प्रार्थना-पत्र
# ══════════════════════════════════════════════════════════════════════════

def build_doc3(out_path):
    doc = Document()
    page_setup(doc)
    add_pn(doc)

    line(doc, "महिला उत्पीड़न समिति के समक्ष अद्यतन प्रार्थना-पत्र",
         bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=1, ls=16)
    line(doc, "(पुनः सुनवाई हेतु — 18.12.2026 की सुनवाई में अवैध आचरण सहित)",
         size=11, align=WD_ALIGN_PARAGRAPH.CENTER, sa=4, ls=14)
    divider(doc)
    P(doc, sa=2, ls=8)

    line(doc, "सेवा में,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "अध्यक्ष / सदस्यगण,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "महिला उत्पीड़न समिति,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "सा.नि.वि. नगर खण्ड, उदयपुर",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    line(doc, "प्रार्थी :", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "श्रीमती प्रेमलता जैन,", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "सा.नि.वि. जिला खण्ड द्वितीय, उदयपुर",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    mixed(doc, [("विषय : ", True, 12),
                ("श्री अनिल खीची, अधिशासी अभियंता, सा.नि.वि. जिला खण्ड द्वितीय, उदयपुर "
                 "के विरुद्ध — कार्यस्थल उत्पीड़न, अपमान, धमकी, प्रतिशोध एवं 18.12.2026 "
                 "की सुनवाई में अवैध आचरण — पुनः सुनवाई हेतु अद्यतन अभ्यावेदन।", False, 12)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4, ls=15)

    section_heading(doc, "संदर्भ :", sa=1)
    for ref in [
        "(1) परिवाद क्रमांक 122607129678238, दिनांक 07.12.2026 (स्थिति : लंबित, अपेक्षित निस्तारण 06.01.2027)",
        "(2) अधीक्षण अभियंता पत्रांक 1572, दिनांक 10.12.2026",
        "(3) पत्रांक 1576, दिनांक 11.12.2026",
        "(4) सुनवाई-नोटिस क्रमांक 2, दिनांक 17.12.2026",
    ]:
        line(doc, f"  {ref}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)

    line(doc, "माननीय समिति,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=3, ls=14)
    jline(doc,
          "यह प्रार्थना-पत्र दिनांक 18.12.2026 की सुनवाई के लिए पूर्व में प्रस्तुत "
          "अभ्यावेदन का पूर्ण प्रतिस्थापन है — क्योंकि उस सुनवाई में आरोपी के अवैध "
          "कृत्यों के कारण कार्यवाही विधिक रूप से शून्यकरणीय हो गई। पुनः सुनवाई हेतु "
          "यह अभ्यावेदन 18.12.2026 की सुनवाई में आरोपी के समस्त अवैध कृत्यों सहित "
          "प्रस्तुत किया जा रहा है।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "खण्ड एक : परिचय")
    jline(doc,
          "मैं श्रीमती प्रेमलता जैन, विधि-स्नातकोत्तर, 22 वर्षों के सरकारी सेवा-अनुभव "
          "वाली कार्मिक हूँ। सा.नि.वि. जिला खण्ड द्वितीय, उदयपुर के 25-कर्मचारी वाले "
          "कार्यालय में मैं एकमात्र महिला कर्मचारी हूँ।", sa=3, ls=15)
    jline(doc,
          "यह भी उल्लेखनीय है कि राजस्थान में सा.नि.वि. की कैबिनेट मंत्री एवं विभागीय "
          "मंत्री — दोनों महिला हैं। संसद ने महिला आरक्षण विधेयक पारित किया है। ऐसे "
          "प्रगतिशील परिवेश में इस विभाग की एकमात्र महिला कर्मचारी का सुनियोजित उत्पीड़न "
          "न केवल आश्चर्यजनक है, बल्कि राज्य की नीति के सर्वथा विपरीत है।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "खण्ड दो : घटनाक्रम (कालक्रम — पूर्ण एवं अद्यतन)")
    COL_W3 = [0.9, 2.5, 11.8]
    headers3 = ["क्र.", "दिनांक", "घटना"]
    tbl3 = doc.add_table(rows=1, cols=3)
    tbl3.style = 'Table Grid'
    set_table_borders(tbl3)
    for i, (cell, hw) in enumerate(zip(tbl3.rows[0].cells, COL_W3)):
        set_cell_width(cell, hw)
        shade_cell(cell)
        tbl_cell(cell, headers3[i], bold=True, size=10,
                 align=WD_ALIGN_PARAGRAPH.CENTER)

    rows3 = [
        ("1", "मई 2026",
         "कार्यभार ग्रहण। लिखित कार्य-विभाजन नहीं; FDR, BG जैसे महत्वपूर्ण कार्य दिए "
         "परंतु लिखित आदेश नहीं। तीन बार माँगा, नहीं मिला।"),
        ("2", "मई–नवम्बर 2026",
         "IFMS 3.0 पर पाँच माह में पाँच बार पासवर्ड बदलकर कार्य में सुनियोजित बाधा; "
         "बिल लंबित होने पर डाँट — बाधा और दबाव दोनों एक ही व्यक्ति से।"),
        ("3", "31.10.2026 एवं 02.11.2026",
         "बजट सॉफ्ट कॉपी देने से इंकार; व्हाट्सएप पर दबाव — एक ही साँस में \"ये मेरा काम "
         "है\" एवं \"बजट तो कैशियर ही तैयार करता है।\" अंततः 45 दिन देरी से जयपुर भेजा। "
         "(साक्ष्य: व्हाट्सएप प्रिंट सं. ङ)"),
        ("4", "07.12.2026",
         "कार्यस्थल पर अत्याचार एवं दुर्व्यवहार। सम्पर्क पोर्टल परिवाद 122607129678238 दर्ज।"),
        ("5", "08.12.2026",
         "शिकायत की सूचना कर्मचारियों में फैलाकर प्रार्थिनी को एकांत में बुलाया। "
         "धमकी — \"शिकायत करोगी तो सारा काम छीन लूँगा।\" "
         "उसी दिन प्रतिशोधात्मक कार्य-विभाजन आदेश क्र. 1165 जारी।"),
        ("6", "18.12.2026, 3:00 बजे",
         "★ नई घटना — सुनवाई-कक्ष में : समिति-सुनवाई में आरोपी अपने अनाहूत अधीनस्थ "
         "कर्मचारियों — राहुल मीना (DA), दिलीप, मनोहर गमेती, सुरेन्द्र, शशि सेन — को "
         "लेकर आए। समिति के समक्ष प्रार्थिनी से बहस; शक्ति-प्रदर्शन; अपने मोबाइल से "
         "महिला अधीनस्थों को कॉल कर समिति-अध्यक्षा को फोन सौंपा। "
         "प्राकृतिक न्याय का उल्लंघन; सुनवाई शून्यकरणीय।"),
        ("7", "18.12.2026 (सुनवाई, 3:00 बजे)",
         "(क) बैठक आरम्भ होते ही आरोपी ने असत्य कथन कहा — \"इनका पुराने कार्यालय का "
         "रिकॉर्ड खराब है।\" यह Pre-formed Bias का प्रमाण है। "
         "(ख) बिना किसी की अनुमति के महिला अधीनस्थों की कॉल रिकॉर्डिंग सुनवाई-कक्ष में "
         "सार्वजनिक रूप से चलाई — अनुच्छेद 21 (Right to Privacy) का गंभीर उल्लंघन।"),
    ]
    for rv in rows3:
        add_table_row(tbl3, COL_W3, rv)
    P(doc, sa=4, ls=8)
    divider(doc)

    section_heading(doc, "खण्ड तीन : आरोपी के आचरण का पैटर्न — संक्षेप")
    jline(doc, "आरोपी का आचरण यादृच्छिक नहीं, सुनियोजित है। इसके प्रमुख स्तंभ हैं —",
          sa=2, ls=15)
    for item in [
        "अलगाव (Isolation) : बैठकों एवं सूचना से काटकर रखना।",
        "हतोत्साहन : \"नहीं आता तो काम छोड़ दो\" कहकर हतोत्साहित करना।",
        "तकनीकी घेराबंदी : IFMS पासवर्ड/कॉन्फ़िगरेशन बदलकर कार्य में बाधा।",
        "बेगार : DA/EE के दायित्व प्रार्थिनी पर थोपना, फिर विफलता का दोष उसी पर।",
        "प्रतिशोध : शिकायत के तुरंत बाद धमकी और कार्य-विभाजन आदेश।",
        "शक्ति-प्रदर्शन : सुनवाई-कक्ष में अधीनस्थों की भीड़ लाना।",
    ]:
        line(doc, f"   • {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    jline(doc,
          "कार्यालय में जो चला, वह PWD मैनुअल के नियम नहीं थे — वह आरोपी का अपना तरीका था, "
          "जिसे कार्यालय के कर्मचारी भी जानते हैं।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "खण्ड चार : 18.12.2026 की सुनवाई क्यों शून्यकरणीय है")
    for lbl, body in [
        ("1.  Audi Alteram Partem : ",
         "एकपक्षीय दबाव एवं बहस में प्रार्थिनी की प्रभावी भागीदारी असंभव हो गई।"),
        ("2.  Nemo Judex in Causa Sua : ",
         "आरोपी ने अपने अधीनस्थों एवं अपने फोन से अपने पक्ष में साक्ष्य प्रस्तुत कर "
         "कार्यवाही को प्रभावित किया।"),
        ("3.  POSH Act 2013, धारा 11 : ",
         "जाँच की उचित प्रक्रिया का पालन नहीं हुआ।"),
    ]:
        mixed(doc, [(lbl, True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    section_heading(doc, "खण्ड पाँच : विधिक आधार")
    for item in [
        "POSH Act 2013, धारा 2(n) एवं धारा 11।",
        "Vishakha Guidelines (AIR 1997 SC 3011)।",
        "राजस्थान सरकारी सेवक आचरण नियम 1971, नियम 3 व 17।",
        "भारतीय न्याय संहिता 2023, धारा 351(2) (धमकी) एवं धारा 352 (अपमान)।",
    ]:
        line(doc, f"   {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    divider(doc)

    section_heading(doc, "खण्ड छह : प्रार्थना")
    jline(doc, "माननीय समिति से करबद्ध निवेदन है कि —", sa=3, ls=15)
    for i, body in enumerate([
        "18.12.2026 की सुनवाई-कार्यवाही को शून्य मानते हुए, वीडियो-रिकॉर्डिंग के साथ "
        "शीघ्र पुनः सुनवाई आयोजित की जाए; पुनः सुनवाई में आरोपी के किसी भी अधीनस्थ को "
        "प्रवेश न दिया जाए।",
        "18.12.2026 की सुनवाई में आरोपी द्वारा की गई झूठी आरोपबाजी एवं अनाधिकृत कॉल "
        "रिकॉर्डिंग को भी घटनाक्रम में सम्मिलित करते हुए संज्ञान लिया जाए।",
        "श्री अनिल खीची के विरुद्ध अनुशासनात्मक कार्यवाही की संस्तुति की जाए।",
        "कार्य-विभाजन आदेश क्र. 1165 (08.12.2026) की समीक्षा एवं निलंबन किया जाए।",
        "IFMS 3.0 पर बार-बार किए गए पासवर्ड/कॉन्फ़िगरेशन परिवर्तनों की तकनीकी जाँच "
        "कराई जाए।",
        "प्रार्थिनी को सुरक्षित, सम्मानजनक एवं निष्पक्ष कार्य-वातावरण तथा लिखित "
        "कार्य-विभाजन, पासवर्ड-अधिकार एवं नियमित बैठकों में भागीदारी सुनिश्चित की जाए।",
        "सम्पर्क पोर्टल की निस्तारण तिथि 06.01.2027 से पूर्व लिखित आदेश के साथ "
        "निस्तारण सुनिश्चित किया जाए।",
    ], 1):
        mixed(doc, [(f"{i}.  ", True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    section_heading(doc, "संलग्नक :")
    for lbl, desc in [
        ("क.", "परिवाद 122607129678238 की प्रति एवं प्रगति"),
        ("ख.", "पोर्टल प्रगति स्क्रीनशॉट (08–09.12.2026)"),
        ("ग.", "कार्य-विभाजन आदेश क्र. 1165, दिनांक 08.12.2026"),
        ("घ.", "सुनवाई नोटिस क्रमांक 2, दिनांक 17.12.2026"),
        ("ङ.", "व्हाट्सएप संदेशों का प्रिंट (31.10.2026 एवं 02.11.2026)"),
        ("च.", "हस्तलिखित टिप्पणियाँ (तिथिवार)"),
        ("छ.", "समाचार-पत्र कतरन (कार्यस्थल उत्पीड़न संदर्भ)"),
    ]:
        line(doc, f"   {lbl}  {desc}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)
    jline(doc,
          "घोषणा : उपरोक्त समस्त तथ्य मेरी जानकारी एवं विश्वास के अनुसार सत्य हैं।",
          sa=3, ls=15)

    closing_block(doc)
    page_setup(doc)
    doc.save(out_path)
    print(f"  DOCX → {os.path.basename(out_path)}")


# ══════════════════════════════════════════════════════════════════════════
#  DOC 4 — ACE दीपक पारीख प्रकरण प्रगति
# ══════════════════════════════════════════════════════════════════════════

def build_doc4(out_path):
    doc = Document()
    page_setup(doc)
    add_pn(doc)

    line(doc, "सेवा में — अतिरिक्त मुख्य अभियंता, सा.नि.वि. संभाग प्रथम, उदयपुर",
         bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=4, ls=16)
    divider(doc)
    P(doc, sa=2, ls=8)

    line(doc, "सेवा में,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    line(doc, "श्रीमान् अतिरिक्त मुख्य अभियंता,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "सार्वजनिक निर्माण विभाग, संभाग प्रथम,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14, li=0.8)
    line(doc, "गुलाब बाग, उदयपुर — 313001",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14, li=0.8)

    mixed(doc, [("विषय : ", True, 12),
                ("महिला कर्मचारी के विरुद्ध लिंग-आधारित भेदभाव, उत्पीड़न एवं मानसिक अत्याचार "
                 "की शिकायत — आपके क्रमांक फ.2(1)/से.1/स्था./26-27/डी—, क्रमांक 538, दिनांक "
                 "01.07.2026 के निर्देशों के अनुपालन की स्थिति एवं त्वरित कार्यवाही हेतु।",
                 False, 12)],
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4, ls=15)

    section_heading(doc, "संदर्भ :", sa=1)
    for ref in [
        "(1) श्रीमती प्रेमलता जैन का शिकायत-पत्र दिनांक 22.05.2026 (महिला अत्याचार निवारण "
        "/ शिकायत निवारण समिति, PWD उदयपुर को प्रेषित; बिंदु 1 से 8)",
        "(2) आपके कार्यालय क्रमांक 538, दिनांक 01.07.2026 — जिसके अंतर्गत अध्यक्षा, महिला "
        "अत्याचार निवारण समिति, सा.नि.वि. संभाग प्रथम उदयपुर (श्रीमती निशा व्यास, "
        "अधिशासी अभियंता नगर खण्ड) को संदर्भ (1) के बिंदु 1 से 8 की जाँच कर शीघ्र "
        "प्रतिवेदन प्रस्तुत करने का निर्देश दिया गया था।",
    ]:
        line(doc, f"  {ref}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    P(doc, sa=3, ls=8)

    line(doc, "श्रीमान्,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=3, ls=14)
    jline(doc,
          "उपरोक्त संदर्भों के अनुक्रम में सविनय अभ्यावेदन निम्नानुसार प्रस्तुत है।",
          sa=5, ls=15)
    divider(doc)

    section_heading(doc, "1.  प्रकरण की पृष्ठभूमि")
    jline(doc,
          "मैं श्रीमती प्रेमलता जैन, अतिरिक्त प्रशासनिक अधिकारी, सा.नि.वि. जिला खण्ड "
          "द्वितीय, उदयपुर, 22 वर्षों के सेवानुभव वाली कार्मिक हूँ।", sa=3, ls=15)
    jline(doc,
          "अपनी पूर्व पोस्टिंग के दौरान सा.नि.वि. विद्युत खण्ड, उदयपुर में कार्यपालक "
          "अभियंता श्री दीपक पारीख द्वारा मेरे साथ लगातार लिंग-आधारित भेदभाव, मानसिक "
          "उत्पीड़न एवं अत्याचार किया गया। उस प्रकरण के प्रमुख तथ्य निम्नानुसार हैं —",
          sa=3, ls=15)
    for item in [
        "पदोन्नति-पूर्व लगभग दो वर्ष विद्युत खण्ड में कार्य किया। प्रारंभिक छह माह तक "
        "जानबूझकर कोई कार्य नहीं सौंपा गया।",
        "लिखित शिकायत के बाद भी श्री दीपक पारीख ने कार्य-आवंटन में देरी की। "
        "उच्च अधिकारियों के बार-बार हस्तक्षेप से ही कार्य मिला।",
        "EMD/Security Refund एवं ऑडिटर के रूप में कार्य की सराहना अतिरिक्त मुख्य अभियंता "
        "(विद्युत) ने भी की। किंतु जब मैंने कार्यालयीन अनियमितताओं (फर्जी Hindrance "
        "रजिस्टर, बिना माप-जोख bill पास करना, Risk & Cost Tender न बुलाना आदि) को "
        "उजागर किया, तो मुझे जानबूझकर निशाना बनाया गया।",
        "श्री दीपक पारीख द्वारा बार-बार बदतमीज़ी एवं अपमान।",
        "प्रमोशन के पश्चात् भी श्री दीपक पारीख के हस्तक्षेप से मेरा आवेदन "
        "(दिनांक 21.05.2026) अनिश्चितकाल के लिए लंबित कराया गया।",
        "यह सब माननीया दीया कुमारी जी — महिला उप-मुख्यमंत्री एवं सा.नि.वि. मंत्री — "
        "के कार्यकाल में हुआ।",
    ]:
        line(doc, f"   • {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    divider(doc)

    section_heading(doc, "2.  आपके निर्देश एवं उनकी वर्तमान स्थिति")
    jline(doc,
          "आपके कार्यालय ने क्रमांक 538, दिनांक 01.07.2026 के पत्र द्वारा समिति-अध्यक्षा "
          "श्रीमती निशा व्यास को निर्देश दिया था —", sa=3, ls=15)
    jline(doc,
          "\"प्रार्थिया द्वारा की गई शिकायत पत्र में वर्णित बिन्दु संख्या 1 से 8 तक की "
          "जाँच कर अपनी रिपोर्ट अविलम्ब इस कार्यालय को प्रस्तुत करें।\"",
          sa=3, ls=15, li=0.8)
    jline(doc,
          "आज दिनांक 21.12.2026 को उस निर्देश को 173 दिन (लगभग छह माह) बीत चुके हैं। "
          "किंतु —", sa=3, ls=15)
    for item in [
        "जाँच-कार्यवाही आज तक प्रारंभ नहीं हुई।",
        "प्रार्थिनी को कोई नोटिस, सुनवाई-अवसर या सूचना नहीं दी गई।",
        "आपके कार्यालय को कोई प्रतिवेदन प्रस्तुत हुआ हो, ऐसी जानकारी प्रार्थिनी को नहीं है।",
        "प्रार्थिनी को कोई अनुतोष प्राप्त नहीं हुआ।",
    ]:
        line(doc, f"   ✗  {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    jline(doc,
          "POSH Act 2013, धारा 11 के अंतर्गत ICC को जाँच 90 दिन में पूर्ण करनी होती है। "
          "वह अवधि भी समाप्त हो चुकी है।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "3.  विशेष रूप से ध्यान देने योग्य — हितों का टकराव (Conflict of Interest)")
    jline(doc, "यह परम आश्चर्य एवं गहरी चिंता का विषय है —", sa=3, ls=15)
    for item in [
        "श्रीमती निशा व्यास, जिन्हें आपने संदर्भ (2) के तहत श्री दीपक पारीख प्रकरण की "
        "जाँच हेतु निर्देशित किया, उन्होंने छह माह में कोई जाँच नहीं की।",
        "वही श्रीमती निशा व्यास दिनांक 18.12.2026 को श्री अनिल खीची प्रकरण की "
        "सुनवाई-समिति की अध्यक्षा के रूप में उपस्थित रहीं।",
        "वह सुनवाई भी — श्री अनिल खीची के अवैध कृत्यों के कारण — विधिक रूप से "
        "शून्यकरणीय हो गई।",
    ]:
        line(doc, f"   • {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    jline(doc,
          "इस प्रकार प्रार्थिनी दोनों प्रकरणों में, वर्षों से, बिना किसी निष्पक्ष सुनवाई के "
          "न्याय की प्रतीक्षा में है। एक ही अधिकारी के हाथ में दोनों प्रकरण रहना हितों के "
          "टकराव का स्पष्ट उदाहरण है।", sa=3, ls=15)
    jline(doc,
          "यह स्थिति तब है जब सा.नि.वि. की कैबिनेट मंत्री एवं विभागीय मंत्री — दोनों "
          "महिला हैं, और संसद ने महिला आरक्षण विधेयक पारित किया है।", sa=5, ls=15)
    divider(doc)

    section_heading(doc, "4.  विधिक आधार")
    for item in [
        "POSH Act 2013, धारा 11 — 90 दिन में जाँच पूर्ण करने का उत्तरदायित्व।",
        "Vishakha Guidelines (AIR 1997 SC 3011) — नियोक्ता का दायित्व।",
        "राजस्थान सरकारी सेवक आचरण नियम 1971, नियम 3 व 17।",
        "Principles of Natural Justice — Conflict of Interest का सिद्धांत।",
    ]:
        line(doc, f"   • {item}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=2, ls=14)
    divider(doc)

    section_heading(doc, "5.  सादर अनुरोध")
    jline(doc, "श्रीमान् से विनम्र निवेदन है कि —", sa=3, ls=15)
    for i, body in enumerate([
        "क्रमांक 538, दिनांक 01.07.2026 के निर्देश के अंतर्गत जाँच की वर्तमान स्थिति से "
        "प्रार्थिनी को अवगत कराया जाए।",
        "समिति-अध्यक्षा श्रीमती निशा व्यास द्वारा छह माह में कोई कार्यवाही न किए जाने पर "
        "उनसे स्पष्टीकरण प्राप्त कर उचित अनुशासनात्मक कार्यवाही की जाए।",
        "श्री दीपक पारीख प्रकरण की जाँच किसी स्वतंत्र एवं निष्पक्ष समिति को स्थानांतरित "
        "कर शीघ्र पूर्ण कराई जाए।",
        "श्रीमती निशा व्यास — जो श्री दीपक पारीख प्रकरण की नामित जाँचकर्ता भी हैं और "
        "श्री अनिल खीची प्रकरण की समिति-अध्यक्षा भी — के इस Conflict of Interest पर "
        "संज्ञान लेते हुए उचित आदेश पारित किए जाएँ।",
        "प्रार्थिनी को कार्यस्थल पर सुरक्षित, सम्मानजनक एवं भेदभाव-रहित वातावरण "
        "सुनिश्चित किया जाए।",
    ], 1):
        mixed(doc, [(f"{i}.  ", True, 11), (body, False, 11)],
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)
    divider(doc)

    section_heading(doc, "संलग्नक :")
    for i, ann in enumerate([
        "शिकायत-पत्र दिनांक 22.05.2026 की प्रति",
        "आपके कार्यालय क्रमांक 538, दिनांक 01.07.2026 की प्रति",
        "सम्पर्क पोर्टल परिवाद 122607129678238 (07.12.2026) की प्रति एवं प्रगति",
        "18.12.2026 की सुनवाई-नोटिस एवं सुनवाई में हुए अवैध कृत्यों का विवरण",
    ], 1):
        line(doc, f"   {i}.  {ann}", align=WD_ALIGN_PARAGRAPH.LEFT, sa=1, ls=14)
    P(doc, sa=3, ls=8)
    jline(doc,
          "घोषणा : उपरोक्त समस्त तथ्य मेरी जानकारी एवं विश्वास के अनुसार सत्य हैं।",
          sa=3, ls=15)

    closing_block(doc)
    P(doc, sa=2, ls=8)
    line(doc, "प्रतिलिपि — स्वयं के अभिलेख हेतु।",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)
    page_setup(doc)
    doc.save(out_path)
    print(f"  DOCX → {os.path.basename(out_path)}")


# ══════════════════════════════════════════════════════════════════════════
#  PDF via MS Word  (win32com)
# ══════════════════════════════════════════════════════════════════════════

def docx_to_pdf(docx_path, pdf_path):
    try:
        import win32com.client
    except ImportError:
        print("  [!!] pywin32 not installed — PDF skipped")
        return False
    _tmp     = tempfile.mkdtemp()
    docx_tmp = os.path.join(_tmp, "tmp.docx")
    pdf_tmp  = os.path.join(_tmp, "tmp.pdf")
    shutil.copy2(docx_path, docx_tmp)
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        d = word.Documents.Open(docx_tmp)
        d.ExportAsFixedFormat(
            OutputFileName=pdf_tmp, ExportFormat=17,
            OpenAfterExport=False, OptimizeFor=0, Range=0,
            IncludeDocProps=True, KeepIRM=True, CreateBookmarks=0,
            DocStructureTags=True, BitmapMissingFonts=True, UseISO19005_1=False)
        d.Close(False)
        shutil.copy2(pdf_tmp, pdf_path)
        print(f"  PDF  → {os.path.basename(pdf_path)}  ({os.path.getsize(pdf_path):,} bytes)")
        return True
    except Exception as e:
        print(f"  [!!] PDF failed: {e}")
        return False
    finally:
        word.Quit()
        shutil.rmtree(_tmp, ignore_errors=True)


# ══════════════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════════════

DOCS = [
    ("DOC1_MAHILA_POLICE_STATION_211226",   build_doc1),
    ("DOC2_CONFIDENTIAL_SE_RECONVENE_211226", build_doc2),
    ("DOC3_UPDATED_COMMITTEE_REPRESENTATION_211226", build_doc3),
    ("DOC4_ACE_PROGRESS_DEEPAK_PAREEK_CASE_211226", build_doc4),
]

if __name__ == '__main__':
    for stem, builder in DOCS:
        docx = os.path.join(OUT_DIR, stem + '.docx')
        pdf  = os.path.join(OUT_DIR, stem + '.pdf')
        print(f"\n── {stem}")
        builder(docx)
        docx_to_pdf(docx, pdf)
    print("\nAll done.")
