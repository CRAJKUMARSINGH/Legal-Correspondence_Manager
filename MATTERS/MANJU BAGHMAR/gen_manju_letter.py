"""
gen_manju_letter.py  —  MANJU_BAGHMAR_LETTER.docx + _PRINT.html
────────────────────────────────────────────────────────────────
Corrections applied 24/12/2026:
  1. अधीशाषी  → अधिशाषी  (ध् की मात्रा, every occurrence)
  2. नु॰ नगर  → नगर
  3. जे॰एन॰ खण्ड → Electric खण्ड
  4. बेईमानी  → शिथिलता और उदासीनता
  5. स्वयं को समिति ने नहीं बुलाया था → स्टाफ को समिति ने नहीं बुलाया था
  6. समिति प्रीमति मिश्रा व्यास महिला अत्याचार निवारण समिति → महिला अत्याचार निवारण समिति
  7. धकेले जाने → धक्के खाने
  8. आरोपित → आरोपी
  9. सक्षम एवं सक्रिय → संभाग स्तरीय
 10. में इन महिला कार्मिकों → में हम महिला कार्मिकों
 11. Date: 24/12/2026
"""

import os, sys

OUT_E = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\MANJU BAGHMAR"
OUT_DIRS = [OUT_E]
_g = r"G:\Legal-Correspondence_Manager\OUTPUT\MANJU-BAGHMAR"
if os.path.exists("G:\\"):
    os.makedirs(_g, exist_ok=True)
    OUT_DIRS.append(_g)
os.makedirs(OUT_E, exist_ok=True)

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

FONT     = "Mangal"
A4_W     = Inches(8.27);  A4_H  = Inches(11.69)
MAR      = Inches(0.748); MAR_B = Inches(0.590)
LINE_B   = 300;           LINE_R = 280
ADDR_IND = Inches(0.315)

def _rfonts(rPr, name):
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii","w:hAnsi","w:cs","w:eastAsia"): rf.set(qn(a), name)
    for old in rPr.findall(qn("w:rFonts")): rPr.remove(old)
    rPr.insert(0, rf)

def _sz(rPr, pt):
    v = str(int(pt*2))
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
    sp.set(qn("w:line"), str(line)); sp.set(qn("w:lineRule"), "exact")
    sp.set(qn("w:before"), str(int(before*20))); sp.set(qn("w:after"), str(int(after*20)))
    pPr.append(sp)

def ap(doc, text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=False,
       pt=12, ind=None, after=3, line=LINE_B):
    para = doc.add_paragraph(); para.alignment = align
    sspacing(para, line=line, after=after)
    if ind: para.paragraph_format.left_indent = ind
    r = para.add_run(text); sfont(r, pt=pt, bold=bold)
    return para

def ap2(doc, runs, align=WD_ALIGN_PARAGRAPH.LEFT,
        ind=None, after=3, line=LINE_B):
    para = doc.add_paragraph(); para.alignment = align
    sspacing(para, line=line, after=after)
    if ind: para.paragraph_format.left_indent = ind
    for text, bold in runs:
        r = para.add_run(text); sfont(r, pt=12, bold=bold)
    return para

def set_doc_defaults(doc):
    se = doc.styles.element
    dd = se.find(qn("w:docDefaults"))
    if dd is None: dd = OxmlElement("w:docDefaults"); se.insert(0, dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None: rpd = OxmlElement("w:rPrDefault"); dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None: rpr = OxmlElement("w:rPr"); rpd.append(rpr)
    _rfonts(rpr, FONT); _sz(rpr, 12)

def add_footer(doc):
    sec = doc.sections[0]; ft = sec.footer
    ft.is_linked_to_previous = False
    fp = ft.paragraphs[0] if ft.paragraphs else ft.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; fp.clear()
    run = fp.add_run(); sfont(run, pt=10)
    for tag, txt in [("begin",None),(None," PAGE "),("end",None)]:
        if tag:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag); run._r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"),"preserve"); it.text = txt; run._r.append(it)

