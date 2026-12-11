# -*- coding: utf-8 -*-
"""
generate_hitesh_bhandari_reply.py
==================================
Generates a formal legal notice reply (Word .docx) for:
  BL Lodha / Buildwell Constructions  vs  Hitesh Bhandari notice dated 30-11-2026

Output is written to:
  OUTPUT/BL-LODHA/SUB/hitesh-bhandari-notice/
    hitesh_bhandari_reply_YYYY-MM-DD.docx

Requirements:
    pip install python-docx

Run:
    python scripts/generate_hitesh_bhandari_reply.py
"""

# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
from datetime import datetime
from docx_standards import apply_standards

# ── Fonts & colours ──────────────────────────────────────────────────────────
MANGAL = "Mangal"
BLACK  = RGBColor(0x1A, 0x1A, 0x1A)
BLUE   = RGBColor(0x00, 0x35, 0x80)
RED    = RGBColor(0xCC, 0x00, 0x00)
GREY   = RGBColor(0x55, 0x55, 0x55)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BLUE = RGBColor(0xE8, 0xEE, 0xF8)

# ── Output folder ─────────────────────────────────────────────────────────────
try:
    _script = os.path.abspath(__file__)
except NameError:
    import sys
    _script = os.path.abspath(sys.argv[0])

REPO_ROOT  = os.path.normpath(os.path.join(os.path.dirname(_script), ".."))
OUTPUT_DIR = os.path.join(
    REPO_ROOT, "OUTPUT", "BL-LODHA", "SUB", "hitesh-bhandari-notice"
)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def set_font(run, bold=False, size=12, color=BLACK, font_name=MANGAL):
    run.font.name      = font_name
    run.font.size      = Pt(size)
    run.font.bold      = bold
    run.font.color.rgb = color
    rPr    = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:hint'),  'cs')
    rFonts.set(qn('w:cs'),    font_name)
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)
    rPr.insert(0, rFonts)


def shade_para(p, fill_hex):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  fill_hex)
    pPr.append(shd)


def add_para(doc, text="", bold=False, size=12, color=BLACK,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             space_before=0, space_after=8, line_spacing=22):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before  = Pt(space_before)
    p.paragraph_format.space_after   = Pt(space_after)
    p.paragraph_format.line_spacing  = Pt(line_spacing)
    r = p.add_run(text)
    set_font(r, bold=bold, size=size, color=color)
    return p


def add_mixed_para(doc, segments, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                   space_before=0, space_after=8, line_spacing=22):
    """
    segments: list of (text, bold, size, color)
    """
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.line_spacing = Pt(line_spacing)
    for text, bold, size, color in segments:
        r = p.add_run(text)
        set_font(r, bold=bold, size=size, color=color)
    return p


