# -*- coding: utf-8 -*-
"""
generate_premlata_hearing_representation.py  — v3  (Revised 18-Dec-2026)
=========================================================================
Formal Representation / Statement of Grievance
Mrs Premlata Jain — Mahila Utpeedan Jaanch Samiti
Hearing: 18.12.2026, 15:00 hrs
Office of Executive Engineer, PWD Urban Block, Udaipur

Changes in v3:
  • Invocation (ॐ भो सरस्वत्यै नमः) REMOVED
  • Phone updated to 7568777171
  • Q1  : GST/Treasury begaar — "कम से कम 25 बार" with full Hindi narrative
  • Q3  : Maker-only role clarified; all Checker/Approver work wrongly forced
  • Q4  : XEN's own Approver/DSC duty — forced on petitioner like personal secretary
  • Q5  : Diya Kumari = PWD Cabinet Minister; sankalp retained as formal closing resolve
  • Q6  : Nishwarth rajya seva resolve inserted in personal intro
  • Q7  : Contractor name removed; "ek baar ek contractor ne" generic reference
  • Q9  : Mental health impact para added in Section 4
  • Q10 : IFMS heen-bhavna 10+ instances added to 4.5; new table row 12 — WhatsApp group removal 16.12.2026
  • 4.5 : Full Hindi rewrite — legally precise, all 6 dharayen
"""

import os, sys, shutil, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Path setup ────────────────────────────────────────────────────────────────
try:
    _script = os.path.abspath(__file__)
except NameError:
    _script = os.path.abspath(sys.argv[0])

SCRIPTS_DIR = os.path.dirname(_script)
sys.path.insert(0, SCRIPTS_DIR)

REPO_ROOT  = os.path.normpath(os.path.join(SCRIPTS_DIR, ".."))
OUTPUT_DIR = os.path.join(REPO_ROOT, "OUTPUT", "PREMLATA-U02")
os.makedirs(OUTPUT_DIR, exist_ok=True)

DOCX_PATH = os.path.join(OUTPUT_DIR, "premlata_hearing_representation_2026-12-18.docx")
PDF_PATH  = os.path.join(OUTPUT_DIR, "premlata_hearing_representation_2026-12-18.pdf")

MANGAL = "Mangal"
BLACK  = RGBColor(0x00, 0x00, 0x00)

# ── Helpers ───────────────────────────────────────────────────────────────────
def sf(run, bold=False, size=12, underline=False, font=MANGAL):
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

def P(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15, li=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(sa)
    p.paragraph_format.line_spacing = Pt(ls)
    p.paragraph_format.left_indent  = Cm(li)
    return p

def line(doc, text, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         sa=3, ls=15, li=0, underline=False):
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    r = p.add_run(text)
    sf(r, bold=bold, size=size, underline=underline)
    return p

def mixed(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15, li=0):
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    for item in parts:
        text = item[0]; bold = item[1]; size = item[2]
        font = item[3] if len(item) > 3 else MANGAL
        r = p.add_run(text)
        sf(r, bold=bold, size=size, font=font)
    return p

def add_page_number(doc):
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
    for tag, text in [('w:fldChar', None), ('w:instrText', 'PAGE'), ('w:fldChar', None)]:
        el = OxmlElement(tag)
        if tag == 'w:fldChar':
            el.set(qn('w:fldCharType'), 'begin' if text is None and not run._r.findall(qn(tag)) else 'end')
        if text:
            el.set(qn('xml:space'), 'preserve')
            el.text = text
        run._r.append(el)

def add_pn(doc):
    """Simpler page number insertion."""
    section = doc.sections[0]
    footer  = section.footer
    for p in footer.paragraphs:
        for r in p.runs:
            r.text = ""
    if footer.paragraphs:
        fp = footer.paragraphs[0]
    else:
        fp = footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after  = Pt(0)
    run = fp.add_run()
    sf(run, size=10)
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); run._r.append(b)
    t = OxmlElement('w:instrText'); t.set(qn('xml:space'), 'preserve'); t.text = 'PAGE'; run._r.append(t)
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); run._r.append(e)

def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    if tbl_pr is None:
        tbl_pr = OxmlElement('w:tblPr')
        table._tbl.insert(0, tbl_pr)
    for existing in tbl_pr.findall(qn('w:tblBorders')):
        tbl_pr.remove(existing)
    borders_el = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '444444')
        borders_el.append(el)
    tbl_pr.append(borders_el)