def no_borders(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b = OxmlElement(f"w:{side}"); b.set(qn("w:val"),"none"); tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")): tcPr.remove(old)
            tcPr.append(tcB)

# ── Build ─────────────────────────────────────────────────────────────────────
doc = Document()
sec = doc.sections[0]
sec.page_width = A4_W;  sec.page_height   = A4_H
sec.top_margin = MAR;   sec.bottom_margin = MAR_B
sec.left_margin = MAR;  sec.right_margin  = MAR
sec.header.is_linked_to_previous = False
for para in sec.header.paragraphs: para.text = ""
set_doc_defaults(doc); add_footer(doc)

R = WD_ALIGN_PARAGRAPH.RIGHT
L = WD_ALIGN_PARAGRAPH.LEFT

# ── SENDER (right-aligned, top) ───────────────────────────────────────────────
ap(doc, "प्रेषक: श्रीमती प्रेमलता जैन",       align=R, after=0, line=LINE_R)
ap(doc, "अतिरिक्त सहायक प्रशासनिक अधिकारी", align=R, after=0, line=LINE_R)
ap(doc, "P.W.D. ज़ोन-II, उदयपुर",             align=R, after=10, line=LINE_R)

# ── ADDRESSEE ─────────────────────────────────────────────────────────────────
ap(doc, "सेवा में,",                                            after=0, line=LINE_R)
ap(doc, "माननीय डॉ॰ मंजू बाघमार",             ind=ADDR_IND,   after=0, line=LINE_R)
ap(doc, "राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),", ind=ADDR_IND, after=0, line=LINE_R)
ap(doc, "महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,", ind=ADDR_IND, after=0, line=LINE_R)
ap(doc, "राजस्थान सरकार, जयपुर।",             ind=ADDR_IND,   after=10, line=LINE_R)

# ── SUBJECT ───────────────────────────────────────────────────────────────────
# C1: अधिशाषी (not अधीशाषी) throughout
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
], after=0, line=LINE_R)
ap(doc, "          (2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।",
   after=0, line=LINE_R)
# C2: नु॰ नगर → नगर
ap(doc, "          (3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में "
        "अधिशाषी अभियन्ता नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।",
   after=10, line=LINE_R)

# ── SALUTATION ────────────────────────────────────────────────────────────────
ap(doc, "महोदया,", after=4)
ap(doc, "संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —", after=6)

# ── BODY ─────────────────────────────────────────────────────────────────────
# C1 अधिशाषी, C3 Electric खण्ड, C4 शिथिलता और उदासीनता
body = [
    ("1.",
     "दिनांक 07/12/2026 को मेरे अधिशाषी अभियन्ता अनिल खींची द्वारा "
     "अपने कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग "
     "अधिकारी उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना "
     "(जो कि Electric खण्ड, उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित "
     "थी) के प्रकरण में शिथिलता और उदासीनता बरतने के अनुभव को संज्ञान में "
     "लेते हुए, मैंने सम्पर्क पोर्टल से अनुतोष पाने एवं आरोपी अधिकारी को "
     "दण्डित करने के उद्देश्य से शिकायत दर्ज कराई।"),

    # C6 महिला अत्याचार निवारण समिति, C5 स्टाफ को समिति ने नहीं बुलाया था
    ("2.",
     "महिला अत्याचार निवारण समिति, सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने "
     "दिनांक 18/12/2026 को 3:00 PM सुनवाई हेतु मुझे बुलाया था। किन्तु "
     "सुनवाई समिति के समक्ष आरोपी अधिकारी अपने समस्त स्टाफ के साथ "
     "(स्टाफ को समिति ने नहीं बुलाया था) उपस्थित हो गए। समिति के समक्ष "
     "भी दुर्व्यवहार किया, मुझे नीचे दिखाया, अपमानित किया और समस्त "
     "कार्यवाही को मानो स्वयं सञ्चालित किया।"),

    # C1 अधिशाषी, C2 नगर वृत
    ("3.",
     "उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधिशाषी "
     "अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित "
     "किया। आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष "
     "सुनवाई पुनः कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य "
     "संलग्न पत्र में उल्लेखित हैं।"),

    # C7 धक्के खाने
    ("4.",
     "माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ "
     "अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धक्के खाने को "
     "विवश होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए "
     "पीड़िता विवश है।"),
]
for num, text in body:
    ap2(doc, [(num + "   ", True), (text, False)], after=5)

# ── PRAYER HEADING ────────────────────────────────────────────────────────────
ap(doc, "प्रकरण में आपसे निवेदन निम्नानुसार है —", after=6)