def add_divider(doc, color_hex='003580', thick=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    pPr  = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'),   'single')
    bot.set(qn('w:sz'),    '12' if thick else '4')
    bot.set(qn('w:space'), '1')
    bot.set(qn('w:color'), color_hex)
    pBdr.append(bot)
    pPr.append(pBdr)


def add_section_heading(doc, text, bg_hex='003580', fg=WHITE, size=13):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after  = Pt(6)
    shade_para(p, bg_hex)
    r = p.add_run("  " + text)
    set_font(r, bold=True, size=size, color=fg)
    return p


def add_sub_heading(doc, text, bg_hex='E8EEF8', fg=BLUE, size=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(4)
    shade_para(p, bg_hex)
    # left border
    pPr  = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'),   'single')
    left.set(qn('w:sz'),    '24')
    left.set(qn('w:space'), '6')
    left.set(qn('w:color'), '003580')
    pBdr.append(left)
    pPr.append(pBdr)
    r = p.add_run("  " + text)
    set_font(r, bold=True, size=size, color=fg)
    return p


# ── Document builder ──────────────────────────────────────────────────────────
def build_document(out_path):
    doc = Document()

    # Page setup — A4
    sec = doc.sections[0]
    sec.page_height   = Cm(29.7)
    sec.page_width    = Cm(21.0)
    sec.left_margin   = Cm(3.0)
    sec.right_margin  = Cm(2.5)
    sec.top_margin    = Cm(2.5)
    sec.bottom_margin = Cm(2.5)

    # ── TITLE BLOCK ───────────────────────────────────────────────────────────
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(2)
    shade_para(title, '003580')
    set_font(title.add_run("  विधिक नोटिस का जवाब  "),
             bold=True, size=16, color=WHITE)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_after = Pt(10)
    shade_para(sub, '003580')
    set_font(sub.add_run("बिल्डवेल कन्स्ट्रक्शन्स (श्री बी.एल. लोढ़ा)  —  नोटिस प्राप्तकर्ता की ओर से"),
             size=11, color=RGBColor(0xCC, 0xDD, 0xFF))

    add_divider(doc)

    # ── META TABLE ────────────────────────────────────────────────────────────
    meta_rows = [
        ("सेवा में",
         "श्री अमित माहेश्वरी, अधिवक्ता\n"
         "श्याम मनोहर एवं अमित माहेश्वरी, अधिवक्तागण, जोधपुर\n"
         "उनके मुवक्किल श्री हितेश भण्डारी की ओर से"),
        ("नोटिस दिनांक",        "30-11-2026"),
        ("नोटिस प्रेषक",
         "श्री हितेश भण्डारी, निदेशक (नोटिस प्रेषक की फर्म)"),
        ("नोटिस प्राप्तकर्ता",
         "श्री बी.एल. लोढ़ा, बिल्डवेल कन्स्ट्रक्शन्स\n"
         "फ्लैट नं. 503, प्लॉट 407-66, एच.एम. कैम्पस के सामने,\n"
         "नायक रोड, उदयपुर 313 001"),
        ("जवाब दिनांक",         datetime.now().strftime("%d-%m-%Y")),
        ("संदर्भ",
         "नोटिस प्रेषक द्वारा काल्पनिक सामग्री बकाया एवं प्रतिभूति जमानत का मनगढ़ंत दावा"),
    ]
    tbl = doc.add_table(rows=len(meta_rows), cols=2)
    tbl.style = 'Table Grid'
    col_widths = [Cm(5), Cm(11)]
    for i, (label, value) in enumerate(meta_rows):
        row  = tbl.rows[i]
        fill = 'F0F4FF' if i % 2 == 0 else 'FFFFFF'
        for ci, cell in enumerate(row.cells):
            tcPr = cell._tc.get_or_add_tcPr()
            shd  = OxmlElement('w:shd')
            shd.set(qn('w:val'),   'clear')
            shd.set(qn('w:color'), 'auto')
            shd.set(qn('w:fill'),  fill)
            tcPr.append(shd)
            tcW = OxmlElement('w:tcW')
            tcW.set(qn('w:w'),    str(int(col_widths[ci].pt * 20)))
            tcW.set(qn('w:type'), 'dxa')
            tcPr.append(tcW)
        lp = row.cells[0].paragraphs[0]
        lp.paragraph_format.space_after = Pt(3)
        set_font(lp.add_run(label), bold=True, size=11, color=BLUE)
        vp = row.cells[1].paragraphs[0]
        vp.paragraph_format.space_after = Pt(3)
        set_font(vp.add_run(value), size=11, color=BLACK)

    doc.add_paragraph()
    add_divider(doc)
    doc.add_paragraph()

    # ── PRELIMINARY STATEMENT ─────────────────────────────────────────────────
    add_section_heading(doc, "प्रारम्भिक कथन")

    add_para(doc,
        "उपरोक्त नोटिस की प्राप्ति स्वीकार की जाती है। नोटिस में उल्लिखित "
        "समस्त तथ्य, कथन एवं मांगें पूर्णतः असत्य, भ्रामक, मनगढ़ंत एवं "
        "विधिक दृष्टि से निराधार हैं। नोटिस प्राप्तकर्ता की ओर से नोटिस के "
        "प्रत्येक पैरे का बिन्दुवार उत्तर निम्नानुसार प्रस्तुत है:")

    add_divider(doc, thick=False)

    # ══════════════════════════════════════════════════════════════════════════
    # PARA 1
    # ══════════════════════════════════════════════════════════════════════════
    add_sub_heading(doc, "पैरा 1 का जवाब")

    add_para(doc,
        "नोटिस प्राप्तकर्ता नोटिस के पैरा 1 में किये गये समस्त कथनों का "
        "स्पष्टतः खण्डन करते हैं।")

    add_mixed_para(doc, [
        ("यह सत्य है कि नोटिस प्रेषक की फर्म एवं नोटिस प्राप्तकर्ता की फर्म "
         "के मध्य शियोनपुर/दरियान, छत्तीसगढ़ में कार्य हेतु एक ठेका अनुबंध "
         "निष्पादित हुआ था। ", False, 12, BLACK),
        ("परन्तु यह पूर्णतः असत्य एवं तथ्यात्मक रूप से गलत है कि उक्त "
         "ठेके का कार्य नोटिस प्राप्तकर्ता की फर्म द्वारा नहीं कराया गया।",
         True, 12, RED),
        (" वास्तविकता यह है कि नोटिस प्रेषक हितेश भण्डारी की फर्म ने "
         "स्वयं उक्त ठेके का कोई भी कार्य निष्पादित नहीं किया — केवल "
         "अनुबंध हस्ताक्षरित हुआ, ", False, 12, BLACK),
        ("कार्य पूर्णतः शून्य रहा।", True, 12, BLUE),
    ])

    add_mixed_para(doc, [
        ("नोटिस में रुपये 48,22,191/- की सामग्री आपूर्ति का जो दावा किया गया है, "
         "वह पूर्णतः मनगढ़ंत एवं असत्य है। ", False, 12, BLACK),
        ("नोटिस प्राप्तकर्ता की फर्म ने कभी भी नोटिस प्रेषक की फर्म को "
         "किसी भी सामग्री की आपूर्ति हेतु कोई क्रय-आदेश नहीं दिया — "
         "न कोई मौखिक आदेश, न कोई लिखित आदेश।",
         True, 12, RED),
    ])

    add_mixed_para(doc, [
        ("नोटिस में रुपये 26,00,000/- के भुगतान का उल्लेख किया गया है — "
         "यह राशि किसी भी सामग्री की खरीद से सम्बन्धित नहीं है। "
         "वास्तव में, नोटिस प्रेषक हितेश भण्डारी की फर्म ने ठेका अनुबंध "
         "के निष्पादन हेतु ", False, 12, BLACK),
        ("नोटिस प्राप्तकर्ता की फर्म के पास प्रतिभूति जमानत के रूप में "
         "रुपये 45,50,000/- चेक द्वारा जमा कराये थे।",
         True, 12, BLUE),
        (" उक्त रुपये 26,00,000/- उसी प्रतिभूति राशि का ",
         False, 12, BLACK),
        ("आंशिक वापसी भुगतान", True, 12, BLUE),
        (" है, जो नोटिस प्राप्तकर्ता की फर्म द्वारा नोटिस प्रेषक को वापस किया गया।",
         False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("अतः नोटिस में रुपये 20,22,191/- बकाया का जो दावा है, वह पूर्णतः असत्य "
         "एवं निराधार है। वास्तव में ", False, 12, BLACK),
        ("नोटिस प्राप्तकर्ता की फर्म के पास नोटिस प्रेषक की प्रतिभूति जमानत "
         "का शेष भाग रुपये 19,50,000/- (रुपये 45,50,000 घटाकर रुपये 26,00,000) अवशेष है",
         True, 12, BLUE),
        (", जो उचित समय पर वापस करने का प्रश्न उत्पन्न होता है — "
         "न कि कोई सामग्री बकाया।", False, 12, BLACK),
    ])

    add_para(doc,
        "18 प्रतिशत ब्याज एवं नोटिस खर्च का दावा पूर्णतः बेबुनियाद एवं अस्वीकार्य है।",
        bold=True, color=RED)

    add_divider(doc, thick=False)

    # ══════════════════════════════════════════════════════════════════════════
    # PARA 2
    # ══════════════════════════════════════════════════════════════════════════
    add_sub_heading(doc, "पैरा 2 का जवाब")

    add_para(doc,
        "नोटिस प्राप्तकर्ता नोटिस के पैरा 2 में किये गये समस्त कथनों का "
        "पूर्णतः खण्डन करते हैं।")

    add_mixed_para(doc, [
        ("नोटिस प्रेषक की फर्म द्वारा कोई भी सामग्री नोटिस प्राप्तकर्ता को "
         "कभी भी आपूर्ति नहीं की गई।", True, 12, RED),
        (" चूँकि कोई सामग्री आपूर्ति हुई ही नहीं, अतः किसी भी डिलीवरी की "
         "सही या गलत हालत, मात्रा या गुणवत्ता का प्रश्न ही उत्पन्न नहीं होता।",
         False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("नोटिस प्राप्तकर्ता की फर्म ने कभी भी नोटिस प्रेषक की फर्म को "
         "कोई क्रय-आदेश या सामग्री की मांग नहीं की।",
         True, 12, RED),
        (" कोई डिलीवरी चालान, कोई प्राप्ति रसीद, या कोई भी दस्तावेज "
         "नोटिस प्रेषक के पास उपलब्ध नहीं होगा जो यह सिद्ध करे कि "
         "नोटिस प्राप्तकर्ता ने कोई सामग्री प्राप्त की।",
         False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("नोटिस प्रेषक का यह कथन कि नोटिस प्राप्तकर्ता ने कभी कोई शिकायत "
         "नहीं की — यह तर्क ही आधारहीन है, क्योंकि ", False, 12, BLACK),
        ("जब कोई सामग्री प्राप्त ही नहीं हुई तो शिकायत का प्रश्न ही नहीं उठता।",
         True, 12, BLUE),
        (" नोटिस प्राप्तकर्ता की फर्म के पास कोई भी व्हाट्सएप, ईमेल, पत्र या "
         "अन्य संचार अभिलेख नहीं है जिसमें किसी सामग्री क्रय की चर्चा हो।",
         False, 12, BLACK),
    ])

    add_divider(doc, thick=False)

    # ══════════════════════════════════════════════════════════════════════════
    # PARA 3
    # ══════════════════════════════════════════════════════════════════════════
    add_sub_heading(doc, "पैरा 3 का जवाब")

    add_para(doc,
        "नोटिस प्राप्तकर्ता नोटिस के पैरा 3 में किये गये समस्त कथनों का "
        "पूर्णतः खण्डन करते हैं।")

    add_mixed_para(doc, [
        ("नोटिस प्रेषक का यह दावा कि उनके खातों में रुपये 20,22,191/- बकाया "
         "दर्शाया गया है — ", False, 12, BLACK),
        ("यह उनकी एकतरफा, स्वनिर्मित एवं काल्पनिक खाता प्रविष्टि है "
         "जिसका कोई वैधानिक आधार नहीं है।", True, 12, RED),
    ])

    add_mixed_para(doc, [
        ("नोटिस प्राप्तकर्ता की फर्म के पास भी विधिवत् खाता-बही उपलब्ध है", True, 12, BLUE),
        (", जिसमें नोटिस प्रेषक हितेश भण्डारी की फर्म के साथ समस्त "
         "लेन-देन का पूर्ण एवं सही विवरण दर्ज है। उक्त लेजर के अनुसार:",
         False, 12, BLACK),
    ])

    # Bullet points
    bullets = [
        ("नोटिस प्रेषक की फर्म ने नोटिस प्राप्तकर्ता की फर्म के पास "
         "प्रतिभूति जमानत के रूप में",
         " रुपये 45,50,000/- चेक द्वारा जमा कराये।"),
        ("उक्त जमानत राशि में से",
         " रुपये 26,00,000/- आंशिक रूप से वापस किये जा चुके हैं।"),
        ("शेष",
         " रुपये 19,50,000/- की प्रतिभूति जमानत राशि नोटिस प्राप्तकर्ता की "
         "फर्म के पास अवशेष है।"),
        ("",
         "कोई भी सामग्री क्रय-विक्रय लेनदेन नोटिस प्रेषक की फर्म के साथ नहीं हुआ।"),
    ]
    for norm_text, bold_text in bullets:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent  = Cm(1.0)
        p.paragraph_format.space_after  = Pt(4)
        p.paragraph_format.line_spacing = Pt(21)
        set_font(p.add_run("• " + norm_text), size=12, color=BLACK)
        set_font(p.add_run(bold_text), bold=True, size=12, color=BLUE)

    add_para(doc,
        "अतः नोटिस प्रेषक का प्रतिभूति जमानत को भी अलग से वसूल करने का "
        "दावा पूर्णतः मनगढ़ंत एवं अस्वीकार्य है।",
        bold=True, color=RED)

    add_divider(doc, thick=False)

    # ══════════════════════════════════════════════════════════════════════════
    # PARA 4
    # ══════════════════════════════════════════════════════════════════════════
    add_sub_heading(doc, "पैरा 4 का जवाब")

    add_para(doc,
        "नोटिस प्राप्तकर्ता नोटिस के पैरा 4 में किये गये समस्त कथनों का "
        "पूर्णतः खण्डन करते हैं।")

    add_mixed_para(doc, [
        ("नोटिस प्रेषक का यह कथन कि उनकी कम्पनी ने नोटिस प्राप्तकर्ता से "
         "सामग्री बकाया हेतु अनेक बार दूरभाष पर सम्पर्क किया — ", False, 12, BLACK),
        ("पूर्णतः असत्य एवं निराधार है।", True, 12, RED),
        (" नोटिस प्राप्तकर्ता ने कभी भी किसी सामग्री बकाया राशि को स्वीकार "
         "नहीं किया, न कभी 'कल-कल' कहकर टाला।", False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("नोटिस प्राप्तकर्ता ने कभी भी किसी सामग्री की खरीद के लिए कोई "
         "भी राशि देने का वचन नहीं दिया", True, 12, RED),
        (" — न लिखित में, न मौखिक रूप से, न किसी भी संचार माध्यम के जरिये।",
         False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("वास्तविकता यह है कि ", False, 12, BLACK),
        ("नोटिस प्राप्तकर्ता की फर्म स्वयं जमाकर्ता नहीं, "
         "बल्कि प्रतिभूति राशि की प्राप्तकर्ता है।",
         True, 12, BLUE),
        (" यह नोटिस प्रेषक की फर्म ही थी जिसने नोटिस प्राप्तकर्ता की फर्म "
         "के पास प्रतिभूति जमानत जमा की थी।", False, 12, BLACK),
    ])

    add_mixed_para(doc, [
        ("अतः रुपये 65,72,191/- की माँग, 18 प्रतिशत ब्याज की माँग तथा "
         "रुपये 51,000/- नोटिस खर्च की माँग — ", False, 12, BLACK),
        ("ये सभी पूर्णतः बेबुनियाद, असत्य एवं अस्वीकार्य हैं।",
         True, 12, RED),
    ])

    add_divider(doc)

    # ══════════════════════════════════════════════════════════════════════════
    # CONCLUSION
    # ══════════════════════════════════════════════════════════════════════════
    add_section_heading(doc, "समापन", bg_hex='CC0000')

    add_para(doc,
        "उपरोक्त तथ्यों के आलोक में यह स्पष्ट है कि नोटिस प्रेषक ने एक "
        "काल्पनिक सामग्री आपूर्ति का दावा गढ़कर वास्तविक प्रतिभूति जमानत "
        "के मामले को उलट-पुलट कर प्रस्तुत किया है। नोटिस में की गई कोई भी "
        "माँग विधिसम्मत नहीं है।")

    add_mixed_para(doc, [
        ("नोटिस प्राप्तकर्ता की फर्म के पास नोटिस प्रेषक की प्रतिभूति "
         "जमानत का शेष भाग ", False, 12, BLACK),
        ("रुपये 19,50,000/-", True, 12, BLUE),
        (" उपलब्ध है, जिसका निपटारा अनुबंध की शर्तों के अनुसार उचित "
         "समय पर किया जाएगा।", False, 12, BLACK),
    ])

    add_para(doc,
        "नोटिस प्रेषक को सचेत किया जाता है कि यदि उनके द्वारा इस प्रकार "
        "के असत्य एवं भ्रामक नोटिस जारी किये जाते रहे, तो नोटिस प्राप्तकर्ता "
        "की फर्म भी अपने समस्त विधिक अधिकारों का प्रयोग करने हेतु स्वतंत्र "
        "एवं अधिकारी है।",
        bold=True, color=BLACK)

    add_para(doc,
        "यह नोटिस जवाब नोटिस प्राप्तकर्ता की ओर से उनके विधिक सलाहकार "
        "के माध्यम से प्रेषित किया जाता है।",
        bold=True, color=BLUE)

    add_divider(doc)

    # ── SIGNATURE BLOCK ───────────────────────────────────────────────────────
    doc.add_paragraph()
    sig_tbl = doc.add_table(rows=3, cols=2)
    sig_tbl.style = 'Table Grid'
    sig_data = [
        [("नोटिस प्राप्तकर्ता:",  "श्री बी.एल. लोढ़ा, बिल्डवेल कन्स्ट्रक्शन्स"),
         ("दिनांक:",               datetime.now().strftime("%d-%m-%Y"))],
        [("अधिवक्ता का नाम:",      ""),
         ("पंजीकरण क्रमांक:",      "")],
        [("हस्ताक्षर:",             "_" * 25),
         ("स्थान:",                 "उदयपुर")],
    ]
    for row_idx, row_data in enumerate(sig_data):
        for col_idx, (label, value) in enumerate(row_data):
            cell = sig_tbl.rows[row_idx].cells[col_idx]
            cp   = cell.paragraphs[0]
            cp.paragraph_format.space_after = Pt(14)
            set_font(cp.add_run(label + "  "), bold=True, size=11, color=BLUE)
            set_font(cp.add_run(value),         size=11, color=BLACK)

    doc.add_paragraph()

    # ── FOOTER ────────────────────────────────────────────────────────────────
    foot = doc.add_paragraph()
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    foot.paragraph_format.space_before = Pt(12)
    shade_para(foot, 'F0F4FF')
    set_font(foot.add_run(
        "प्रारूप — अधिवक्ता के अवलोकन एवं अनुमोदन हेतु — प्रेषण से पूर्व समीक्षा आवश्यक"),
        size=9, color=GREY)

    apply_standards(doc)
    doc.save(out_path)
    print(f"[DOCX] Saved → {out_path}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    stamp    = datetime.now().strftime("%Y-%m-%d")
    filename = f"hitesh_bhandari_notice_reply_{stamp}.docx"
    out_path = os.path.join(OUTPUT_DIR, filename)
    build_document(out_path)
    print(f"\n✅ Done. File saved to:\n   {out_path}")
