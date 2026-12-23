"""
gen_manju_letter.py
───────────────────
Generates MANJU_BAGHMAR_LETTER.docx + MANJU_BAGHMAR_LETTER_PRINT.html

Standing orders (DESIGN.md / docx_standards.py):
  • A4 portrait, margins 19 mm all sides (top/bottom 15 mm)
  • Font: Mangal 12 pt, line-spacing ~15 pt exact
  • Colour: black on white only, no decorative borders
  • Sender block: RIGHT-ALIGNED at top of page (always)
  • Addressee: left-aligned with 8 mm indent after "सेवा में,"
  • No running header; page number centred in footer
  • Paragraph spacing: 0 pt before, 3–4 pt after only
"""

import os, sys

# ── Output paths ──────────────────────────────────────────────────────────────
OUT_E = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\MANJU BAGHMAR"
OUT_G = r"G:\Legal-Correspondence_Manager\OUTPUT\MANJU-BAGHMAR"

for d in [OUT_E, OUT_G]:
    os.makedirs(d, exist_ok=True)

# ── python-docx ───────────────────────────────────────────────────────────────
try:
    from docx import Document
    from docx.shared import Inches, Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document
    from docx.shared import Inches, Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

# ── Constants ─────────────────────────────────────────────────────────────────
FONT      = "Mangal"
A4_W      = Inches(8.27)
A4_H      = Inches(11.69)
MAR       = Inches(0.748)          # 19 mm ≈ 0.748 in
MAR_BOT   = Inches(0.590)          # 15 mm
LINE_BODY = 300                    # twips  = 15 pt exact
LINE_REF  = 280                    # twips  = 14 pt (ref/address lines)
ADDR_IND  = Inches(0.315)          # 8 mm addressee indent

# ── Low-level helpers ─────────────────────────────────────────────────────────

def _rfonts(rPr, name):
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rPr.insert(0, rFonts)

def _sz(rPr, pt):
    val = str(int(pt * 2))
    for tag in ("w:sz", "w:szCs"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), val)
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
        rPr.append(el)

def set_font(run, pt=12, bold=False):
    run.font.name = FONT
    run.font.bold = bold
    rPr = run._r.get_or_add_rPr()
    _rfonts(rPr, FONT)
    _sz(rPr, pt)

def set_spacing(para, line_twips=LINE_BODY, before_pt=0, after_pt=3):
    pPr = para._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:spacing")):
        pPr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"),     str(line_twips))
    sp.set(qn("w:lineRule"), "exact")
    sp.set(qn("w:before"),   str(int(before_pt * 20)))
    sp.set(qn("w:after"),    str(int(after_pt  * 20)))
    pPr.append(sp)

def set_doc_defaults(doc):
    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is None:
        dd = OxmlElement("w:docDefaults")
        styles_el.insert(0, dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None:
        rpd = OxmlElement("w:rPrDefault")
        dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        rpd.append(rpr)
    _rfonts(rpr, FONT)
    _sz(rpr, 12)

def add_page_number_footer(doc):
    section = doc.sections[0]
    footer  = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.clear()
    run = fp.add_run()
    set_font(run, pt=10)
    for tag, text in [("begin", None), (None, " PAGE "), ("end", None)]:
        if tag == "begin" or tag == "end":
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), tag)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            run._r.append(it)

def p(doc, text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=False,
      pt=12, indent=None, after=3, line=LINE_BODY):
    """Add a paragraph with one run."""
    para = doc.add_paragraph()
    para.alignment = align
    set_spacing(para, line_twips=line, after_pt=after)
    if indent:
        para.paragraph_format.left_indent = indent
    run = para.add_run(text)
    set_font(run, pt=pt, bold=bold)
    return para

def p2(doc, runs, align=WD_ALIGN_PARAGRAPH.LEFT,
       indent=None, after=3, line=LINE_BODY):
    """Add paragraph with multiple (text, bold) run tuples."""
    para = doc.add_paragraph()
    para.alignment = align
    set_spacing(para, line_twips=line, after_pt=after)
    if indent:
        para.paragraph_format.left_indent = indent
    for text, bold in runs:
        run = para.add_run(text)
        set_font(run, pt=12, bold=bold)
    return para