# ── PRAYER POINTS ─────────────────────────────────────────────────────────────
# C8 आरोपी, C9 संभाग स्तरीय, C10 हम महिला कार्मिकों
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
    ap2(doc, [(num + "   ", True), (text, False)], after=5)

# ── CLOSING ───────────────────────────────────────────────────────────────────
doc.add_paragraph()
ap(doc, "मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में हस्तक्षेप "
        "कर तत्काल राहत प्रदान करेंगी।", after=20)

# ── SIGNATURE ─────────────────────────────────────────────────────────────────
ap(doc, "प्रार्थिनी", align=R, after=0, line=LINE_R)
doc.add_paragraph()

tbl = doc.add_table(rows=2, cols=2); tbl.autofit = True; no_borders(tbl)

cl = tbl.cell(0,0).paragraphs[0]; cl.alignment = L
sspacing(cl, line=LINE_R, after=0)
r = cl.add_run("दिनांक: 24/12/2026"); sfont(r)   # C11

cr = tbl.cell(0,1).paragraphs[0]; cr.alignment = R
sspacing(cr, line=LINE_R, after=0)
r = cr.add_run("(प्रेमलता जैन)"); sfont(r)

tbl.add_row(); no_borders(tbl)
tbl.cell(1,0).paragraphs[0].text = ""
cr2 = tbl.cell(1,1).paragraphs[0]; cr2.alignment = R
sspacing(cr2, line=LINE_R, after=0)
r2 = cr2.add_run("AAO, P.W.D. ज़ोन-II, उदयपुर"); sfont(r2)

# ── Save DOCX ─────────────────────────────────────────────────────────────────
for d in OUT_DIRS:
    path = os.path.join(d, "MANJU_BAGHMAR_LETTER.docx")
    doc.save(path)
    print(f"DOCX → {path}  ({os.path.getsize(path):,} bytes)")

