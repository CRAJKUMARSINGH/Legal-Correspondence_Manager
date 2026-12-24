"""
gen_manju_letter.py  —  MANJU_BAGHMAR_LETTER.docx + .pdf
══════════════════════════════════════════════════════════
STANDING ORDERS (mandatory, uniform, never override):
  • Output: DOCX + PDF only — NO HTML
  • Page   : A4 portrait
  • Margins: 20 mm all sides
  • Font   : Mangal 12 pt
  • Line   : 15 pt exact
  • Paras  : JUSTIFIED
  • Header : NONE
  • Footer : page number centred
  • Sender : RIGHT-ALIGNED at top (always)
  • Colour : black on white only

Corrections applied 24/12/2026 (11 items):
  1. अधीशाषी → अधिशाषी (every occurrence)
  2. नु॰ नगर वृत → नगर वृत
  3. जे॰एन॰ खण्ड → Electric खण्ड
  4. बेईमानी → शिथिलता और उदासीनता
  5. स्वयं को समिति ने नहीं बुलाया था → स्टाफ को समिति ने नहीं बुलाया था
  6. समिति प्रीमति मिश्रा व्यास... → महिला अत्याचार निवारण समिति
  7. धकेले जाने → धक्के खाने
  8. आरोपित → आरोपी
  9. सक्षम एवं सक्रिय → संभाग स्तरीय
 10. इन महिला कार्मिकों → हम महिला कार्मिकों
 11. Date: 24/12/2026
"""

import os, sys, subprocess

# ── Output dirs ───────────────────────────────────────────────────────────────
OUT_E = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\MANJU BAGHMAR"
OUT_DIRS = [OUT_E]
_G = r"G:\Legal-Correspondence_Manager\OUTPUT\MANJU-BAGHMAR"
if os.path.exists("G:\\"):
    os.makedirs(_G, exist_ok=True)
    OUT_DIRS.append(_G)
os.makedirs(OUT_E, exist_ok=True)

# ── python-docx ───────────────────────────────────────────────────────────────
try:
    from docx import Document
    from docx.shared import Inches, Pt, Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document
    from docx.shared import Inches, Pt, Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

# ── Constants (standing orders) ───────────────────────────────────────────────
FONT     = "Mangal"
A4_W     = Mm(210);  A4_H  = Mm(297)
MAR      = Mm(20)                      # 20 mm all sides
LINE_B   = 300                         # 15 pt exact (body / justified)
LINE_R   = 280                         # 14 pt (ref / address lines)
ADDR_IND = Mm(8)                       # addressee indent
JUST     = WD_ALIGN_PARAGRAPH.JUSTIFY
RIGHT    = WD_ALIGN_PARAGRAPH.RIGHT
LEFT     = WD_ALIGN_PARAGRAPH.LEFT

# ── Low-level font/spacing helpers ────────────────────────────────────────────
def _rfonts(rPr, name):
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii","w:hAnsi","w:cs","w:eastAsia"):
        rf.set(qn(a), name)
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rPr.insert(0, rf)

def _sz(rPr, pt):
    v = str(int(pt * 2))
    for tag in ("w:sz","w:szCs"):
        el = OxmlElement(tag); el.set(qn("w:val"), v)
        for old in rPr.findall(qn(tag)): rPr.remove(old)
        rPr.append(el)

def sfont(run, pt=12, bold=False):
    run.font.name = FONT; run.font.bold = bold
    rPr = run._r.get_or_add_rPr()
    _rfonts(rPr, FONT); _sz(rPr, pt)

def sspacing(para, line=LINE_B, before=0, after=3):
    pPr = para._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:spacing")): pPr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"),     str(line))
    sp.set(qn("w:lineRule"), "exact")
    sp.set(qn("w:before"),   str(int(before * 20)))
    sp.set(qn("w:after"),    str(int(after  * 20)))
    pPr.append(sp)