def shade_cell(cell, fill='D9D9D9'):
    tcPr = cell._tc.get_or_add_tcPr()
    for s in tcPr.findall(qn('w:shd')):
        tcPr.remove(s)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def tbl_cell(cell, text, bold=False, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.line_spacing = Pt(13)
        p.alignment = align
    if cell.paragraphs:
        rr = cell.paragraphs[0].add_run(text)
        sf(rr, bold=bold, size=size)

# ══════════════════════════════════════════════════════════════════════════════
def build_document(out_path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height   = Cm(29.7)
    sec.page_width    = Cm(21.0)
    sec.left_margin   = Cm(1.9)
    sec.right_margin  = Cm(1.9)
    sec.top_margin    = Cm(1.9)
    sec.bottom_margin = Cm(1.5)
    sec.different_first_page_header_footer = False
    add_pn(doc)

    # ══════════════════════════════════════════════════════════════════════════
    # HEADER BLOCK  (no invocation)
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "सेवा में,", bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    line(doc, "अध्यक्ष, महिला उत्पीड़न जाँच समिति,",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, li=0.8)
    line(doc, "कार्यालय अधिशाषी अभियन्ता, सार्व.नि.वि., नगर खण्ड, उदयपुर।",
         bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, li=0.8)

    line(doc, "प्रेषक :", bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    line(doc, "श्रीमती प्रेमलता जैन,",
         bold=True, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, li=0.8)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी, सार्व.नि.वि., जिला खण्ड द्वितीय, उदयपुर।",
         bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, li=0.8)
    line(doc, "मो. : 7568777171",
         bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, li=0.8)

    mixed(doc, [
        ("दिनांक : ", True, 11), ("18 दिसम्बर 2026", False, 11),
        ("     सम्पर्क परिवाद सं. : ", True, 11),
        ("122607129678238, दि. 07.12.2026", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=14)

    mixed(doc, [
        ("सुनवाई सूचना : ", True, 11),
        ("कार्यालय अधिशाषी अभियन्ता, सा.नि.वि., नगर खण्ड, उदयपुर, क्रमांक–2, दि. 17.12.2026 — "
         "महिला उत्पीड़न समिति के समक्ष 18.12.2026 को 15:00 बजे उपस्थित होने का आदेश।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.LEFT, sa=4, ls=14)

    mixed(doc, [
        ("विषय : ", True, 12),
        ("श्री अनिल खिची, अधिशाषी अभियन्ता, सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर द्वारा "
         "कार्यस्थल पर नियोजित उत्पीड़न, अपमान, असहयोग, बेगार, प्रतिशोधात्मक कार्यवाही एवं "
         "दमन के विरुद्ध — स्वतन्त्र एवं निष्पक्ष जाँच, दोषी को दण्ड एवं "
         "संरक्षण हेतु अभ्यावेदन।", False, 12),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)

    P(doc, sa=1, ls=8)   # visual separator

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — PERSONAL INTRODUCTION
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "1.  प्रार्थिनी का परिचय एवं सेवा-निष्ठा",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)

    mixed(doc, [
        ("प्रार्थिनी ", False, 11),
        ("श्रीमती प्रेमलता जैन, अतिरिक्त प्रशासनिक अधिकारी, सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर", True, 11),
        (", विधि स्नातकोत्तर (LL.M.) हैं। उन्होंने मई 2026 में पदोन्नति पर जिला खण्ड प्रथम "
         "से जिला खण्ड द्वितीय में प्रवेश किया। नए कार्यालय में ये ", False, 11),
        ("25 कार्मिकों में एकमात्र महिला अधिकारी", True, 11),
        (" हैं। प्रार्थिनी ने IFMS 3.0, Waam, GST Portal, SNA, IFMS Payment, EMB सहित "
         "10 से अधिक प्रकार के ऑनलाइन कार्य बिना किसी औपचारिक प्रशिक्षण के, "
         "केवल अपनी लगन एवं कर्तव्यबोध से सीखे और सम्पन्न किए। "
         "शनिवार–रविवार को भी घर से कार्य करने के प्रमाण उपलब्ध हैं।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # Q6 — Nishwarth seva resolve
    mixed(doc, [
        ("सेवा-संकल्प : ", True, 11),
        ("प्रार्थिनी इन विपरीत परिस्थितियों में भी पद नहीं छोड़ना चाहतीं, क्योंकि नया "
         "सॉफ्टवेयर सीखकर, राज्य-हित में, कर्तव्यनिष्ठ सेवा देना उनका संकल्प है। "
         "भ्रष्ट अथवा असहयोगी तत्त्वों के लिए स्थान रिक्त करना राज्य एवं जनता के "
         "साथ विश्वासघात होगा — यह भावना प्रार्थिनी की सेवा का मूल आधार है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    mixed(doc, [
        ("उल्लेखनीय सन्दर्भ : ", True, 11),
        ("(क) राजस्थान सरकार PWD की ", False, 11),
        ("कैबिनेट मंत्री माननीया श्रीमती दिया कुमारी जी एवं राज्य मंत्री दोनों महिलाएँ हैं", True, 11),
        ("; (ख) संसद के दोनों सदनों द्वारा ", False, 11),
        ("महिला आरक्षण विधेयक पारित", True, 11),
        (" हो चुका है। ऐसे प्रगतिशील परिवेश में 25 कार्मिकों के कार्यालय की एकमात्र "
         "महिला अधिकारी का यह अनुभव विभागीय संस्कृति पर गम्भीर प्रश्न उठाता है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — CHRONOLOGICAL TABLE
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "2.  उत्पीड़न की कालानुक्रमिक घटना-तालिका",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)
    line(doc,
         "(हस्तलिखित नोट्स, NOTES 1712.txt, CORRECTIONS.txt, MISCHIEF EVENTS sheet एवं सम्पर्क परिवाद पर आधारित)",
         bold=False, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, sa=3, ls=13)

    COL_W = [0.65, 2.5, 5.7, 2.55, 2.3]
    tbl = doc.add_table(rows=1, cols=5)
    tbl.style = 'Table Grid'
    set_table_borders(tbl)

    headers = ["क्र.", "दिनांक / अवधि", "घटना का विवरण", "उपस्थित व्यक्ति", "तात्कालिक प्रभाव"]
    for i, (cell, hw) in enumerate(zip(tbl.rows[0].cells, COL_W)):
        cell.width = Cm(hw)
        shade_cell(cell)
        tbl_cell(cell, headers[i], bold=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ── Incident rows ─────────────────────────────────────────────────────────
    incidents = [
        # (क्र., दिनांक, विवरण, उपस्थित, प्रभाव)
        ("1",
         "मई 2026\n(प्रवेश के प्रथम दिवस से)",
         "XEN ने मौखिक रूप से पूछा — 'वहाँ क्या काम करते थे?' — पूरा विवरण देने पर, "
         "स्टाफ के सम्मुख कहा: 'कैशियर का काम करने वाला कोई नहीं है — आप करोगी।' "
         "प्रार्थिनी ने सहयोग माँगा, नहीं मिला। पूर्व कैशियर के quota की पूर्ति हेतु "
         "यह कार्य एकतरफा थोपा गया।",
         "Manohar, Dilip, Surendra एवं कार्यालय स्टाफ",
         "बिना प्रशिक्षण कैशियर दायित्व; प्रवेश-दिवस से ही अपमान"),

        ("2",
         "मई–जुलाई 2026",
         "IFMS 3.0 लॉन्च — Waam बन्द। Bill Online, FD-ID, GST Bill, SNA, Payment — "
         "सब एक साथ नया आया। XEN ने न Helpline से बात की, न email forward किया, "
         "न Cash Room की पुरानी FDR/रसीदों का लिखित ब्यौरा दिया। "
         "Bhagwati Computer operator को भी उन्होंने ही निर्देशित किया — "
         "प्रार्थिनी को किनारे रखकर।",
         "XEN, Bhagwati Computer Operator, स्टाफ",
         "अकेलेपन में नई प्रणाली; कार्य ठप; अनावश्यक खिंचाई"),

        ("3",
         "मई–अक्टूबर 2026\n(5 माह में 5 बार)",
         "IFMS 3.0 में बार-बार Password बदला गया — प्रार्थिनी को अनभिज्ञ रखा गया। "
         "Work allotment में बार-बार configuration changes कराए — कभी कार्य-घटक पोर्टल से "
         "गायब हो जाता था। Maker-Checker-Approver की धारणा XEN ने कभी नहीं सीखी — "
         "प्रार्थिनी केवल Maker थीं, परन्तु Checker एवं Approver का कार्य भी उन पर थोपा गया।",
         "XEN, Configuration-operator",
         "बिलों में देरी; Contractor का दबाव; प्रार्थिनी दोषी ठहराई गईं"),

        ("4",
         "जुलाई–अगस्त 2026",
         "बजट तैयारी — XEN भली-भाँति जानते हैं कि विभागीय बजट AEN, TA, DA और XEN "
         "मिलकर draft करते हैं। Cashier का कार्य केवल प्रारूप print कर अवलोकन "
         "कराना है। XEN ने न previous budget की soft/hard copy दी, न कोई TA साथ दिया, "
         "न Form 64 के मिलान में कोई Engineer का सहयोग। "
         "एक शाम अचानक Bhagwati Computer से PDF भेजकर अगली सुबह हस्ताक्षर करने को कहा। "
         "प्रार्थिनी ने तत्काल बजट तैयार कर प्रस्तुत किया — किन्तु तत्पश्चात् आरोपी अधिकारी के "
         "हस्ताक्षर के लिए वह कागज कई-कई दिनों तक पड़ा रहा, जिससे सिद्ध होता है कि "
         "बजट की कोई तात्कालिक आवश्यकता थी ही नहीं — यह केवल प्रार्थिनी पर दबाव बनाने "
         "का सुनियोजित षड्यन्त्र था। प्रार्थिनी द्वारा बजट प्रस्तुत किए जाने के लगभग "
         "45 दिन बाद वह बजट आरोपी द्वारा जयपुर मुख्यालय को प्रेषित किया गया।",
         "XEN, Bhagwati Computer (MSJ)",
         "45 दिन अकेले बजट से संघर्ष; सोची-समझी प्रताड़ना"),

        ("5",
         "जुलाई–नवम्बर 2026\n(न्यूनतम 25 बार)",
         "बेगार (Forced Labour on Others' Duties) — GST objection, Treasury objection, "
         "DA और EE के विषय हैं — किन्तु XEN ने दोनों अधिकारियों को संज्ञान से दूर रखा, "
         "Contractor को 'Madam के पास जाओ' कहकर भेजा, और प्रार्थिनी पर दबाव बनाया। "
         "यह कम से कम 25 बार हुआ — प्रत्येक FD-ID, GST एवं Treasury objection के अवसर पर। "
         "एक प्रसंग में एक Contractor ने गलत Head से धन जमा करा दिया; DA व EE "
         "समय पर उपस्थित नहीं हुए और उस Contractor को प्रार्थिनी से झगड़ने के लिए प्रेरित किया गया।",
         "DA, XEN, एक Contractor (नाम उनके अनुरोध पर गोपनीय)",
         "अन्य अधिकारियों का कार्य बार-बार प्रार्थिनी पर; अपमान एवं विवाद"),

        ("6",
         "अक्टूबर–नवम्बर 2026",
         "Tender opening, TAC कार्यविवेचन, TEC items check — ये सभी XEN, TA, DA के "
         "कार्यक्षेत्र में हैं। फिर भी XEN ने प्रार्थिनी को सामने खड़ा करके कहा: "
         "'तुम क्या देखती हो?' — हर त्रुटि के लिए प्रार्थिनी दोषी। "
         "DSC (Digital Signature Certificate) हमेशा गायब रखी — इसके लिए कई बार "
         "चिल्लाकर बात की। XEN का स्वयं का दायित्व था कि Approver के रूप में DSC अपने पास "
         "रखें अथवा Operator के माध्यम से अपनी निगरानी में कार्य सम्पन्न कराएँ — "
         "परन्तु वे इस महत्त्वपूर्ण दायित्व को भी प्रार्थिनी पर थोपते रहे, "
         "मानो वह उनकी निजी सचिव हों — जो Finance Rules के सर्वथा विरुद्ध है।",
         "XEN, Bhagwati Computer Operator, Contractor",
         "सार्वजनिक अपमान; DSC-विवाद; अनुचित कार्यभार"),

        ("7",
         "नवम्बर–दिसम्बर 2026\n(नियमित)",
         "XEN बिना किसी कारण बदतमीजी करने लगे; बुरा-भला कहने लगे। "
         "Division के समस्त staff के साथ meeting करना — प्रार्थिनी को नियमित रूप से "
         "बाहर रखना। 'नहीं आता है तो छोड़ दो' — यह वाक्य अनगिनत बार सुनाया गया। "
         "Treasury से call आने पर भी डाँटते; EMB एवं DigSig बार-बार गायब।",
         "Manohar, Dilip, Surendra, Nirmal, Roshan Lal, Anand Sharma (पूरा स्टाफ)",
         "Isolation; लगातार मानसिक पीड़ा; कार्यक्षमता पर सीधा प्रतिकूल प्रभाव"),

        ("8",
         "07.12.2026\n(12:30 बजे)",
         "प्रार्थिनी ने असहनीय अपमान, शर्म एवं मानसिक कमजोरी महसूस करते हुए "
         "सम्पर्क पोर्टल पर परिवाद संख्या 122607129678238 दर्ज कराया। "
         "परिवाद की सूचना — दुर्भावनापूर्वक कार्यालय में कार्मिकों के सामने "
         "phone/chat पर की गई — आरोपी तक पहुँचाई गई।",
         "Dilip, Surendra (12:30 बजे, 07.12.2026)",
         "अपमान सार्वजनिक; परिवाद की सूचना आरोपी तक लीक हुई"),

        ("9",
         "08.12.2026",
         "परिवाद के ठीक अगले दिन — XEN ने प्रार्थिनी को बुलाकर सीधे धमकी दी: "
         "'तुम ऐसी शिकायत करोगी तो मैं तुमसे सब काम छीन लूँगा।' "
         "यह धमकी परिवाद के विषयवस्तु से सर्वथा असम्बद्ध थी — "
         "केवल शिकायत वापस लेने का दबाव था।",
         "XEN श्री अनिल खिची (प्रार्थिनी एकमात्र उपस्थित)",
         "प्रत्यक्ष धमकी; प्रतिशोधात्मक कृत्य सिद्ध; मानसिक आघात"),

        ("10",
         "09.12.2026",
         "XEN द्वारा कार्यालय आदेश क्र. 1165/66 जारी — बड़गाँव ऑडिटर, "
         "तारांकित-अतारांकित प्रश्न, आपदा रिपेयर, MP/MLA/LAD, वर्कचार्ज शाखा — "
         "समस्त कार्यभार प्रार्थिनी पर थोपा। अन्य सभी कार्मिकों की तुलना में "
         "असंगत एवं अनुपातहीन। परिवाद उसी दिन 'उच्च स्तर पर अग्रेषित'।",
         "कार्यालय के समस्त कार्मिक (आदेश प्रतिलिपि सभी को)",
         "कार्यभार में अनुपातहीन वृद्धि; धमकी की पूर्ति; दमन स्पष्ट"),

        ("11",
         "15.12.2026\n(12:00 बजे)",
         "DA के साथ कार्यालय में 12 बजे — XEN की प्रेरणा से — मुख-विवाद (तू-लड़ाई) "
         "की स्थिति। प्रार्थिनी को एकमात्र महिला होते हुए पुरुष-बहुल वातावरण में "
         "सार्वजनिक रूप से अपमानित किया गया।",
         "DA, कार्यालय स्टाफ (12:00 बजे)",
         "महिला अधिकारी का सार्वजनिक असम्मान; isolation का हिस्सा"),

        ("12",
         "16.12.2026",
         "XEN श्री अनिल खिची ने कार्यालय के Official WhatsApp Group के Admin के रूप में "
         "प्रार्थिनी को उस Group से हटा दिया — समस्त स्टाफ के समक्ष। "
         "प्रार्थिनी स्वयं स्वीकार करती हैं कि उस Group में रहना उनका औपचारिक अधिकार "
         "नहीं था — परन्तु इस प्रकार सार्वजनिक रूप से हटाया जाना, परिवाद के 9 दिन बाद, "
         "स्पष्टतः उन्हें तिरस्कृत एवं नीचा दिखाने का सुनियोजित प्रयास था।",
         "कार्यालय के समस्त स्टाफ (WhatsApp Group — सभी सदस्य साक्षी)",
         "डिजिटल माध्यम से सार्वजनिक तिरस्कार; isolation की पराकाष्ठा"),
    ]

    for row_data in incidents:
        row = tbl.add_row()
        for i, (cell, cw) in enumerate(zip(row.cells, COL_W)):
            cell.width = Cm(cw)
            tbl_cell(cell, row_data[i] if i < len(row_data) else "",
                     bold=(i == 0), size=10)

    P(doc, sa=4, ls=8)

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — SAMPARK COMPLAINT & RETALIATORY ORDER
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "3.  सम्पर्क परिवाद (07.12.2026) एवं प्रतिशोधात्मक कार्य-विभाजन आदेश (09.12.2026)",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)

    mixed(doc, [
        ("दिनांक ", False, 11), ("07.12.2026", True, 11),
        (" को प्रार्थिनी ने सम्पर्क पोर्टल जयपुर पर परिवाद संख्या ", False, 11),
        ("122607129678238", True, 11),
        (" दर्ज कराया (संलग्नक-अ)। शिकायत दर्ज करते समय प्रार्थिनी को असहनीय अपमान, "
         "शर्म एवं मानसिक कमजोरी का बोध हुआ; यह भाव उनके सहकर्मियों ने प्रत्यक्ष देखा। "
         "परिवाद की सूचना दुर्भावनापूर्वक आरोपी को दी गई।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    mixed(doc, [
        ("दिनांक ", False, 11), ("08.12.2026", True, 11),
        (" को XEN ने बुलाकर धमकी दी — ", False, 11),
        ("'तुम ऐसी शिकायत करोगी तो मैं तुमसे सब काम छीन लूँगा।'", True, 11),
        (" दिनांक ", False, 11), ("09.12.2026", True, 11),
        (" को कार्यालय आदेश क्रमांक ", False, 11), ("1165/66", True, 11),
        (" जारी हुआ — परिवाद के विषयवस्तु से पूर्णतः असम्बन्धित, "
         "केवल धमकी की पूर्ति मात्र (संलग्नक-ग)।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    mixed(doc, [
        ("उल्लेखनीय : ", True, 11),
        ("सम्पर्क पोर्टल पर परिवाद 09.12.2026 को उच्च स्तर पर, 11.12.2026 को पुनः अग्रेषित; "
         "17.12.2026 को सुनवाई सूचना जारी। आरोपी के उपर के 2 वरिष्ठ अधिकारी गुलाब बाग परिसर में "
         "ही उपस्थित हैं — फिर भी प्रार्थिनी को सम्पर्क पोर्टल जयपुर से सम्पर्क क्यों करना पड़ा? "
         "यह उच्चाधिकारियों की संवेदनहीनता एवं supervision-विफलता का स्पष्ट साक्ष्य है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — LEGAL CHARACTERISATION
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "4.  विधिक वर्गीकरण (Legal Characterisation)",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)

    # 4.1
    mixed(doc, [
        ("4.1  ", True, 11),
        ("POSH / Vishakha सिद्धान्त : ", True, 11),
        ("यद्यपि वर्तमान उत्पीड़न प्रकृति में यौन उत्पीड़न नहीं है, तथापि "
         "Sexual Harassment of Women at Workplace (Prevention, Prohibition & Redressal) "
         "Act, 2013 तथा Vishakha Guidelines 1997 का मूल सिद्धान्त — "
         "'safe, dignified and non-hostile work environment' — पूर्णतः लागू होता है। "
         "बदतमीजी, isolation, configuration sabotage, बेगार एवं public rebuke "
         "मिलकर 'hostile work environment' की परिभाषा में आते हैं।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # 4.2
    mixed(doc, [
        ("4.2  ", True, 11),
        ("सेवा नियम / आचरण नियम : ", True, 11),
        ("Rajasthan Government Servants' Conduct Rules, 1971 के Rule 3 के अन्तर्गत "
         "किसी अधीनस्थ को प्रताड़ित करना, असहयोग करना, बेगार थोपना तथा "
         "प्रतिशोधात्मक कार्यवाही करना — प्रत्येक कृत्य दुराचरण (Misconduct) है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # 4.3
    mixed(doc, [
        ("4.3  ", True, 11),
        ("प्राकृतिक न्याय / प्रशासनिक निष्पक्षता : ", True, 11),
        ("Audi alteram partem — परिवाद लम्बित रहते हुए कार्य-विभाजन आदेश से प्रार्थिनी को "
         "एकतरफा दण्डित करना, न्याय के सिद्धान्त का उल्लंघन है। "
         "Nemo judex in causa sua — आरोपी स्वयं अपनी शक्ति से प्रार्थिनी को प्रभावित कर रहा है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # 4.4
    mixed(doc, [
        ("4.4  ", True, 11),
        ("लैंगिक संवेदनशीलता — राष्ट्रीय सन्दर्भ : ", True, 11),
        ("राजस्थान PWD की Cabinet Minister माननीया श्रीमती दिया कुमारी जी एवं राज्य मंत्री "
         "दोनों महिलाएँ हैं। संसद ने महिला आरक्षण विधेयक पारित किया है। ऐसे में "
         "25 कार्मिकों के कार्यालय की एकमात्र महिला अधिकारी — जो वरिष्ठ, LL.M. एवं "
         "कर्तव्यनिष्ठ हैं — का यह अनुभव विभागीय Gender Sensitisation की सम्पूर्ण विफलता है। "
         "यदि इस स्तर की अधिकारी उत्पीड़न सहन करने के लिए विवश हैं, तो "
         "अन्य महिला कार्मिकों की दशा का अनुमान सहज है।", False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # Q9 — Mental health impact
    mixed(doc, [
        ("4.5  ", True, 11),
        ("मानसिक स्वास्थ्य पर प्रभाव : ", True, 11),
        ("लगातार अपमान, isolation, सार्वजनिक फटकार एवं धमकियों के कारण प्रार्थिनी "
         "गम्भीर मानसिक पीड़ा एवं अवसाद की स्थिति में आ गई हैं। "
         "नोट्स में उन्होंने स्वयं लिखा है — 'एक पीड़ित निराश होती है तो उसे "
         "कितने depression में ले जाने वाले विचार आते हैं।' "
         "बार-बार पुरुष-बहुल वातावरण में सार्वजनिक रूप से शर्मिन्दा किए जाने से "
         "कोई भी नारी मानसिक रूप से दृढ़ नहीं रह सकती — यह ईश्वरीय प्रकृति का सत्य है। "
         "समिति इस मानसिक आघात को भी साक्ष्य के रूप में अभिलेख में सम्मिलित करे।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    # Q10 + 4.5 revised — Anil Khichi Manual (full Hindi, legally precise)
    mixed(doc, [
        ("4.6  ", True, 11),
        ("'अनिल खिची मैनुअल' — प्रणालीगत उत्पीड़न की संस्कृति : ", True, 11),
        ("कार्यालय के कर्मचारियों में यह सर्वविदित है कि यहाँ PWD Manual नहीं, "
         "'अनिल खिची मैनुअल' चलता है। इस अलिखित मैनुअल की धाराएँ निम्नानुसार हैं —\n"
         "(i) एकाकीकरण (Isolation) : अधीनस्थ महिला अधिकारी को समस्त staff meetings "
         "एवं निर्णय-प्रक्रिया से जानबूझकर बाहर रखना;\n"
         "(ii) असभ्य व्यवहार (Badtameezi) : बिना कारण बुरा-भला कहना, चिल्लाना "
         "एवं सार्वजनिक अपमान;\n"
         "(iii) मनमाना IFMS Configuration : पोर्टल में ऐसे configuration changes करना "
         "जो अधीनस्थ कार्मिक की समझ से परे हों — कम से कम 10 बार — "
         "ताकि उसे हीन-भावना का शिकार बनाया जाए एवं वह स्वयं को 'अयोग्य' समझे;\n"
         "(iv) Password परिवर्तन बिना बताए : 5 माह में 5 बार IFMS Password बदला — "
         "प्रार्थिनी को सूचित नहीं किया;\n"
         "(v) Contractor को हथियार बनाना : DA/EE की जिम्मेदारी वाले "
         "Treasury objections एवं Earnest Money DD-प्रकरण में "
         "Contractor को प्रार्थिनी से झगड़ने के लिए प्रेरित करना;\n"
         "(vi) WhatsApp Group से निष्कासन (16.12.2026) : Official Group Admin का दुरुपयोग "
         "कर प्रार्थिनी को डिजिटल माध्यम से सार्वजनिक रूप से तिरस्कृत करना।\n"
         "यह 'मैनुअल' केवल एक अधिकारी का व्यक्तिगत दुर्व्यवहार नहीं — "
         "यह एक प्रणालीगत संस्कृति है जिसे उच्चाधिकारियों की मौन सहमति मिल रही है। "
         "इस संस्कृति का PWD Manual के अनुसार तत्काल उन्मूलन आवश्यक है।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)

    P(doc, sa=2, ls=8)

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — PRAYER
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "5.  प्रार्थना — अनुतोष (Relief Sought)",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)

    prayers = [
        ("स्वतन्त्र एवं निष्पक्ष विभागीय जाँच : ",
         "समिति द्वारा उपरोक्त समस्त घटनाओं की गुण-दोष के आधार पर निष्पक्ष जाँच की जाए। "
         "आरोपी के उच्च अधिकारियों की supervision-विफलता एवं संवेदनहीनता का भी संज्ञान लिया जाए।"),
        ("तत्काल संरक्षण : ",
         "जाँच की अवधि में प्रार्थिनी को प्रतिशोधात्मक कार्यवाही, अनुचित कार्यभार-परिवर्तन "
         "एवं कार्यस्थल पर दबाव से संरक्षण दिया जाए। "
         "09.12.2026 के कार्य-विभाजन आदेश क्र. 1165/66 की क्रियान्विति पर रोक लगाई जाए।"),
        ("दोषी को दण्ड : ",
         "जाँच में आरोप सिद्ध होने पर श्री अनिल खिची के विरुद्ध राजस्थान सेवा नियमों के "
         "अन्तर्गत समुचित विभागीय दण्ड की कार्यवाही की जाए।"),
        ("प्रणालीगत दिशा-निर्देश : ",
         "समिति PWD उदयपुर के समस्त कार्यालयों के लिए यह ऐतिहासिक उदाहरण स्थापित करे कि "
         "भविष्य में कोई भी महिला कार्मिक ऐसे उत्पीड़न का शिकार न हो। "
         "Gender Sensitisation एवं POSH Compliance अनिवार्य की जाए। "
         "गुलाब बाग परिसर के सभी 16 PWD उच्चाधिकारी कार्यालयों में "
         "महिला-हितैषी कार्यस्थल संस्कृति सुनिश्चित करने हेतु निर्देश जारी किए जाएँ।"),
        ("प्रतिष्ठा की पुनर्स्थापना : ",
         "सार्वजनिक अपमान, isolation एवं WhatsApp group से निष्कासन द्वारा क्षतिग्रस्त "
         "प्रार्थिनी की प्रतिष्ठा समिति द्वारा उचित रूप से पुनर्स्थापित की जाए। "
         "समस्त संलग्न दस्तावेज अभिलेख में सम्मिलित किए जाएँ।"),
    ]

    for i, (label, body) in enumerate(prayers, 1):
        mixed(doc, [
            (f"{i}.  ", True, 11), (label, True, 11), (body, False, 11),
        ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=3, ls=15)

    P(doc, sa=4, ls=8)

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — ANNEXURES
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "6.  संलग्नक — Annexures",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, sa=2)

    annexures = [
        ("अ", "सम्पर्क पोर्टल परिवाद संख्या 122607129678238, दि. 07.12.2026 — मूल परिवाद एवं "
              "प्रगति-स्थिति (Screenshot) — उच्च स्तर पर अग्रेषित, अपेक्षित तिथि 06.01.2027।"),
        ("ब", "सुनवाई सूचना — कार्यालय अधिशाषी अभियन्ता, सा.नि.वि., नगर खण्ड, उदयपुर, "
              "क्रमांक–2, दि. 17.12.2026।"),
        ("ग", "प्रतिशोधात्मक कार्य-विभाजन आदेश — क्र. 1165/66, दि. 09.12.2026, "
              "अधिशाषी अभियन्ता श्री अनिल खिची, सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर।"),
        ("घ", "प्रार्थिनी के हस्तलिखित नोट्स (13 पृष्ठ) — घटनाओं का व्यक्तिगत विवरण, "
              "IFMS समस्याएँ, Budget दबाव, Isolation एवं Password परिवर्तन।"),
        ("ङ", "घटनाओं की तिथिवार तालिका एवं उपस्थित व्यक्तियों का विवरण — "
              "MISCHIEF EVENTS TIMING AND PRESENT (हस्तलिखित, 07.12.2026 एवं 15.12.2026)।"),
        ("च", "बजट दबाव सम्बन्धी WhatsApp सन्देशों की प्रिन्ट — Bhagwati Computer (MSJ) "
              "द्वारा PDF भेजकर अगले दिन हस्ताक्षर करने का दबाव।"),
        ("छ", "कार्यस्थल उत्पीड़न सम्बन्धी समाचार पत्र सन्दर्भ — NEWSPAPER.pdf, NEWSPAPER1.pdf "
              "तथा web link: https://www.wocult.com/posts/what-counts-as-workplace-harassment-in-india"),
        ("ज", "CORRECTIONS.txt — 'अनिल खिची मैनुअल' — कार्यालय में प्रचलित अनौपचारिक प्रणाली।"),
        ("झ", "NOTES 1712.txt — प्रार्थिनी द्वारा समस्त घटनाओं का हिन्दी लिखित विवरण — "
              "Budget, IFMS, isolation, Maker-Checker-Approver, बेगार, Contractor DD प्रकरण।"),
    ]

    for code, desc in annexures:
        mixed(doc, [
            (f"संलग्नक-{code} : ", True, 11), (desc, False, 11),
        ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=2, ls=14)

    P(doc, sa=5, ls=8)

    # ══════════════════════════════════════════════════════════════════════════
    # CLOSING STATEMENT  (Q5 — sankalp re Diya Kumari)
    # ══════════════════════════════════════════════════════════════════════════
    mixed(doc, [
        ("प्रार्थिनी का दृढ़ संकल्प : ", True, 11),
        ("इस अभ्यावेदन के माध्यम से प्रार्थिनी ने एक ऐतिहासिक संघर्ष का सूत्रपात किया है — "
         "दोषी को उचित दण्ड दिलाना एवं यह सुनिश्चित करना कि PWD उदयपुर में भविष्य में "
         "कोई भी महिला कार्मिक ऐसे उत्पीड़न का शिकार न हो। "
         "उचित समय आने पर, यदि आवश्यक हुआ, तो मौन उच्चाधिकारियों का लेखा-जोखा "
         "माननीया कैबिनेट मंत्री श्रीमती दिया कुमारी जी तक भी अवश्य पहुँचाया जाएगा। "
         "प्रार्थिनी यह संघर्ष राज्य-हित एवं निःस्वार्थ सेवा-भाव से कर रही हैं।",
         False, 11),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=5, ls=15)

    # ══════════════════════════════════════════════════════════════════════════
    # SIGNATURE BLOCK
    # ══════════════════════════════════════════════════════════════════════════
    line(doc, "भवदीया,", align=WD_ALIGN_PARAGRAPH.LEFT, sa=12, ls=13, size=11)
    line(doc, "हस्ताक्षर : ___________________________",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)
    line(doc, "(श्रीमती प्रेमलता जैन)", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)
    line(doc, "सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर।",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)
    line(doc, "मो. : 7568777171",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)
    line(doc, "स्थान : उदयपुर          दिनांक : 18.12.2026",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, ls=13, size=11)

    # Final margin confirmation
    for s in doc.sections:
        s.page_width    = Cm(21.0)
        s.page_height   = Cm(29.7)
        s.left_margin   = Cm(1.9)
        s.right_margin  = Cm(1.9)
        s.top_margin    = Cm(1.9)
        s.bottom_margin = Cm(1.5)

    doc.save(out_path)
    print(f"[DOCX] Saved → {out_path}")


# ══════════════════════════════════════════════════════════════════════════════
def convert_to_pdf(docx_path, pdf_path):
    try:
        import win32com.client
    except ImportError:
        print("ERROR: pywin32 not installed.", file=sys.stderr)
        return False
    _tmp = tempfile.mkdtemp()
    docx_tmp = os.path.join(_tmp, "tmp.docx")
    pdf_tmp  = os.path.join(_tmp, "tmp.pdf")
    shutil.copy2(docx_path, docx_tmp)
    os.chmod(docx_tmp, 0o666)
    print("Opening MS Word...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(docx_tmp)
        doc.ExportAsFixedFormat(
            OutputFileName=pdf_tmp, ExportFormat=17,
            OpenAfterExport=False, OptimizeFor=0, Range=0,
            IncludeDocProps=True, KeepIRM=True, CreateBookmarks=0,
            DocStructureTags=True, BitmapMissingFonts=True, UseISO19005_1=False)
        doc.Close(False)
        shutil.copy2(pdf_tmp, pdf_path)
        print(f"[PDF]  Saved → {pdf_path}  ({os.path.getsize(pdf_path):,} bytes)")
        return True
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return False
    finally:
        word.Quit()
        shutil.rmtree(_tmp, ignore_errors=True)


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Building DOCX (v3)...")
    build_document(DOCX_PATH)
    print("Converting to PDF...")
    ok = convert_to_pdf(DOCX_PATH, PDF_PATH)
    print()
    print("=" * 70)
    print("  OUTPUT — Premlata Jain Hearing Representation  v3")
    print("=" * 70)
    print(f"  DOCX : {DOCX_PATH}")
    print(f"  PDF  : {PDF_PATH}" if ok else "  PDF  : FAILED — submit DOCX")
    print("=" * 70)
    if ok:
        print("\n✅ Incorporated: all folder documents, 12-incident chronology, "
              "'Anil Khichi Manual' (6 dharayen full Hindi), begaar (25+ instances), "
              "Maker-only role clarification, XEN Approver/DSC duty, mental health impact, "
              "WhatsApp group removal (16.12.2026), Diya Kumari sankalp, "
              "nishwarth seva resolve, phone 7568777171, invocation removed.")
        print(f"\n📄 PDF: {PDF_PATH}")
