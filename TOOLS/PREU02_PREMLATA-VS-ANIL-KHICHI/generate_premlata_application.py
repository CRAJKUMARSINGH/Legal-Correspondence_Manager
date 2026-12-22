# -*- coding: utf-8 -*-
"""
generate_premlata_application.py  —  v2
========================================
Plain black-and-white Hindi application.
No letterhead, no footer, no colour shading, zero extra vertical spacing.
A4 Portrait, Mangal font, tight line spacing.

Output: OUTPUT/PREMLATA-U02/premlata_application_YYYY-MM-DD.docx
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os, sys
from datetime import datetime
from docx_standards import apply_standards

MANGAL = "Mangal"
BLACK  = RGBColor(0x00, 0x00, 0x00)

try:
    _script = os.path.abspath(__file__)
except NameError:
    _script = os.path.abspath(sys.argv[0])

REPO_ROOT  = os.path.normpath(os.path.join(os.path.dirname(_script), ".."))
OUTPUT_DIR = os.path.join(REPO_ROOT, "OUTPUT", "PREMLATA-U02")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Core font setter ──────────────────────────────────────────────────────────
def sf(run, bold=False, size=12, underline=False):
    run.font.name      = MANGAL
    run.font.size      = Pt(size)
    run.font.bold      = bold
    run.font.color.rgb = BLACK
    run.font.underline = underline
    rPr    = run._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:hint'),  'cs')
    rFonts.set(qn('w:cs'),    MANGAL)
    rFonts.set(qn('w:ascii'), MANGAL)
    rFonts.set(qn('w:hAnsi'), MANGAL)
    rPr.insert(0, rFonts)

# ── Paragraph factory — ZERO space_before, minimal space_after ───────────────
def P(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=0, ls=22, li=0, fli=0):
    """Create a bare paragraph with tight spacing."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before       = Pt(0)
    p.paragraph_format.space_after        = Pt(sa)
    p.paragraph_format.line_spacing       = Pt(ls)
    p.paragraph_format.left_indent        = Cm(li)
    if fli:
        p.paragraph_format.first_line_indent = Cm(fli)
    return p

def line(doc, text, bold=False, size=12, align=WD_ALIGN_PARAGRAPH.LEFT,
         sa=0, ls=22, li=0, underline=False):
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    r = p.add_run(text)
    sf(r, bold=bold, size=size, underline=underline)
    return p

def mixed(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=0, ls=22, li=0):
    """parts = list of (text, bold, size)"""
    p = P(doc, align=align, sa=sa, ls=ls, li=li)
    for text, bold, size in parts:
        r = p.add_run(text)
        sf(r, bold=bold, size=size)
    return p