def set_doc_defaults(doc):
    se = doc.styles.element
    dd = se.find(qn("w:docDefaults"))
    if dd is None: dd = OxmlElement("w:docDefaults"); se.insert(0, dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None: rpd = OxmlElement("w:rPrDefault"); dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None: rpr = OxmlElement("w:rPr"); rpd.append(rpr)
    _rfonts(rpr, FONT); _sz(rpr, 12)

def add_footer_pagenum(doc):
    """Centred page number in footer — no header."""
    sec = doc.sections[0]
    # Blank header (no content)
    sec.header.is_linked_to_previous = False
    for para in sec.header.paragraphs: para.text = ""
    # Footer: centred PAGE field
    ft = sec.footer
    ft.is_linked_to_previous = False
    fp = ft.paragraphs[0] if ft.paragraphs else ft.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; fp.clear()
    run = fp.add_run(); sfont(run, pt=10)
    for tag, txt in [("begin",None),(None," PAGE "),("end",None)]:
        if tag:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve"); it.text = txt
            run._r.append(it)

# ── Paragraph builders ────────────────────────────────────────────────────────
def ap(doc, text, align=JUST, bold=False, pt=12,
       ind=None, after=3, line=LINE_B):
    """Single-run paragraph."""
    para = doc.add_paragraph()
    para.alignment = align
    sspacing(para, line=line, after=after)
    if ind: para.paragraph_format.left_indent = ind
    r = para.add_run(text); sfont(r, pt=pt, bold=bold)
    return para

def ap2(doc, runs, align=JUST, ind=None, after=3, line=LINE_B):
    """Multi-run paragraph: runs = [(text, bold), ...]"""
    para = doc.add_paragraph()
    para.alignment = align
    sspacing(para, line=line, after=after)
    if ind: para.paragraph_format.left_indent = ind
    for text, bold in runs:
        r = para.add_run(text); sfont(r, pt=12, bold=bold)
    return para

def no_borders(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB  = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b = OxmlElement(f"w:{side}"); b.set(qn("w:val"), "none")
                tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")): tcPr.remove(old)
            tcPr.append(tcB)

# ══════════════════════════════════════════════════════════════════════════════
# BUILD DOCUMENT
# ══════════════════════════════════════════════════════════════════════════════
doc = Document()
sec = doc.sections[0]
sec.page_width    = A4_W;  sec.page_height   = A4_H
sec.top_margin    = MAR;   sec.bottom_margin = MAR
sec.left_margin   = MAR;   sec.right_margin  = MAR

set_doc_defaults(doc)
add_footer_pagenum(doc)

# ── SENDER — right-aligned, top of page (standing order) ─────────────────────
ap(doc, "प्रेषक: श्रीमती प्रेमलता जैन",       align=RIGHT, after=0, line=LINE_R)
ap(doc, "अतिरिक्त सहायक प्रशासनिक अधिकारी", align=RIGHT, after=0, line=LINE_R)
ap(doc, "P.W.D. ज़ोन-II, उदयपुर",             align=RIGHT, after=10, line=LINE_R)

# ── ADDRESSEE ─────────────────────────────────────────────────────────────────
ap(doc, "सेवा में,",                                             align=LEFT, after=0, line=LINE_R)
ap(doc, "माननीय डॉ॰ मंजू बाघमार",             align=LEFT, ind=ADDR_IND, after=0, line=LINE_R)
ap(doc, "राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),", align=LEFT, ind=ADDR_IND, after=0, line=LINE_R)
ap(doc, "महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,", align=LEFT, ind=ADDR_IND, after=0, line=LINE_R)
ap(doc, "राजस्थान सरकार, जयपुर।",             align=LEFT, ind=ADDR_IND, after=10, line=LINE_R)

# ── SUBJECT ───────────────────────────────────────────────────────────────────
ap2(doc, [
    ("विषय:- ", True),
    ("प्रार्थी के विरुद्ध अधिशाषी अभियन्ता श्री अनिल खींची द्वारा "
     "दुर्व्यवहार की सम्यक् जाँच में विलम्ब — हस्तक्षेप बाबत।", False),
], after=6)

# ── REFERENCES ────────────────────────────────────────────────────────────────
ap2(doc, [
    ("संदर्भ: ", True),
    ("(1) प्रार्थिनी का दुर्व्यवहार से सम्बन्धित प्रस्तुत सम्पर्क-आवेदन "
     "दिनांक 07/12/2026 एवं", False),
], align=LEFT, after=0, line=LINE_R)

ap(doc, "          (2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।",
   align=LEFT, after=0, line=LINE_R)

ap(doc, "          (3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में "
        "अधिशाषी अभियन्ता नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।",
   align=LEFT, after=10, line=LINE_R)

# ── SALUTATION ────────────────────────────────────────────────────────────────
ap(doc, "महोदया,", align=LEFT, after=4)
ap(doc, "संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —",
   align=LEFT, after=6)

# ── BODY PARAGRAPHS (justified) ───────────────────────────────────────────────
body = [
    ("1.",
     "दिनांक 07/12/2026 को मेरे अधिशाषी अभियन्ता अनिल खींची द्वारा "
     "अपने कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग "
     "अधिकारी उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना "
     "(जो कि Electric खण्ड, उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित "
     "थी) के प्रकरण में शिथिलता और उदासीनता बरतने के अनुभव को संज्ञान में "
     "लेते हुए, मैंने सम्पर्क पोर्टल से अनुतोष पाने एवं आरोपी अधिकारी को "
     "दण्डित करने के उद्देश्य से शिकायत दर्ज कराई।"),

    ("2.",
     "महिला अत्याचार निवारण समिति, सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने "
     "दिनांक 18/12/2026 को 3:00 PM सुनवाई हेतु मुझे बुलाया था। किन्तु "
     "सुनवाई समिति के समक्ष आरोपी अधिकारी अपने समस्त स्टाफ के साथ "
     "(स्टाफ को समिति ने नहीं बुलाया था) उपस्थित हो गए। समिति के समक्ष "
     "भी दुर्व्यवहार किया, मुझे नीचे दिखाया, अपमानित किया और समस्त "
     "कार्यवाही को मानो स्वयं सञ्चालित किया।"),

    ("3.",
     "उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधिशाषी "
     "अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित "
     "किया। आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष "
     "सुनवाई पुनः कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य "
     "संलग्न पत्र में उल्लेखित हैं।"),

    ("4.",
     "माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ "
     "अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धक्के खाने को "
     "विवश होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए "
     "पीड़िता विवश है।"),
]

for num, text in body:
    ap2(doc, [(num + "   ", True), (text, False)], align=JUST, after=5)

# ── PRAYER HEADING ────────────────────────────────────────────────────────────
ap(doc, "प्रकरण में आपसे निवेदन निम्नानुसार है —", align=LEFT, after=6)

# ── PRAYER POINTS (justified) ─────────────────────────────────────────────────
prayer = [
    ("1.",
     "संदर्भित दुर्व्यवहार के सम्बन्ध में जयपुर से, अथवा आप जैसा उचित "
     "समझें, वैसी निष्पक्ष कमेटी से जाँच कराकर मुझे उचित न्याय दिलाएं "
     "एवं आरोपी को दण्डित कराएं।"),

    ("2.",
     "उदयपुर P.W.D. में तीन संभाग स्तरीय कार्यालय हैं किन्तु कोई भी "
     "सक्षम एवं सशक्त महिला अत्याचार निवारण समिति कार्यरत नहीं है। "
     "जो समिति है वह अप्रशिक्षित एवं अनुभवहीन है। ऐसी परिस्थितियों में "
     "हम महिला कार्मिकों के संरक्षण की उचित व्यवस्था नहीं है। आप "
     "हस्तक्षेप कर ऐसी व्यवस्था निर्मित कराएं ताकि भविष्य में कोई भी "
     "महिला कार्मिक पीड़ित न होवे और अनुतोष के लिए उसे दर-दर की "
     "ठोकरें खानी न पड़ें।"),
]

for num, text in prayer:
    ap2(doc, [(num + "   ", True), (text, False)], align=JUST, after=5)

# ── CLOSING ───────────────────────────────────────────────────────────────────
doc.add_paragraph()
ap(doc,
   "मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में हस्तक्षेप "
   "कर तत्काल राहत प्रदान करेंगी।",
   align=JUST, after=20)

# ── SIGNATURE (date left, name right, no borders) ─────────────────────────────
ap(doc, "प्रार्थिनी", align=RIGHT, after=0, line=LINE_R)
doc.add_paragraph()   # space for physical signature

tbl = doc.add_table(rows=2, cols=2)
tbl.autofit = True
no_borders(tbl)

r0l = tbl.cell(0,0).paragraphs[0]; r0l.alignment = LEFT
sspacing(r0l, line=LINE_R, after=0)
sfont(r0l.add_run("दिनांक: 24/12/2026"))

r0r = tbl.cell(0,1).paragraphs[0]; r0r.alignment = RIGHT
sspacing(r0r, line=LINE_R, after=0)
sfont(r0r.add_run("(प्रेमलता जैन)"))

tbl.cell(1,0).paragraphs[0].text = ""
r1r = tbl.cell(1,1).paragraphs[0]; r1r.alignment = RIGHT
sspacing(r1r, line=LINE_R, after=0)
sfont(r1r.add_run("AAO, P.W.D. ज़ोन-II, उदयपुर"))
no_borders(tbl)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE DOCX
# ══════════════════════════════════════════════════════════════════════════════
docx_paths = []
for d in OUT_DIRS:
    path = os.path.join(d, "MANJU_BAGHMAR_LETTER.docx")
    doc.save(path)
    docx_paths.append(path)
    print(f"DOCX → {path}  ({os.path.getsize(path):,} bytes)")

# ══════════════════════════════════════════════════════════════════════════════
# GENERATE PDF via Chrome headless
# (A4 portrait, no header, margins handled by @page in a minimal HTML wrapper)
# ══════════════════════════════════════════════════════════════════════════════
import tempfile, shutil

# Minimal HTML wrapper — just loads the DOCX content as pre-formatted text
# using the same font stack. Chrome handles A4 + margins via @page.
# We re-derive the full text from the doc paragraphs so the PDF matches exactly.
def docx_to_text_paras(doc):
    lines = []
    for para in doc.paragraphs:
        lines.append(para.text)
    return lines

def escape(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

# Build a minimal print-HTML from the doc paragraphs
para_lines = docx_to_text_paras(doc)
body_html = ""
for line in para_lines:
    body_html += f"<p>{escape(line)}</p>\n"

# Identify sender lines (first 3) for right-alignment,
# addressee block for left-alignment — everything else justified.
# Simpler: reproduce the structured HTML matching the DOCX exactly.
PRINT_HTML = """\
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet"/>
<style>
@page {
  size: A4 portrait;
  margin: 20mm 20mm 20mm 20mm;
}
*,*::before,*::after{box-sizing:border-box;}
body{
  font-family:Mangal,"Noto Serif Devanagari","Nirmala UI",Kokila,serif;
  font-size:12pt; line-height:1.5; color:#000; background:#fff;
  margin:0; padding:0;
}
p{margin:0 0 3pt 0; text-align:justify;}
.r{text-align:right;}
.l{text-align:left;}
.ind{padding-left:8mm;}
.gap8{margin-bottom:8pt;}
.gap10{margin-bottom:10pt;}
.gap16{margin-bottom:16pt;}
.gap20{margin-bottom:20pt;}
.bold{font-weight:700;}
.np{display:flex;gap:5mm;margin-bottom:5pt;}
.np .n{min-width:7mm;font-weight:700;flex-shrink:0;}
.np .t{flex:1;text-align:justify;}
.sig-row{display:flex;justify-content:space-between;margin-top:20pt;}
.sig-r{text-align:right;}
</style>
</head>
<body>

<p class="r">प्रेषक: श्रीमती प्रेमलता जैन</p>
<p class="r">अतिरिक्त सहायक प्रशासनिक अधिकारी</p>
<p class="r gap10">P.W.D. ज़ोन-II, उदयपुर</p>

<p class="l">सेवा में,</p>
<p class="l ind">माननीय डॉ॰ मंजू बाघमार</p>
<p class="l ind">राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),</p>
<p class="l ind">महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,</p>
<p class="l ind gap10">राजस्थान सरकार, जयपुर।</p>

<p class="gap8"><span class="bold">विषय:-</span> प्रार्थी के विरुद्ध अधिशाषी अभियन्ता श्री अनिल खींची द्वारा दुर्व्यवहार की सम्यक् जाँच में विलम्ब — हस्तक्षेप बाबत।</p>

<p class="l"><span class="bold">संदर्भ:</span> (1) प्रार्थिनी का दुर्व्यवहार से सम्बन्धित प्रस्तुत सम्पर्क-आवेदन दिनांक 07/12/2026 एवं</p>
<p class="l ind">(2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।</p>
<p class="l ind gap10">(3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में अधिशाषी अभियन्ता नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।</p>

<p class="l gap8">महोदया,</p>
<p class="l gap8">संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —</p>

<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">दिनांक 07/12/2026 को मेरे अधिशाषी अभियन्ता अनिल खींची द्वारा अपने कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग अधिकारी उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना (जो कि Electric खण्ड, उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित थी) के प्रकरण में शिथिलता और उदासीनता बरतने के अनुभव को संज्ञान में लेते हुए, मैंने सम्पर्क पोर्टल से अनुतोष पाने एवं आरोपी अधिकारी को दण्डित करने के उद्देश्य से शिकायत दर्ज कराई।</div>
</div>

<div class="np gap8">
  <div class="n">2.</div>
  <div class="t">महिला अत्याचार निवारण समिति, सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने दिनांक 18/12/2026 को 3:00 PM सुनवाई हेतु मुझे बुलाया था। किन्तु सुनवाई समिति के समक्ष आरोपी अधिकारी अपने समस्त स्टाफ के साथ (स्टाफ को समिति ने नहीं बुलाया था) उपस्थित हो गए। समिति के समक्ष भी दुर्व्यवहार किया, मुझे नीचे दिखाया, अपमानित किया और समस्त कार्यवाही को मानो स्वयं सञ्चालित किया।</div>
</div>

<div class="np gap8">
  <div class="n">3.</div>
  <div class="t">उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधिशाषी अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित किया। आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष सुनवाई पुनः कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य संलग्न पत्र में उल्लेखित हैं।</div>
</div>

<div class="np gap16">
  <div class="n">4.</div>
  <div class="t">माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धक्के खाने को विवश होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए पीड़िता विवश है।</div>
</div>

<p class="l gap8">प्रकरण में आपसे निवेदन निम्नानुसार है —</p>

<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">संदर्भित दुर्व्यवहार के सम्बन्ध में जयपुर से, अथवा आप जैसा उचित समझें, वैसी निष्पक्ष कमेटी से जाँच कराकर मुझे उचित न्याय दिलाएं एवं आरोपी को दण्डित कराएं।</div>
</div>

<div class="np gap16">
  <div class="n">2.</div>
  <div class="t">उदयपुर P.W.D. में तीन संभाग स्तरीय कार्यालय हैं किन्तु कोई भी सक्षम एवं सशक्त महिला अत्याचार निवारण समिति कार्यरत नहीं है। जो समिति है वह अप्रशिक्षित एवं अनुभवहीन है। ऐसी परिस्थितियों में हम महिला कार्मिकों के संरक्षण की उचित व्यवस्था नहीं है। आप हस्तक्षेप कर ऐसी व्यवस्था निर्मित कराएं ताकि भविष्य में कोई भी महिला कार्मिक पीड़ित न होवे और अनुतोष के लिए उसे दर-दर की ठोकरें खानी न पड़ें।</div>
</div>

<p class="gap20">मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में हस्तक्षेप कर तत्काल राहत प्रदान करेंगी।</p>

<p class="r">प्रार्थिनी</p>
<br/>
<div class="sig-row">
  <div>दिनांक: 24/12/2026</div>
  <div class="sig-r">(प्रेमलता जैन)<br/>AAO, P.W.D. ज़ोन-II, उदयपुर</div>
</div>

</body>
</html>
"""

# Write temp HTML, generate PDF, delete temp HTML
tmp_html = os.path.join(OUT_E, "_tmp_print.html")
with open(tmp_html, "w", encoding="utf-8") as f:
    f.write(PRINT_HTML)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
pdf_e  = os.path.join(OUT_E, "MANJU_BAGHMAR_LETTER.pdf")
file_uri = "file:///" + tmp_html.replace("\\", "/").replace(" ", "%20")

result = subprocess.run([
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    "--run-all-compositor-stages-before-draw",
    f"--print-to-pdf={pdf_e}",
    "--print-to-pdf-no-header",   # NO header/footer in PDF
    file_uri
], capture_output=True, timeout=30)

import time; time.sleep(4)

# Remove temp HTML (not an output)
try: os.remove(tmp_html)
except: pass

if os.path.exists(pdf_e):
    print(f"PDF  → {pdf_e}  ({os.path.getsize(pdf_e):,} bytes)")
    # Copy to G: if available
    for d in OUT_DIRS:
        if d != OUT_E:
            pdf_copy = os.path.join(d, "MANJU_BAGHMAR_LETTER.pdf")
            import shutil; shutil.copy2(pdf_e, pdf_copy)
            print(f"PDF  → {pdf_copy}  ({os.path.getsize(pdf_copy):,} bytes)")
else:
    print("ERROR: PDF not generated. Chrome stderr:")
    print(result.stderr.decode(errors="replace"))

print("\nOutputs: DOCX + PDF only. No HTML retained.")