def no_borders(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB  = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b = OxmlElement(f"w:{side}")
                b.set(qn("w:val"), "none")
                tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")):
                tcPr.remove(old)
            tcPr.append(tcB)

# ── Build document ────────────────────────────────────────────────────────────
doc = Document()

sec = doc.sections[0]
sec.page_width    = A4_W
sec.page_height   = A4_H
sec.top_margin    = MAR
sec.bottom_margin = MAR_BOT
sec.left_margin   = MAR
sec.right_margin  = MAR
sec.header.is_linked_to_previous = False
for para in sec.header.paragraphs:
    para.text = ""

set_doc_defaults(doc)
add_page_number_footer(doc)

R = WD_ALIGN_PARAGRAPH.RIGHT
L = WD_ALIGN_PARAGRAPH.LEFT

# ════════════════════════════════════════════════════════════════════════════
# SENDER BLOCK — right-aligned, top of page (standing order)
# ════════════════════════════════════════════════════════════════════════════
p(doc, "प्रेषक: श्रीमती प्रेमलता जैन",        align=R, bold=False, after=0, line=LINE_REF)
p(doc, "अतिरिक्त सहायक प्रशासनिक अधिकारी",  align=R, bold=False, after=0, line=LINE_REF)
p(doc, "P.W.D. ज़ोन-II, उदयपुर",              align=R, bold=False, after=10, line=LINE_REF)

# ════════════════════════════════════════════════════════════════════════════
# ADDRESSEE
# ════════════════════════════════════════════════════════════════════════════
p(doc, "सेवा में,",                             align=L, after=0, line=LINE_REF)
p(doc, "माननीय डॉ॰ मंजू बाघमार",                                        align=L, indent=ADDR_IND, after=0, line=LINE_REF)
p(doc, "राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),",                 align=L, indent=ADDR_IND, after=0, line=LINE_REF)
p(doc, "महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,",              align=L, indent=ADDR_IND, after=0, line=LINE_REF)
p(doc, "राजस्थान सरकार, जयपुर।",                                        align=L, indent=ADDR_IND, after=10, line=LINE_REF)

# ════════════════════════════════════════════════════════════════════════════
# SUBJECT
# ════════════════════════════════════════════════════════════════════════════
p2(doc, [
    ("विषय:- ", True),
    ("प्रार्थी के विरुद्ध अधीशाषी अभियन्ता श्री अनिल खींची द्वारा "
     "दुर्व्यवहार की सम्यक् जाँच में विलम्ब — हस्तक्षेप बाबत।", False),
], after=6)

# ════════════════════════════════════════════════════════════════════════════
# REFERENCES
# ════════════════════════════════════════════════════════════════════════════
p2(doc, [
    ("संदर्भ: ", True),
    ("(1) प्रार्थिनी का दुर्व्यवहार से सम्बन्धित प्रस्तुत सम्पर्क-आवेदन "
     "दिनांक 07/12/2026 एवं", False),
], after=0, line=LINE_REF)

p(doc, "          (2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।",
  after=0, line=LINE_REF)

p(doc, "          (3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में "
       "अधीक्षण अभियन्ता नु॰ नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।",
  after=10, line=LINE_REF)

# ════════════════════════════════════════════════════════════════════════════
# SALUTATION
# ════════════════════════════════════════════════════════════════════════════
p(doc, "महोदया,", after=4)
p(doc, "संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —", after=6)

# ════════════════════════════════════════════════════════════════════════════
# BODY PARAGRAPHS
# ════════════════════════════════════════════════════════════════════════════
body_paras = [
    ("1.", "दिनांक 07/12/2026 को मेरे अधीशाषी अभियन्ता अनिल खींची द्वारा "
           "अनेक कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग "
           "अधिकारी उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना "
           "(जो कि जे॰एन॰ खण्ड, उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित "
           "थी) के प्रकरण में बेईमानी बरतने के अनुभव को संज्ञान में लेते हुए, "
           "मैंने सम्पर्क पोर्टल से अनुतोष पाने एवं आरोपी अधिकारी को दण्डित "
           "करने के उद्देश्य से शिकायत दर्ज कराई।"),

    ("2.", "समिति प्रीमति मिश्रा व्यास महिला अत्याचार निवारण समिति, "
           "सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने दिनांक 18/12/2026 को 3:00 PM "
           "सुनवाई हेतु मुझे बुलाया था। किन्तु सुनवाई समिति के समक्ष आरोपी "
           "अधिकारी अपने समस्त स्टाफ के साथ (स्वयं को समिति ने नहीं बुलाया "
           "था) उपस्थित हो गए। समिति के समक्ष भी दुर्व्यवहार किया, मुझे नीचे "
           "दिखाया, अपमानित किया और समस्त कार्यवाही को मानो स्वयं सञ्चालित "
           "किया।"),

    ("3.", "उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधीक्षण "
           "अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित "
           "किया। आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष "
           "सुनवाई पुनः कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य "
           "संलग्न पत्र में उल्लेखित हैं।"),

    ("4.", "माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ "
           "अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धकेले जाने को "
           "विवश होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए "
           "पीड़िता विवश है।"),
]

for num, text in body_paras:
    p2(doc, [(num + "   ", True), (text, False)], after=5)

# ════════════════════════════════════════════════════════════════════════════
# PRAYER HEADING
# ════════════════════════════════════════════════════════════════════════════
p(doc, "प्रकरण में आपसे निवेदन निम्नानुसार है —", after=6)

# ════════════════════════════════════════════════════════════════════════════
# PRAYER POINTS
# ════════════════════════════════════════════════════════════════════════════
prayer_paras = [
    ("1.", "संदर्भित दुर्व्यवहार के सम्बन्ध में जयपुर से, अथवा आप जैसा उचित "
           "समझें, वैसी निष्पक्ष कमेटी से जाँच कराकर मुझे उचित न्याय दिलाएं "
           "एवं आरोपित को दण्डित कराएं।"),

    ("2.", "उदयपुर P.W.D. में तीन सक्षम एवं सक्रिय कार्यालय हैं किन्तु कोई "
           "भी सक्षम एवं सशक्त महिला अत्याचार निवारण समिति कार्यरत नहीं है। "
           "जो समिति है वह अप्रशिक्षित एवं अनुभवहीन है। ऐसी परिस्थितियों में "
           "इन महिला कार्मिकों के संरक्षण की उचित व्यवस्था नहीं है। आप "
           "हस्तक्षेप कर ऐसी व्यवस्था निर्मित कराएं ताकि भविष्य में कोई भी "
           "महिला कार्मिक पीड़ित न होवे और अनुतोष के लिए उसे दर-दर की "
           "ठोकरें खानी न पड़ें।"),
]

for num, text in prayer_paras:
    p2(doc, [(num + "   ", True), (text, False)], after=5)

# ════════════════════════════════════════════════════════════════════════════
# CLOSING
# ════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()   # visual gap
p(doc, "मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में हस्तक्षेप "
       "कर तत्काल राहत प्रदान करेंगी।", after=20)

# ════════════════════════════════════════════════════════════════════════════
# SIGNATURE BLOCK — प्रार्थिनी right, then date left / name right via table
# ════════════════════════════════════════════════════════════════════════════
p(doc, "प्रार्थिनी", align=R, after=0, line=LINE_REF)
doc.add_paragraph()   # space for physical signature

tbl = doc.add_table(rows=1, cols=2)
tbl.autofit = True
no_borders(tbl)

cl = tbl.cell(0, 0).paragraphs[0]
cl.alignment = L
set_spacing(cl, line_twips=LINE_REF, after_pt=0)
r = cl.add_run("दिनांक: ___/___/2026")
set_font(r)

cr = tbl.cell(0, 1).paragraphs[0]
cr.alignment = R
set_spacing(cr, line_twips=LINE_REF, after_pt=0)
r = cr.add_run("(प्रेमलता जैन)")
set_font(r)

# second row for designation
tbl.add_row()
no_borders(tbl)
tbl.cell(1, 0).paragraphs[0].text = ""
cr2 = tbl.cell(1, 1).paragraphs[0]
cr2.alignment = R
set_spacing(cr2, line_twips=LINE_REF, after_pt=0)
r2 = cr2.add_run("AAO, P.W.D. ज़ोन-II, उदयपुर")
set_font(r2)

# ── Save DOCX ─────────────────────────────────────────────────────────────────
for out_dir in [OUT_E, OUT_G]:
    path = os.path.join(out_dir, "MANJU_BAGHMAR_LETTER.docx")
    doc.save(path)
    print(f"DOCX → {path}  ({os.path.getsize(path):,} bytes)")

# ════════════════════════════════════════════════════════════════════════════
# PRINT-READY HTML  (A4, Mangal/Noto, B&W, sender right-aligned at top)
# ════════════════════════════════════════════════════════════════════════════
HTML = """\
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>मंजु बाघमार पत्र — प्रेमलता जैन</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet"/>
<style>
/* ── Page geometry ── */
@page {
  size: A4 portrait;
  margin: 19mm 19mm 15mm 19mm;
  @bottom-center { content: counter(page); font-size: 10pt; }
}

*, *::before, *::after { box-sizing: border-box; }

body {
  font-family: Mangal, "Noto Serif Devanagari", "Nirmala UI", Kokila, serif;
  font-size: 12pt;
  line-height: 1.5;
  color: #000;
  background: #fff;
  /* screen preview */
  max-width: 210mm;
  margin: 0 auto;
  padding: 19mm 19mm 15mm 19mm;
}

/* ── Utility ── */
p   { margin: 0 0 3pt 0; }
.r  { text-align: right; }
.ind { padding-left: 8mm; }
.gap4  { margin-bottom: 4pt; }
.gap8  { margin-bottom: 8pt; }
.gap10 { margin-bottom: 10pt; }
.gap16 { margin-bottom: 16pt; }
.gap20 { margin-bottom: 20pt; }
.bold  { font-weight: 700; }

/* numbered paragraph */
.np { display: flex; gap: 5mm; margin-bottom: 5pt; }
.np .n { min-width: 7mm; font-weight: 700; flex-shrink: 0; }
.np .t { flex: 1; }

/* signature row */
.sig-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-top: 4pt;
}
.sig-row .sig-r { text-align: right; }

/* print footer */
@media print {
  body { max-width: 100%; padding: 0; margin: 0; }
}
</style>
</head>
<body>

<!-- ══ SENDER — right-aligned at top (standing order) ══ -->
<p class="r">प्रेषक: श्रीमती प्रेमलता जैन</p>
<p class="r">अतिरिक्त सहायक प्रशासनिक अधिकारी</p>
<p class="r gap10">P.W.D. ज़ोन-II, उदयपुर</p>

<!-- ══ ADDRESSEE ══ -->
<p>सेवा में,</p>
<p class="ind">माननीय डॉ॰ मंजू बाघमार</p>
<p class="ind">राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),</p>
<p class="ind">महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,</p>
<p class="ind gap10">राजस्थान सरकार, जयपुर।</p>

<!-- ══ SUBJECT ══ -->
<p class="gap8">
  <span class="bold">विषय:-</span>
  प्रार्थी के विरुद्ध अधीशाषी अभियन्ता श्री अनिल खींची द्वारा
  दुर्व्यवहार की सम्यक् जाँच में विलम्ब — हस्तक्षेप बाबत।
</p>
  (1) प्रार्थिनी का दुर्व्यवहार से सम्बन्धित प्रस्तुत सम्पर्क-आवेदन
  दिनांक 07/12/2026 एवं
</p>
<p class="ind">
  (2) दिनांक 18/12/2026 की महिला समिति में प्रस्तुत ज्ञापन।
</p>
<p class="ind gap10">
  (3) उपरोक्त सुनवाई समिति की कार्यवाही के दुषित होने के सम्बन्ध में
  अधीक्षण अभियन्ता नु॰ नगर वृत को प्रस्तुत अभ्यावेदन दिनांक 22/12/2026।
</p>

<!-- ══ SALUTATION ══ -->
<p class="gap8">महोदया,</p>
<p class="gap8">संदर्भित विषय में पीड़िता का संक्षिप्त निवेदन निम्नानुसार है —</p>

<!-- ══ BODY PARA 1 ══ -->
<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">दिनांक 07/12/2026 को मेरे अधीशाषी अभियन्ता अनिल खींची द्वारा
  अनेक कक्ष में कतिपय स्टाफ के समक्ष दुर्व्यवहार किया गया। संभाग अधिकारी
  उदयपुर द्वारा इसी प्रकार की अन्य दुर्व्यवहार की घटना (जो कि जे॰एन॰ खण्ड,
  उदयपुर में मेरे पूर्व पदस्थापन से सम्बन्धित थी) के प्रकरण में बेईमानी
  बरतने के अनुभव को संज्ञान में लेते हुए, मैंने सम्पर्क पोर्टल से अनुतोष
  पाने एवं आरोपी अधिकारी को दण्डित करने के उद्देश्य से शिकायत दर्ज कराई।</div>
</div>

<!-- ══ BODY PARA 2 ══ -->
<div class="np gap8">
  <div class="n">2.</div>
  <div class="t">समिति प्रीमति मिश्रा व्यास महिला अत्याचार निवारण समिति,
  सा॰नि॰वि॰ संभाग प्रथम, उदयपुर ने दिनांक 18/12/2026 को 3:00 PM सुनवाई
  हेतु मुझे बुलाया था। किन्तु सुनवाई समिति के समक्ष आरोपी अधिकारी अपने
  समस्त स्टाफ के साथ (स्वयं को समिति ने नहीं बुलाया था) उपस्थित हो गए।
  समिति के समक्ष भी दुर्व्यवहार किया, मुझे नीचे दिखाया, अपमानित किया और
  समस्त कार्यवाही को मानो स्वयं सञ्चालित किया।</div>
</div>

<!-- ══ BODY PARA 3 ══ -->
<div class="np gap8">
  <div class="n">3.</div>
  <div class="t">उपरोक्त दुषित सुनवाई का सम्पूर्ण विवरण आवेदन सहित अधीक्षण
  अभियन्ता नगर वृत को अवगत कराते हुए सम्पर्क पोर्टल पर भी निवेदित किया।
  आधुनिक संसाधनों (विडियो रिकॉर्डिंग) की मदद से निष्पक्ष सुनवाई पुनः
  कराई जाये। कार्यवाही के दोषपूर्ण होने के विस्तृत साक्ष्य संलग्न पत्र
  में उल्लेखित हैं।</div>
</div>

<!-- ══ BODY PARA 4 ══ -->
<div class="np gap16">
  <div class="n">4.</div>
  <div class="t">माननीय उपमुख्यमंत्री एवं आपके होते हुए मेरी जैसी कर्मठ
  अनुशासनीय कार्मिक के साथ महिला होने के नाते हर जगह धकेले जाने को विवश
  होना पड़ रहा है। इसी कारण विषय आपके संज्ञान में लाने के लिए पीड़िता
  विवश है।</div>
</div>

<!-- ══ PRAYER HEADING ══ -->
<p class="gap8">प्रकरण में आपसे निवेदन निम्नानुसार है —</p>

<!-- ══ PRAYER 1 ══ -->
<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">संदर्भित दुर्व्यवहार के सम्बन्ध में जयपुर से, अथवा आप जैसा
  उचित समझें, वैसी निष्पक्ष कमेटी से जाँच कराकर मुझे उचित न्याय दिलाएं
  एवं आरोपित को दण्डित कराएं।</div>
</div>

<!-- ══ PRAYER 2 ══ -->
<div class="np gap16">
  <div class="n">2.</div>
  <div class="t">उदयपुर P.W.D. में तीन सक्षम एवं सक्रिय कार्यालय हैं किन्तु
  कोई भी सक्षम एवं सशक्त महिला अत्याचार निवारण समिति कार्यरत नहीं है।
  जो समिति है वह अप्रशिक्षित एवं अनुभवहीन है। ऐसी परिस्थितियों में इन
  महिला कार्मिकों के संरक्षण की उचित व्यवस्था नहीं है। आप हस्तक्षेप कर
  ऐसी व्यवस्था निर्मित कराएं ताकि भविष्य में कोई भी महिला कार्मिक पीड़ित
  न होवे और अनुतोष के लिए उसे दर-दर की ठोकरें खानी न पड़ें।</div>
</div>

<!-- ══ CLOSING ══ -->
<p class="gap20">मुझे आशा ही नहीं, पूर्ण विश्वास है कि आप इस प्रकरण में
हस्तक्षेप कर तत्काल राहत प्रदान करेंगी।</p>

<!-- ══ SIGNATURE ══ -->
<p class="r">प्रार्थिनी</p>
<br/><!-- space for physical signature -->
<div class="sig-row" style="margin-top:20pt;">
  <div class="sig-l">दिनांक: ___/___/2026</div>
  <div class="sig-r">
    (प्रेमलता जैन)<br/>
    AAO, P.W.D. ज़ोन-II, उदयपुर
  </div>
</div>

</body>
</html>
"""

for out_dir in [OUT_E, OUT_G]:
    path = os.path.join(out_dir, "MANJU_BAGHMAR_LETTER_PRINT.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"HTML → {path}  ({os.path.getsize(path):,} bytes)")

print("\nAll outputs written. Open the HTML in Chrome → Print → Save as PDF.")
