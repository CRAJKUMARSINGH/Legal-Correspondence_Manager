"""
gen_diya_kumari_letter.py
─────────────────────────
Second letter — P.W.D. महिला कर्मचारी संघ, उदयपुर
To: डॉ॰ दिया कुमारी, उपमुख्यमंत्री, राजस्थान सरकार

Standing orders (DESIGN.md / docx_standards.py):
  • A4 portrait, margins 19 mm (top/bot 15 mm)
  • Mangal 12 pt, line-spacing 15 pt exact, 0 pt para before
  • Colour: black on white only
  • Sender block: RIGHT-ALIGNED at top (always)
  • No running header; page number centred in footer
"""

import os, sys

OUT_E = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\MANJU BAGHMAR"
OUT_G = r"G:\Legal-Correspondence_Manager\OUTPUT\MANJU-BAGHMAR"
for d in [OUT_E, OUT_G]:
    os.makedirs(d, exist_ok=True)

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

# ── Constants ─────────────────────────────────────────────────────────────────
FONT     = "Mangal"
A4_W     = Inches(8.27)
A4_H     = Inches(11.69)
MAR      = Inches(0.748)   # 19 mm
MAR_BOT  = Inches(0.590)   # 15 mm
LINE_B   = 300             # 15 pt exact (body)
LINE_R   = 280             # 14 pt (ref/address)
ADDR_IND = Inches(0.315)   # 8 mm

# ── Helpers ───────────────────────────────────────────────────────────────────
def _rfonts(rPr, name):
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii","w:hAnsi","w:cs","w:eastAsia"):
        rf.set(qn(a), name)
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rPr.insert(0, rf)

def _sz(rPr, pt):
    v = str(int(pt*2))
    for tag in ("w:sz","w:szCs"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), v)
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
        rPr.append(el)

def sfont(run, pt=12, bold=False):
    run.font.name = FONT
    run.font.bold = bold
    rPr = run._r.get_or_add_rPr()
    _rfonts(rPr, FONT)
    _sz(rPr, pt)

def sspacing(para, line=LINE_B, before=0, after=3):
    pPr = para._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:spacing")):
        pPr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"),     str(line))
    sp.set(qn("w:lineRule"), "exact")
    sp.set(qn("w:before"),   str(int(before*20)))
    sp.set(qn("w:after"),    str(int(after*20)))
    pPr.append(sp)

def ap(doc, text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=False,
       pt=12, ind=None, after=3, line=LINE_B):
    para = doc.add_paragraph()
    para.alignment = align
    sspacing(para, line=line, after_pt=after if isinstance(after,float) else after)
    if ind:
        para.paragraph_format.left_indent = ind
    r = para.add_run(text)
    sfont(r, pt=pt, bold=bold)
    return para

def ap2(doc, runs, align=WD_ALIGN_PARAGRAPH.LEFT,
        ind=None, after=3, line=LINE_B):
    para = doc.add_paragraph()
    para.alignment = align
    sspacing(para, line=line, after=after)
    if ind:
        para.paragraph_format.left_indent = ind
    for text, bold in runs:
        r = para.add_run(text)
        sfont(r, pt=12, bold=bold)
    return para

def set_doc_defaults(doc):
    se = doc.styles.element
    dd = se.find(qn("w:docDefaults"))
    if dd is None:
        dd = OxmlElement("w:docDefaults"); se.insert(0, dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None:
        rpd = OxmlElement("w:rPrDefault"); dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr"); rpd.append(rpr)
    _rfonts(rpr, FONT); _sz(rpr, 12)

def add_footer(doc):
    sec = doc.sections[0]
    ft  = sec.footer
    ft.is_linked_to_previous = False
    fp  = ft.paragraphs[0] if ft.paragraphs else ft.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.clear()
    run = fp.add_run()
    sfont(run, pt=10)
    for tag, txt in [("begin",None),(None," PAGE "),("end",None)]:
        if tag:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), tag)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"),"preserve"); it.text = txt
            run._r.append(it)