# ══════════════════════════════════════════════════════════════════════════════
def build_document(out_path):
    doc = Document()

    # A4 Portrait — standard margins
    sec = doc.sections[0]
    sec.page_height   = Cm(29.7)
    sec.page_width    = Cm(21.0)
    sec.left_margin   = Cm(3.0)
    sec.right_margin  = Cm(2.5)
    sec.top_margin    = Cm(2.5)
    sec.bottom_margin = Cm(2.0)

    # ── TO block ──────────────────────────────────────────────────────────────
    line(doc, "सेवा में,",           bold=False, sa=0)
    line(doc, "श्रीमान् अधीक्षण अभियन्ता,", bold=False, sa=0, li=1)
    line(doc, "सार्वजनिक निर्माण विभाग,",   bold=False, sa=0, li=1)
    line(doc, "नगर वृत, उदयपुर।",            bold=False, sa=6, li=1)

    # ── SUBJECT ───────────────────────────────────────────────────────────────
    mixed(doc, [
        ("विषय : ", True,  12),
        ("श्री अनिल खिची, अधिशाषी अभियन्ता, जिला खण्ड द्वितीय, उदयपुर के द्वारा "
         "महिला कार्मिक के प्रति कार्यस्थल पर हो रहे अत्याचार एवं दुर्व्यवहार "
         "तथा प्रतिशोधात्मक कार्य विभाजन आदेश के विरुद्ध सूचना एवं "
         "हस्तक्षेप अनुरोध बाबत।", False, 12),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4)

    # ── REFERENCES ────────────────────────────────────────────────────────────
    mixed(doc, [
        ("संदर्भ : ", True, 12),
    ], align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)

    mixed(doc, [
        ("(1)  ", True, 12),
        ("सम्पर्क पोर्टल परिवाद संख्या 122607129678238, दिनांक 07 दिसम्बर 2026 "
         "(वर्तमान स्थिति : लम्बित, अपेक्षित दिनांक 06-01-2027)।", False, 12),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=0, li=1)

    mixed(doc, [
        ("(2)  ", True, 12),
        ("कार्यालय आदेश क्रमांक 1165, दिनांक 09-12-2026, अधिशाषी अभियन्ता, "
         "सा.नि.वि., जिला खण्ड द्वितीय, उदयपुर द्वारा जारी कार्य विभाजन आदेश।",
         False, 12),
    ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=6, li=1)

    # ── OPENING LINE ──────────────────────────────────────────────────────────
    line(doc,
        "श्रीमान् को सविनय निवेदन है कि उपरोक्त विषय एवं संदर्भों के क्रम में "
        "तथ्यात्मक संक्षिप्त अभ्यावेदन निम्नानुसार प्रस्तुत है —",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=4, ls=22)

    # ── PARA 1 ────────────────────────────────────────────────────────────────
    line(doc, "1.  कार्यस्थल दुर्व्यवहार एवं सम्पर्क परिवाद —",
         bold=True, sa=0)

    mixed(doc, [
        ("दिनांक 07 दिसम्बर 2026 को आरोपी अधिकारी श्री अनिल खिची, अधिशाषी "
         "अभियन्ता, जिला खण्ड द्वितीय, उदयपुर द्वारा प्रार्थिनी के साथ "
         "कार्यस्थल पर अत्याचार एवं दुर्व्यवहार की घटना घटित हुई। "
         "प्रार्थिनी ने उक्त घटना की तत्काल शिकायत सम्पर्क पोर्टल पर "
         "परिवाद संख्या ", False, 12),
        ("122607129678238", True, 12),
        (" के माध्यम से दर्ज कराई, जो वर्तमान में ", False, 12),
        ("लम्बित", True, 12),
        (" है तथा उच्च स्तर पर कार्यवाही हेतु अग्रेषित है।", False, 12),
    ], sa=2)

    mixed(doc, [
        ("उक्त परिवाद के सम्बन्ध में प्रार्थिनी ", False, 12),
        ("विशाखा अधिनियम के अनुसरण में जयपुर की सक्षम समिति", True, 12),
        (" से जाँच कराने हेतु प्रयासरत है। परिवाद की सुनवाई एवं "
         "निस्तारण अभी शेष है।", False, 12),
    ], sa=4)

    # ── PARA 2 ────────────────────────────────────────────────────────────────
    line(doc, "2.  प्रतिशोधात्मक कार्य विभाजन आदेश —",
         bold=True, sa=0)

    mixed(doc, [
        ("संदर्भ (2) में उल्लिखित कार्यालय आदेश क्रमांक 1165, दिनांक "
         "09-12-2026 द्वारा आरोपी अधिकारी ने प्रार्थिनी के परिवाद की सुनवाई "
         "एवं निस्तारण होने से पूर्व ही कार्य विभाजन/आवंटन आदेश जारी कर "
         "प्रार्थिनी पर तत्काल पालना हेतु दबाव बनाया।", False, 12),
    ], sa=2)

    mixed(doc, [
        ("उक्त आदेश में प्रार्थिनी को आवंटित कार्य — ", False, 12),
        ("बड़गाँव ऑडिटर / तारांकित-अतारांकित प्रश्नों का निस्तारण / "
         "आपदा रिपेयर / एम.पी./एम.एल.ए./एल.ए.डी. / वर्कचार्ज शाखा "
         "से सम्बन्धित समस्त कार्य", True, 12),
        (" — प्रार्थिनी की वरिष्ठता, दक्षता एवं विगत 22 वर्षों के "
         "कार्यानुभव की पूर्णतः अनदेखी करते हुए, अन्य कार्मिकों की "
         "तुलना में असंगत एवं अनुपातहीन रूप से अधिक कार्यभार "
         "आवंटित किया गया है।", False, 12),
    ], sa=2)

    mixed(doc, [
        ("प्रार्थिनी का सुविचारित अभिकथन है कि यह कार्य विभाजन आदेश "
         "कार्यालय की कार्यकुशलता बढ़ाने हेतु नहीं, अपितु प्रार्थिनी को "
         "हतोत्साहित करने, नीचा दिखाने एवं शिकायत के विरुद्ध ", False, 12),
        ("प्रतिशोधात्मक दमन", True, 12),
        (" के उद्देश्य से जारी किया गया है। यह दावा प्रार्थिनी "
         "अपने विगत 22 वर्षों के कार्यानुभव एवं जिला खण्ड द्वितीय "
         "के विभिन्न घटकों के कार्यभार के तुलनात्मक विश्लेषण के "
         "आधार पर कर रही है।", False, 12),
    ], sa=4)

    # ── PARA 3 ────────────────────────────────────────────────────────────────
    line(doc, "3.  परिवाद की वर्तमान स्थिति —",
         bold=True, sa=0)

    mixed(doc, [
        ("सम्पर्क पोर्टल के अनुसार दिनांक 09-12-2026 को परिवाद को "
         "उच्च स्तर पर कार्यवाही हेतु अग्रेषित किया गया है। "
         "परिवाद की सुनवाई की अपेक्षित तिथि ", False, 12),
        ("06-01-2027", True, 12),
        (" है। परिवाद अभी ", False, 12),
        ("पूर्णतः लम्बित", True, 12),
        (" है तथा प्रार्थिनी को कोई अनुतोष प्राप्त नहीं हुआ है।",
         False, 12),
    ], sa=4)

    # ── PRAYER ────────────────────────────────────────────────────────────────
    line(doc, "अतः श्रीमान् से सविनय एवं सादर अनुरोध है कि —",
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=2)

    prayers = [
        ("प्रार्थिनी के सम्पर्क परिवाद की सक्षम समिति द्वारा सुनवाई एवं "
         "निस्तारण होने तक संदर्भ (2) के कार्य विभाजन/आवंटन आदेश क्रमांक "
         "1165 दिनांक 09-12-2026 की क्रियान्विति पर तत्काल रोक लगाई जाए।"),
        ("आरोपी अधिकारी श्री अनिल खिची को प्रार्थिनी के विरुद्ध किसी भी "
         "प्रकार की मनमानी, दबाव एवं प्रतिशोधात्मक कार्यवाही करने से "
         "तत्काल प्रभाव से रोका जाए।"),
        ("प्रार्थिनी को कार्यस्थल पर सुरक्षित, सम्मानजनक एवं निष्पक्ष "
         "कार्य वातावरण सुनिश्चित किया जाए।"),
        ("विशाखा अधिनियम के अनुसार प्रार्थिनी की शिकायत की शीघ्र एवं "
         "निष्पक्ष सुनवाई सुनिश्चित कराई जाए।"),
    ]
    for i, text in enumerate(prayers, 1):
        mixed(doc, [
            (f"{i}.  ", True,  12),
            (text,      False, 12),
        ], align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=2, li=0)

    # ── CLOSING ───────────────────────────────────────────────────────────────
    line(doc,
        "प्रार्थिनी को पूर्ण विश्वास है कि श्रीमान् इस विषय में त्वरित "
        "हस्तक्षेप कर न्याय सुनिश्चित करेंगे।",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY, sa=6)

    line(doc, "भवदीया,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=18)

    line(doc, "(श्रीमती प्रेमलता जैन)",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    line(doc, "अतिरिक्त प्रशासनिक अधिकारी,",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    line(doc, "जिला खण्ड द्वितीय, सा.नि.वि., उदयपुर।",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    line(doc, f"दिनांक : {datetime.now().strftime('%d-%m-%Y')}",
         align=WD_ALIGN_PARAGRAPH.LEFT, sa=10)

    # ── ANNEXURE — left-aligned, vertical serial ──────────────────────────────
    line(doc, "संलग्नक :",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, sa=0, size=12)
    mixed(doc, [
        ("1.  ", True,  12),
        ("सम्पर्क पोर्टल परिवाद संख्या 122607129678238 की प्रति एवं प्रगति विवरण।",
         False, 12),
    ], align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)
    mixed(doc, [
        ("2.  ", True,  12),
        ("कार्यालय आदेश क्रमांक 1165, दिनांक 09-12-2026 की प्रति।",
         False, 12),
    ], align=WD_ALIGN_PARAGRAPH.LEFT, sa=0)

    apply_standards(doc)
    doc.save(out_path)
    print(f"[DOCX] Saved → {out_path}")


if __name__ == "__main__":
    stamp    = datetime.now().strftime("%Y-%m-%d")
    filename = f"premlata_application_{stamp}.docx"
    out_path = os.path.join(OUTPUT_DIR, filename)
    build_document(out_path)
    print(f"\n✅ DOCX done:\n   {out_path}")