# ── HTML ──────────────────────────────────────────────────────────────────────
HTML = """\
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>मंजू बाघमार पत्र — प्रेमलता जैन 24/12/2026</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet"/>
<style>
@page {
  size: A4 portrait;
  margin: 19mm 19mm 15mm 19mm;
  @bottom-center { content: counter(page); font-size: 10pt; }
}
*, *::before, *::after { box-sizing: border-box; }
body {
  font-family: Mangal, "Noto Serif Devanagari", "Nirmala UI", Kokila, serif;
  font-size: 12pt; line-height: 1.5; color: #000; background: #fff;
  max-width: 210mm; margin: 0 auto; padding: 19mm 19mm 15mm 19mm;
}
p   { margin: 0 0 3pt 0; }
.r  { text-align: right; }
.ind { padding-left: 8mm; }
.gap6  { margin-bottom: 6pt; }
.gap8  { margin-bottom: 8pt; }
.gap10 { margin-bottom: 10pt; }
.gap16 { margin-bottom: 16pt; }
.gap20 { margin-bottom: 20pt; }
.bold  { font-weight: 700; }
.np { display: flex; gap: 5mm; margin-bottom: 5pt; }
.np .n { min-width: 7mm; font-weight: 700; flex-shrink: 0; }
.np .t { flex: 1; text-align: justify; }
.sig-row { display: flex; justify-content: space-between; margin-top: 20pt; }
.sig-r { text-align: right; }
@media print { body { max-width: 100%; padding: 0; margin: 0; } }
</style>
</head>
<body>

<!-- SENDER — right-aligned at top -->
<p class="r">प्रेषक: श्रीमती प्रेमलता जैन</p>
<p class="r">अतिरिक्त सहायक प्रशासनिक अधिकारी</p>
<p class="r gap10">P.W.D. ज़ोन-II, उदयपुर</p>

<!-- ADDRESSEE -->
<p>सेवा में,</p>
<p class="ind">माननीय डॉ॰ मंजू बाघमार</p>
<p class="ind">राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),</p>
<p class="ind">महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,</p>
<p class="ind gap10">राजस्थान सरकार, जयपुर।</p>

<!-- SUBJECT -->
<p class="gap8"><span class="bold">विषय:-</span> प्रार्थी के विरुद्ध अधिशाषी अभियन्ता श्री अनिल खींची द्वारा दुर्व्यवहार की सम्यक् जाँच में विलम्ब — हस्तक्षेप बाबत।</p>

<!-- REFERENCES -->
<p><span class="bold">संदर्भ:</span> (1) प्रार्थिनी का दुर्व्यवहार से सम्बन्धित प्रस्तुत सम्पर्क-आवेदन दिनांक 07/12/2026 एवं</p>
<p class="ind">(2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।</p>
<p class="ind gap10">(3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में अधिशाषी अभियन्ता नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।</p>

<!-- SALUTATION -->
<p class="gap8">महोदया,</p>
<p class="gap8">संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —</p>

<!-- BODY 1 -->
<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">दिनांक 07/12/2026 को मेरे अधिशाषी अभियन्ता अनिल खींची द्वारा अपने कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग अधिकारी उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना (जो कि Electric खण्ड, उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित थी) के प्रकरण में शिथिलता और उदासीनता बरतने के अनुभव को संज्ञान में लेते हुए, मैंने सम्पर्क पोर्टल से अनुतोष पाने एवं आरोपी अधिकारी को दण्डित करने के उद्देश्य से शिकायत दर्ज कराई।</div>
</div>

<!-- BODY 2 -->
<div class="np gap8">
  <div class="n">2.</div>
  <div class="t">महिला अत्याचार निवारण समिति, सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने दिनांक 18/12/2026 को 3:00 PM सुनवाई हेतु मुझे बुलाया था। किन्तु सुनवाई समिति के समक्ष आरोपी अधिकारी अपने समस्त स्टाफ के साथ (स्टाफ को समिति ने नहीं बुलाया था) उपस्थित हो गए। समिति के समक्ष भी दुर्व्यवहार किया, मुझे नीचे दिखाया, अपमानित किया और समस्त कार्यवाही को मानो स्वयं सञ्चालित किया।</div>
</div>

<!-- BODY 3 -->
<div class="np gap8">
  <div class="n">3.</div>
  <div class="t">उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधिशाषी अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित किया। आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष सुनवाई पुनः कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य संलग्न पत्र में उल्लेखित हैं।</div>
</div>

<!-- BODY 4 -->
<div class="np gap16">
  <div class="n">4.</div>
  <div class="t">माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धक्के खाने को विवश होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए पीड़िता विवश है।</div>
</div>

<!-- PRAYER HEADING -->
<p class="gap8">प्रकरण में आपसे निवेदन निम्नानुसार है —</p>

<!-- PRAYER 1 -->
<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">संदर्भित दुर्व्यवहार के सम्बन्ध में जयपुर से, अथवा आप जैसा उचित समझें, वैसी निष्पक्ष कमेटी से जाँच कराकर मुझे उचित न्याय दिलाएं एवं आरोपी को दण्डित कराएं।</div>
</div>

<!-- PRAYER 2 -->
<div class="np gap16">
  <div class="n">2.</div>
  <div class="t">उदयपुर P.W.D. में तीन संभाग स्तरीय कार्यालय हैं किन्तु कोई भी सक्षम एवं सशक्त महिला अत्याचार निवारण समिति कार्यरत नहीं है। जो समिति है वह अप्रशिक्षित एवं अनुभवहीन है। ऐसी परिस्थितियों में हम महिला कार्मिकों के संरक्षण की उचित व्यवस्था नहीं है। आप हस्तक्षेप कर ऐसी व्यवस्था निर्मित कराएं ताकि भविष्य में कोई भी महिला कार्मिक पीड़ित न होवे और अनुतोष के लिए उसे दर-दर की ठोकरें खानी न पड़ें।</div>
</div>

<!-- CLOSING -->
<p class="gap20">मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में हस्तक्षेप कर तत्काल राहत प्रदान करेंगी।</p>

<!-- SIGNATURE -->
<p class="r">प्रार्थिनी</p>
<br/>
<div class="sig-row">
  <div class="sig-l">दिनांक: 24/12/2026</div>
  <div class="sig-r">(प्रेमलता जैन)<br/>AAO, P.W.D. ज़ोन-II, उदयपुर</div>
</div>

</body>
</html>
"""

for d in OUT_DIRS:
    path = os.path.join(d, "MANJU_BAGHMAR_LETTER_PRINT.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"HTML → {path}  ({os.path.getsize(path):,} bytes)")

print("\nDone. Generate PDF with Chrome headless.")