def no_borders(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB  = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b = OxmlElement(f"w:{side}"); b.set(qn("w:val"),"none"); tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")):
                tcPr.remove(old)
            tcPr.append(tcB)

# ── Build DOCX ────────────────────────────────────────────────────────────────
doc = Document()
sec = doc.sections[0]
sec.page_width    = A4_W;  sec.page_height   = A4_H
sec.top_margin    = MAR;   sec.bottom_margin = MAR_BOT
sec.left_margin   = MAR;   sec.right_margin  = MAR
sec.header.is_linked_to_previous = False
for para in sec.header.paragraphs: para.text = ""
set_doc_defaults(doc)
add_footer(doc)

R = WD_ALIGN_PARAGRAPH.RIGHT
L = WD_ALIGN_PARAGRAPH.LEFT

# ════════════════════════════════════════════════════════════════════════════
# SENDER — right-aligned at top (standing order)
# ════════════════════════════════════════════════════════════════════════════
ap(doc, "प्रेषक: P.W.D. महिला कर्मचारी संघ,",    align=R, after=0, line=LINE_R)
ap(doc, "कार्यालय P.W.D., उदयपुर",               align=R, after=10, line=LINE_R)

# ════════════════════════════════════════════════════════════════════════════
# ADDRESSEE
# ════════════════════════════════════════════════════════════════════════════
ap(doc, "सेवा में,",                                           after=0, line=LINE_R)
ap(doc, "माननीय डॉ॰ दिया कुमारी",        ind=ADDR_IND,       after=0, line=LINE_R)
ap(doc, "उपमुख्यमंत्री,",                 ind=ADDR_IND,       after=0, line=LINE_R)
ap(doc, "राजस्थान सरकार,",               ind=ADDR_IND,       after=0, line=LINE_R)
ap(doc, "जयपुर।",                         ind=ADDR_IND,       after=10, line=LINE_R)

# ════════════════════════════════════════════════════════════════════════════
# SUBJECT
# ════════════════════════════════════════════════════════════════════════════
ap2(doc, [
    ("विषय:- ", True),
    ("P.W.D. संभाग उदयपुर में महिला कार्मिकों के उत्पीड़न एवं "
     "महिलाओं के प्रति न्यायाचरण — हस्तक्षेप बाबत।", False),
], after=6)

# ════════════════════════════════════════════════════════════════════════════
# SALUTATION
# ════════════════════════════════════════════════════════════════════════════
ap(doc, "महोदया,", after=4)
ap(doc, "विषयान्तर्गत हमारा निवेदन निम्नानुसार है —", after=6)

# ════════════════════════════════════════════════════════════════════════════
# BODY
# ════════════════════════════════════════════════════════════════════════════
body = [
    ("1.", "P.W.D. संभाग की प्रत्येक महिला कार्मिक, चाहे अधिकारी हो अथवा "
           "कर्मचारी, अपने कार्यालय के दैनंदिनी कार्यों में असहाय एवं विपरीत "
           "परिस्थितियों में कार्य करने को विवश है। आये दिन उन्हें पुरुष "
           "अधिकारियों द्वारा दुर्व्यवहार सहना पड़ता है। वे डर के कारण कोई "
           "सामूहिक शिकायत नहीं करतीं और कोर से लिखे में भी नहीं आतीं। "
           "संभागीय अधिकारियों एवं राज्यविधान में हमारे सांस्थानिक अधिकारों "
           "एवं सहभागिता के अधिकार का घोर हनन हो रहा है।"),

    ("2.", "इनमें से कोई भी बिना राजकीय कार्य सिद्ध किये अधिकारियों द्वारा "
           "घर आने के लिए सेवा में नहीं आई के लतड़-सुन कर अपने आप को "
           "समाप्त उन्हीं की दशा में रखती हैं। इन सब के लिए प्रशिक्षण — "
           "लेंडेन विशेष अभियान चलाकर हम सब के लिए महिला अत्याचार निवारण "
           "की जागरूकता की महती आवश्यकता है।"),

    ("3.", "P.W.D. के प्रत्येक कार्यालय में महिला कार्मिकों के लिए शौचालय तक "
           "की सुविधा उपलब्ध नहीं है। यह मूलभूत सुविधा का अभाव महिला "
           "कर्मचारियों के स्वास्थ्य एवं सम्मान दोनों पर प्रतिकूल प्रभाव डालता "
           "है। आपसे अनुरोध है कि समस्त P.W.D. कार्यालयों में तत्काल प्रभाव "
           "से पृथक महिला शौचालय की व्यवस्था कराई जाए।"),

    ("4.", "P.W.D. की महिला अत्याचार निवारण समिति की सुनवाई हेतु गठित समिति "
           "प्रशिक्षण एवं अनुभव से वंचित है जिससे किसी भी महिला की उचित "
           "सुनवाई की सम्भावना नहीं है। अतः प्रार्थना में अन्य विभागों के "
           "अधिकारियों की नामोचित एवं राजकार्य साबित छा घटन करवाने हेतु "
           "की आपसे प्रार्थना करते हैं।"),
]

for num, text in body:
    ap2(doc, [(num + "   ", True), (text, False)], after=5)

# ════════════════════════════════════════════════════════════════════════════
# PRAYER
# ════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
ap(doc,
   "माननीय दिया कुमारी जी के होते हुए आप के एवं उपस्थित रहे तो हमारी "
   "सुनवाई बाहर तब होगी — आपसे अनुरोध है कि इस प्रकरण में शीघ्र हस्तक्षेप "
   "कर तत्काल राहत प्रदान करें।",
   after=20)

# ════════════════════════════════════════════════════════════════════════════
# SIGNATURE
# ════════════════════════════════════════════════════════════════════════════
ap(doc, "प्रार्थिनी", align=R, after=0, line=LINE_R)
doc.add_paragraph()

tbl = doc.add_table(rows=2, cols=2)
tbl.autofit = True
no_borders(tbl)

# Row 1
cl0 = tbl.cell(0,0).paragraphs[0]
cl0.alignment = L; sspacing(cl0, line=LINE_R, after=0)
r = cl0.add_run("दिनांक: ___/___/2026"); sfont(r)

cr0 = tbl.cell(0,1).paragraphs[0]
cr0.alignment = R; sspacing(cr0, line=LINE_R, after=0)
r = cr0.add_run("P.W.D. महिला कर्मचारी संघ"); sfont(r)

# Row 2
tbl.cell(1,0).paragraphs[0].text = ""
cr1 = tbl.cell(1,1).paragraphs[0]
cr1.alignment = R; sspacing(cr1, line=LINE_R, after=0)
r = cr1.add_run("कार्यालय P.W.D., उदयपुर"); sfont(r)

# ── Save DOCX ─────────────────────────────────────────────────────────────────
for d in [OUT_E, OUT_G]:
    path = os.path.join(d, "DIYA_KUMARI_LETTER.docx")
    doc.save(path)
    print(f"DOCX → {path}  ({os.path.getsize(path):,} bytes)")

# ════════════════════════════════════════════════════════════════════════════
# PRINT-READY HTML
# ════════════════════════════════════════════════════════════════════════════
HTML = """\
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>दिया कुमारी पत्र — P.W.D. महिला कर्मचारी संघ</title>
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
  font-size: 12pt;
  line-height: 1.5;
  color: #000;
  background: #fff;
  max-width: 210mm;
  margin: 0 auto;
  padding: 19mm 19mm 15mm 19mm;
}
p   { margin: 0 0 3pt 0; }
.r  { text-align: right; }
.ind { padding-left: 8mm; }
.gap4  { margin-bottom: 4pt; }
.gap8  { margin-bottom: 8pt; }
.gap10 { margin-bottom: 10pt; }
.gap16 { margin-bottom: 16pt; }
.gap20 { margin-bottom: 20pt; }
.bold  { font-weight: 700; }
.np { display: flex; gap: 5mm; margin-bottom: 5pt; }
.np .n { min-width: 7mm; font-weight: 700; flex-shrink: 0; }
.np .t { flex: 1; text-align: justify; }
.sig-row { display: flex; justify-content: space-between; margin-top: 4pt; }
.sig-r { text-align: right; }
@media print { body { max-width: 100%; padding: 0; margin: 0; } }
</style>
</head>
<body>

<!-- ══ SENDER — right-aligned at top ══ -->
<p class="r">प्रेषक: P.W.D. महिला कर्मचारी संघ,</p>
<p class="r gap10">कार्यालय P.W.D., उदयपुर</p>

<!-- ══ ADDRESSEE ══ -->
<p>सेवा में,</p>
<p class="ind">माननीय डॉ॰ दिया कुमारी</p>
<p class="ind">उपमुख्यमंत्री,</p>
<p class="ind">राजस्थान सरकार,</p>
<p class="ind gap10">जयपुर।</p>

<!-- ══ SUBJECT ══ -->
<p class="gap8">
  <span class="bold">विषय:-</span>
  P.W.D. संभाग उदयपुर में महिला कार्मिकों के उत्पीड़न एवं
  महिलाओं के प्रति न्यायाचरण — हस्तक्षेप बाबत।
</p>

<!-- ══ SALUTATION ══ -->
<p class="gap8">महोदया,</p>
<p class="gap8">विषयान्तर्गत हमारा निवेदन निम्नानुसार है —</p>

<!-- ══ PARA 1 ══ -->
<div class="np gap8">
  <div class="n">1.</div>
  <div class="t">P.W.D. संभाग की प्रत्येक महिला कार्मिक, चाहे अधिकारी हो
  अथवा कर्मचारी, अपने कार्यालय के दैनंदिनी कार्यों में असहाय एवं विपरीत
  परिस्थितियों में कार्य करने को विवश है। आये दिन उन्हें पुरुष अधिकारियों
  द्वारा दुर्व्यवहार सहना पड़ता है। वे डर के कारण कोई सामूहिक शिकायत नहीं
  करतीं और लिखित रूप में भी नहीं आतीं। संभागीय अधिकारियों एवं राज्यविधान
  में हमारे सांस्थानिक अधिकारों एवं सहभागिता के अधिकार का घोर हनन
  हो रहा है।</div>
</div>

<!-- ══ PARA 2 ══ -->
<div class="np gap8">
  <div class="n">2.</div>
  <div class="t">इनमें से कोई भी बिना राजकीय कार्य सिद्ध किये अधिकारियों
  द्वारा घर आने के लिए सेवा में नहीं आई — के लतड़-सुन कर अपने आप को
  उन्हीं की दशा में रखती हैं। इन सब के लिए विशेष प्रशिक्षण अभियान
  चलाकर महिला अत्याचार निवारण की जागरूकता की महती आवश्यकता है।</div>
</div>

<!-- ══ PARA 3 — toilet facilities (new point) ══ -->
<div class="np gap8">
  <div class="n">3.</div>
  <div class="t">P.W.D. के प्रत्येक कार्यालय में महिला कार्मिकों के लिए
  <span class="bold">शौचालय तक की सुविधा उपलब्ध नहीं है।</span>
  यह मूलभूत सुविधा का अभाव महिला कर्मचारियों के स्वास्थ्य एवं सम्मान
  दोनों पर प्रतिकूल प्रभाव डालता है। आपसे अनुरोध है कि समस्त P.W.D.
  कार्यालयों में तत्काल प्रभाव से पृथक महिला शौचालय की व्यवस्था कराई
  जाए।</div>
</div>

<!-- ══ PARA 4 ══ -->
<div class="np gap16">
  <div class="n">4.</div>
  <div class="t">P.W.D. की महिला अत्याचार निवारण समिति प्रशिक्षण एवं
  अनुभव से वंचित है, जिससे किसी भी महिला की उचित सुनवाई की सम्भावना
  नहीं है। अतः अन्य विभागों के अधिकारियों की नामोचित एवं विधिसम्मत
  समिति गठन करवाने हेतु आपसे प्रार्थना करते हैं।</div>
</div>

<!-- ══ PRAYER / CLOSING ══ -->
<p class="gap20">माननीय डॉ॰ दिया कुमारी जी के होते हुए आपके एवं हम उपस्थित
रहें तो हमारी सुनवाई अवश्य होगी। अतः इस प्रकरण में शीघ्र हस्तक्षेप कर
तत्काल राहत प्रदान करने की कृपा करें।</p>

<!-- ══ SIGNATURE ══ -->
<p class="r">प्रार्थिनी</p>
<br/>
<div class="sig-row" style="margin-top:20pt;">
  <div class="sig-l">दिनांक: ___/___/2026</div>
  <div class="sig-r">
    P.W.D. महिला कर्मचारी संघ<br/>
    कार्यालय P.W.D., उदयपुर
  </div>
</div>

</body>
</html>
"""

for d in [OUT_E, OUT_G]:
    path = os.path.join(d, "DIYA_KUMARI_LETTER_PRINT.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"HTML → {path}  ({os.path.getsize(path):,} bytes)")

print("\nAll outputs written.")
