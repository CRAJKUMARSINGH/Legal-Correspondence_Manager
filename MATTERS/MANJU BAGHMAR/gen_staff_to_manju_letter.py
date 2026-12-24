# -*- coding: utf-8 -*-
# gen_staff_to_manju_letter.py
# STANDING ORDERS: A4, 20mm all sides, Mangal 12pt, justified,
# NO header, NO footer, NO page number. Sender right-aligned top. DOCX+PDF only.
import os, sys, subprocess, time

OUT_E = r"E:\Rajkumar\Legal-Correspondence_Manager\MATTERS\MANJU BAGHMAR"
OUT_DIRS = [OUT_E]
_G = r"G:\Legal-Correspondence_Manager\OUTPUT\MANJU-BAGHMAR"
if os.path.exists("G:\\"):
    os.makedirs(_G, exist_ok=True)
    OUT_DIRS.append(_G)
os.makedirs(OUT_E, exist_ok=True)

try:
    from docx import Document
    from docx.shared import Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document
    from docx.shared import Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

FONT = "Mangal"
A4_W = Mm(210); A4_H = Mm(297); MAR = Mm(20)
LB = 300; LR = 280; AI = Mm(8)
JUST  = WD_ALIGN_PARAGRAPH.JUSTIFY
RIGHT = WD_ALIGN_PARAGRAPH.RIGHT
LEFT  = WD_ALIGN_PARAGRAPH.LEFT

def _rf(rPr, name):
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

def sf(run, pt=12, bold=False):
    run.font.name = FONT; run.font.bold = bold
    rPr = run._r.get_or_add_rPr(); _rf(rPr, FONT); _sz(rPr, pt)

def ss(para, line=300, before=0, after=3):
    pPr = para._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:spacing")): pPr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"), str(line)); sp.set(qn("w:lineRule"), "exact")
    sp.set(qn("w:before"), str(int(before*20))); sp.set(qn("w:after"), str(int(after*20)))
    pPr.append(sp)

def defaults(doc):
    se = doc.styles.element
    dd = se.find(qn("w:docDefaults"))
    if dd is None: dd = OxmlElement("w:docDefaults"); se.insert(0, dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None: rpd = OxmlElement("w:rPrDefault"); dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None: rpr = OxmlElement("w:rPr"); rpd.append(rpr)
    _rf(rpr, FONT); _sz(rpr, 12)

def clear_hf(doc):
    sec = doc.sections[0]
    for hf in (sec.header, sec.footer):
        hf.is_linked_to_previous = False
        for p in hf.paragraphs: p.clear()

def ap(doc, text, align=JUST, bold=False, pt=12, ind=None, after=3, line=300):
    p = doc.add_paragraph(); p.alignment = align; ss(p, line=line, after=after)
    if ind: p.paragraph_format.left_indent = ind
    r = p.add_run(text); sf(r, pt=pt, bold=bold); return p

def ap2(doc, runs, align=JUST, ind=None, after=3, line=300):
    p = doc.add_paragraph(); p.alignment = align; ss(p, line=line, after=after)
    if ind: p.paragraph_format.left_indent = ind
    for text, bold in runs:
        r = p.add_run(text); sf(r, bold=bold)
    return p

def nb(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b = OxmlElement(f"w:{side}"); b.set(qn("w:val"), "none"); tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")): tcPr.remove(old)
            tcPr.append(tcB)

# ── BUILD ──────────────────────────────────────────────────────────────────────
doc = Document()
sec = doc.sections[0]
sec.page_width = A4_W; sec.page_height = A4_H
sec.top_margin = MAR; sec.bottom_margin = MAR
sec.left_margin = MAR; sec.right_margin = MAR
defaults(doc); clear_hf(doc)

# SENDER
ap(doc, "प्रेषक: P.W.D. महिला कर्मचारी संघ,",    align=RIGHT, after=0, line=LR)
ap(doc, "कार्यालय P.W.D., उदयपुर",               align=RIGHT, after=10, line=LR)

# ADDRESSEE
ap(doc, "सेवा में,",                                             align=LEFT, after=0, line=LR)
ap(doc, "माननीय डॉ॰ मंजू बाघमार",               align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "राज्य मंत्री, सार्वजनिक निर्माण विभाग (PWD),", align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "महिला बाल विकास विभाग एवं बाल अधिकारिता विभाग,", align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "राजस्थान सरकार, जयपुर।",               align=LEFT, ind=AI, after=10, line=LR)

# SUBJECT
ap2(doc, [("विषय:- ", True), (
    "P.W.D. संभाग उदयपुर में महिला कार्मिकों के उत्पीड़न, "
    "अपेक्षित सुविधाओं के अभाव एवं महिलाओं के प्रति न्यायाचरण "
    "\u2014 हस्तक्षेप बाबत।", False)], after=8)

# SALUTATION
ap(doc, "महोदया,",                                              align=LEFT, after=4)
ap(doc, "विषयान्तर्गत हमारा संक्षिप्त निवेदन निम्नानुसार है \u2014", align=LEFT, after=6)

# BODY PARAGRAPHS
bp = [
    ("1.",
     "संभाग के समस्त कार्यालयों में महिला कार्मिकों को दैनंदिनी "
     "कार्य का कोई आवंटन नहीं किया जाता। अधिकारियों द्वारा उनके "
     "अनुभव एवं दक्षता को सम्पूर्णतः नज़रअंदाज़ किया जाता है \u2014 "
     "इस पूर्वाग्रह के साथ कि सबकी सब निकम्मी हैं। यह व्यवहार "
     "अत्यंत अपमानजनक है और हम सबमें गहरी हीनभावना उत्पन्न करता "
     "है। आये दिन पुरुष अधिकारियों द्वारा दुर्व्यवहार सहना पड़ता "
     "है। यह समान व्यवहार समस्त कार्यालयों में एकसमान रूप से "
     "व्याप्त है। डर के कारण वे कोई सामूहिक शिकायत नहीं करतीं "
     "और लिखित रूप में भी नहीं आतीं। संभागीय अधिकारियों द्वारा "
     "हमारे सांस्थानिक अधिकारों एवं सहभागिता के अधिकार का घोर "
     "हनन हो रहा है।"),

    ("2.",
     "इनमें से कोई भी बिना राजकीय कार्य सिद्ध किये अधिकारियों की "
     "प्रताड़ना सहन कर अपने आप को उन्हीं की दशा में सीमित रखती "
     "हैं। इन सब के लिए विशेष प्रशिक्षण अभियान चलाकर महिला "
     "अत्याचार निवारण की जागरूकता की महती आवश्यकता है।"),

    ("3.",
     "P.W.D. के अधिकांश कार्यालयों में महिला कार्मिकों के लिए "
     "शौचालय तक की सुविधा उपलब्ध नहीं है, और जहाँ हैं वहाँ उनका "
     "रख-रखाव अनियमित एवं स्तरहीन है। यह मूलभूत सुविधा का अभाव "
     "महिला कर्मचारियों के स्वास्थ्य एवं सम्मान दोनों पर "
     "प्रतिकूल प्रभाव डालता है। समस्त P.W.D. कार्यालयों में "
     "तत्काल प्रभाव से पृथक महिला शौचालय की व्यवस्था तथा उनका "
     "नियमित एवं स्तरीय रख-रखाव सुनिश्चित किया जाए।"),

    ("4.",
     "महिला अत्याचार निवारण समिति की सुनवाई हेतु गठित समिति "
     "निष्क्रिय, अप्रशिक्षित एवं अनुभवहीन है, जिससे किसी भी "
     "महिला की उचित सुनवाई एवं अनुतोष प्राप्त होने की सम्भावना "
     "नहीं है। अतः अन्य विभागों के अधिकारियों की नामोचित एवं "
     "विधिसम्मत समिति गठन करवाने हेतु आपसे प्रार्थना करते हैं।"),
]

for num, text in bp:
    ap2(doc, [(num + "   ", True), (text, False)], align=JUST, after=5)

doc.add_paragraph()
ap(doc,
   "आपके निर्देश उपरांत महिला कार्मिकों को कार्य आवंटन एवं प्रशिक्षण में "
   "हुई प्रगति की समीक्षा नियमित रूप से करने हेतु जयपुर के किन्हीं अधिकारी "
   "को आदेशित करावेंगी तो आपकी महती कृपा होगी।",
   align=JUST, after=10)

# ── PAGE BREAK — last para + signature on page 2 ─────────────────────────────
pb = doc.add_paragraph()
pb_run = pb.add_run()
br = OxmlElement("w:br")
br.set(qn("w:type"), "page")
pb_run._r.append(br)

ap(doc,
   "आपके एवं माननीय उपमुख्यमंत्री दिया कुमारी जी के होते हुए "
   "हमारी सुनवाई नहीं होगी तो कब होगी? अतः इस प्रकरण में "
   "शीघ्र हस्तक्षेप कर तत्काल राहत प्रदान करने की कृपा करें।",
   align=JUST, after=20)

ap(doc, "प्रार्थिनी", align=RIGHT, after=0, line=LR)

doc.add_paragraph()
tbl = doc.add_table(rows=2, cols=2); tbl.autofit = True; nb(tbl)
r0l = tbl.cell(0,0).paragraphs[0]; r0l.alignment = LEFT
ss(r0l, line=LR, after=0); sf(r0l.add_run("दिनांक: 24/12/2026"))
r0r = tbl.cell(0,1).paragraphs[0]; r0r.alignment = RIGHT
ss(r0r, line=LR, after=0); sf(r0r.add_run("P.W.D. महिला कर्मचारी संघ"))
tbl.cell(1,0).paragraphs[0].text = ""
r1r = tbl.cell(1,1).paragraphs[0]; r1r.alignment = RIGHT
ss(r1r, line=LR, after=0); sf(r1r.add_run("कार्यालय P.W.D., उदयपुर"))
nb(tbl)

# SAVE DOCX
for d in OUT_DIRS:
    path = os.path.join(d, "STAFF_TO_MANJU_LETTER.docx")
    doc.save(path)
    print(f"DOCX -> {path}  ({os.path.getsize(path):,} bytes)")

# ── PDF via Chrome headless ────────────────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="hi"><head><meta charset="UTF-8"/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet"/>
<style>
@page{size:A4 portrait;margin:20mm;}
*{box-sizing:border-box;}
body{font-family:Mangal,"Noto Serif Devanagari","Nirmala UI",Kokila,serif;font-size:12pt;line-height:1.5;color:#000;background:#fff;margin:0;padding:0;}
p{margin:0 0 3pt 0;text-align:justify;}
.r{text-align:right;}.l{text-align:left;}.ind{padding-left:8mm;}
.g8{margin-bottom:8pt;}.g10{margin-bottom:10pt;}.g16{margin-bottom:16pt;}.g20{margin-bottom:20pt;}
b{font-weight:700;}
.np{display:flex;gap:5mm;margin-bottom:5pt;}
.np .n{min-width:7mm;font-weight:700;flex-shrink:0;}
.np .t{flex:1;text-align:justify;}
.sr{display:flex;justify-content:space-between;margin-top:20pt;}
.srr{text-align:right;}
</style></head><body>

<p class="r">&#x092a;&#x094d;&#x0930;&#x0947;&#x0937;&#x0915;: P.W.D. &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x0930;&#x094d;&#x092e;&#x091a;&#x093e;&#x0930;&#x0940; &#x0938;&#x0902;&#x0918;,</p>
<p class="r g10">&#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f; P.W.D., &#x0909;&#x0926;&#x092f;&#x092a;&#x0941;&#x0930;</p>

<p class="l">&#x0938;&#x0947;&#x0935;&#x093e; &#x092e;&#x0947;&#x0902;,</p>
<p class="l ind">&#x092e;&#x093e;&#x0928;&#x0928;&#x0940;&#x092f; &#x0921;&#x0949;&#x0970; &#x092e;&#x0902;&#x091c;&#x0942; &#x092c;&#x093e;&#x0918;&#x092e;&#x093e;&#x0930;</p>
<p class="l ind">&#x0930;&#x093e;&#x091c;&#x094d;&#x092f; &#x092e;&#x0902;&#x0924;&#x094d;&#x0930;&#x0940;, &#x0938;&#x093e;&#x0930;&#x094d;&#x0935;&#x091c;&#x0928;&#x093f;&#x0915; &#x0928;&#x093f;&#x0930;&#x094d;&#x092e;&#x093e;&#x0923; &#x0935;&#x093f;&#x092d;&#x093e;&#x0917; (PWD),</p>
<p class="l ind">&#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x092c;&#x093e;&#x0932; &#x0935;&#x093f;&#x0915;&#x093e;&#x0938; &#x0935;&#x093f;&#x092d;&#x093e;&#x0917; &#x090f;&#x0935;&#x0902; &#x092c;&#x093e;&#x0932; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x0924;&#x093e; &#x0935;&#x093f;&#x092d;&#x093e;&#x0917;,</p>
<p class="l ind g10">&#x0930;&#x093e;&#x091c;&#x0938;&#x094d;&#x0925;&#x093e;&#x0928; &#x0938;&#x0930;&#x0915;&#x093e;&#x0930;, &#x091c;&#x092f;&#x092a;&#x0941;&#x0930;&#x0964;</p>

<p class="g8"><b>&#x0935;&#x093f;&#x0937;&#x092f;:-</b> P.W.D. &#x0938;&#x0902;&#x092d;&#x093e;&#x0917; &#x0909;&#x0926;&#x092f;&#x092a;&#x0941;&#x0930; &#x092e;&#x0947;&#x0902; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;&#x094b;&#x0902; &#x0915;&#x0947; &#x0909;&#x0924;&#x094d;&#x092a;&#x0940;&#x0921;&#x093c;&#x0928;, &#x0905;&#x092a;&#x0947;&#x0915;&#x094d;&#x0937;&#x093f;&#x0924; &#x0938;&#x0941;&#x0935;&#x093f;&#x0927;&#x093e;&#x0913;&#x0902; &#x0915;&#x0947; &#x0905;&#x092d;&#x093e;&#x0935; &#x090f;&#x0935;&#x0902; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e;&#x0913;&#x0902; &#x0915;&#x0947; &#x092a;&#x094d;&#x0930;&#x0924;&#x093f; &#x0928;&#x094d;&#x092f;&#x093e;&#x092f;&#x093e;&#x091a;&#x0930;&#x0923; &#x2014; &#x0939;&#x0938;&#x094d;&#x0924;&#x0915;&#x094d;&#x0937;&#x0947;&#x092a; &#x092c;&#x093e;&#x092c;&#x0924;&#x0964;</p>

<p class="l g8">&#x092e;&#x0939;&#x094b;&#x0926;&#x092f;&#x093e;,</p>
<p class="l g8">&#x0935;&#x093f;&#x0937;&#x092f;&#x093e;&#x0928;&#x094d;&#x0924;&#x0930;&#x094d;&#x0917;&#x0924; &#x0939;&#x092e;&#x093e;&#x0930;&#x093e; &#x0938;&#x0902;&#x0915;&#x094d;&#x0937;&#x093f;&#x092a;&#x094d;&#x0924; &#x0928;&#x093f;&#x0935;&#x0947;&#x0926;&#x0928; &#x0928;&#x093f;&#x092e;&#x094d;&#x0928;&#x093e;&#x0928;&#x0941;&#x0938;&#x093e;&#x0930; &#x0939;&#x0948; &#x2014;</p>

<div class="np g8"><div class="n">1.</div><div class="t">
&#x0938;&#x0902;&#x092d;&#x093e;&#x0917; &#x0915;&#x0947; &#x0938;&#x092e;&#x0938;&#x094d;&#x0924; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;&#x094b;&#x0902; &#x0915;&#x094b; &#x0926;&#x0948;&#x0928;&#x0902;&#x0926;&#x093f;&#x0928;&#x0940; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f; &#x0915;&#x093e; &#x0915;&#x094b;&#x0908; &#x0906;&#x0935;&#x0902;&#x091f;&#x0928; &#x0928;&#x0939;&#x0940;&#x0902; &#x0915;&#x093f;&#x092f;&#x093e; &#x091c;&#x093e;&#x0924;&#x093e;&#x0964; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0926;&#x094d;&#x0935;&#x093e;&#x0930;&#x093e; &#x0909;&#x0928;&#x0915;&#x0947; &#x0905;&#x0928;&#x0941;&#x092d;&#x0935; &#x090f;&#x0935;&#x0902; &#x0926;&#x0915;&#x094d;&#x0937;&#x0924;&#x093e; &#x0915;&#x094b; &#x0938;&#x092e;&#x094d;&#x092a;&#x0942;&#x0930;&#x094d;&#x0923;&#x0924;&#x0903; &#x0928;&#x091c;&#x093c;&#x0930;&#x0905;&#x0902;&#x0926;&#x093e;&#x091c;&#x093c; &#x0915;&#x093f;&#x092f;&#x093e; &#x091c;&#x093e;&#x0924;&#x093e; &#x0939;&#x0948; &#x2014; &#x0907;&#x0938; &#x092a;&#x0942;&#x0930;&#x094d;&#x0935;&#x093e;&#x0917;&#x094d;&#x0930;&#x0939; &#x0915;&#x0947; &#x0938;&#x093e;&#x0925; &#x0915;&#x093f; &#x0938;&#x092c;&#x0915;&#x0940; &#x0938;&#x092c; &#x0928;&#x093f;&#x0915;&#x092e;&#x094d;&#x092e;&#x0940; &#x0939;&#x0948;&#x0902;&#x0964; &#x092f;&#x0939; &#x0935;&#x094d;&#x092f;&#x0935;&#x0939;&#x093e;&#x0930; &#x0905;&#x0924;&#x094d;&#x092f;&#x0902;&#x0924; &#x0905;&#x092a;&#x092e;&#x093e;&#x0928;&#x091c;&#x0928;&#x0915; &#x0939;&#x0948; &#x0914;&#x0930; &#x0939;&#x092e; &#x0938;&#x092c;&#x092e;&#x0947;&#x0902; &#x0917;&#x0939;&#x0930;&#x0940; &#x0939;&#x0940;&#x0928;&#x092d;&#x093e;&#x0935;&#x0928;&#x093e; &#x0909;&#x0924;&#x094d;&#x092a;&#x0928;&#x094d;&#x0928; &#x0915;&#x0930;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964; &#x0906;&#x092f;&#x0947; &#x0926;&#x093f;&#x0928; &#x092a;&#x0941;&#x0930;&#x0941;&#x0937; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0926;&#x094d;&#x0935;&#x093e;&#x0930;&#x093e; &#x0926;&#x0941;&#x0930;&#x094d;&#x0935;&#x094d;&#x092f;&#x0935;&#x0939;&#x093e;&#x0930; &#x0938;&#x0939;&#x0928;&#x093e; &#x092a;&#x0921;&#x093c;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964; &#x092f;&#x0939; &#x0938;&#x092e;&#x093e;&#x0928; &#x0935;&#x094d;&#x092f;&#x0935;&#x0939;&#x093e;&#x0930; &#x0938;&#x092e;&#x0938;&#x094d;&#x0924; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x090f;&#x0915;&#x0938;&#x092e;&#x093e;&#x0928; &#x0930;&#x0942;&#x092a; &#x0938;&#x0947; &#x0935;&#x094d;&#x092f;&#x093e;&#x092a;&#x094d;&#x0924; &#x0939;&#x0948;&#x0964; &#x0921;&#x0930; &#x0915;&#x0947; &#x0915;&#x093e;&#x0930;&#x0923; &#x0935;&#x0947; &#x0915;&#x094b;&#x0908; &#x0938;&#x093e;&#x092e;&#x0942;&#x0939;&#x093f;&#x0915; &#x0936;&#x093f;&#x0915;&#x093e;&#x092f;&#x0924; &#x0928;&#x0939;&#x0940;&#x0902; &#x0915;&#x0930;&#x0924;&#x0940;&#x0902; &#x0914;&#x0930; &#x0932;&#x093f;&#x0916;&#x093f;&#x0924; &#x0930;&#x0942;&#x092a; &#x092e;&#x0947;&#x0902; &#x092d;&#x0940; &#x0928;&#x0939;&#x0940;&#x0902; &#x0906;&#x0924;&#x0940;&#x0902;&#x0964; &#x0938;&#x0902;&#x092d;&#x093e;&#x0917;&#x0940;&#x092f; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0926;&#x094d;&#x0935;&#x093e;&#x0930;&#x093e; &#x0939;&#x092e;&#x093e;&#x0930;&#x0947; &#x0938;&#x093e;&#x0902;&#x0938;&#x094d;&#x0925;&#x093e;&#x0928;&#x093f;&#x0915; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x094b;&#x0902; &#x090f;&#x0935;&#x0902; &#x0938;&#x0939;&#x092d;&#x093e;&#x0917;&#x093f;&#x0924;&#x093e; &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930; &#x0915;&#x093e; &#x0918;&#x094b;&#x0930; &#x0939;&#x0928;&#x0928; &#x0939;&#x094b; &#x0930;&#x0939;&#x093e; &#x0939;&#x0948;&#x0964;
</div></div>

<div class="np g8"><div class="n">2.</div><div class="t">&#x0907;&#x0928;&#x092e;&#x0947;&#x0902; &#x0938;&#x0947; &#x0915;&#x094b;&#x0908; &#x092d;&#x0940; &#x092c;&#x093f;&#x0928;&#x093e; &#x0930;&#x093e;&#x091c;&#x0915;&#x0940;&#x092f; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f; &#x0938;&#x093f;&#x0926;&#x094d;&#x0927; &#x0915;&#x093f;&#x090f; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0915;&#x0940; &#x092a;&#x094d;&#x0930;&#x0924;&#x093e;&#x0921;&#x093c;&#x0928;&#x093e; &#x0938;&#x0939;&#x0928; &#x0915;&#x0930; &#x0905;&#x092a;&#x0928;&#x0947; &#x0906;&#x092a; &#x0915;&#x094b; &#x0909;&#x0928;&#x094d;&#x0939;&#x0940;&#x0902; &#x0915;&#x0940; &#x0926;&#x0936;&#x093e; &#x092e;&#x0947;&#x0902; &#x0938;&#x0940;&#x092e;&#x093f;&#x0924; &#x0930;&#x0916;&#x0924;&#x0940; &#x0939;&#x0948;&#x0902;&#x0964; &#x0907;&#x0928; &#x0938;&#x092c; &#x0915;&#x0947; &#x0932;&#x093f;&#x090f; &#x0935;&#x093f;&#x0936;&#x0947;&#x0937; &#x092a;&#x094d;&#x0930;&#x0936;&#x093f;&#x0915;&#x094d;&#x0937;&#x0923; &#x0905;&#x092d;&#x093f;&#x092f;&#x093e;&#x0928; &#x091a;&#x0932;&#x093e;&#x0915;&#x0930; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0905;&#x0924;&#x094d;&#x092f;&#x093e;&#x091a;&#x093e;&#x0930; &#x0928;&#x093f;&#x0935;&#x093e;&#x0930;&#x0923; &#x0915;&#x0940; &#x091c;&#x093e;&#x0917;&#x0930;&#x0942;&#x0915;&#x0924;&#x093e; &#x0915;&#x0940; &#x092e;&#x0939;&#x0924;&#x0940; &#x0906;&#x0935;&#x0936;&#x094d;&#x092f;&#x0915;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964;</div></div>

<div class="np g8"><div class="n">3.</div><div class="t">P.W.D. &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0902;&#x0936; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;&#x094b;&#x0902; &#x0915;&#x0947; &#x0932;&#x093f;&#x090f; &#x0936;&#x094c;&#x091a;&#x093e;&#x0932;&#x092f; &#x0924;&#x0915; &#x0915;&#x0940; &#x0938;&#x0941;&#x0935;&#x093f;&#x0927;&#x093e; &#x0909;&#x092a;&#x0932;&#x092c;&#x094d;&#x0927; &#x0928;&#x0939;&#x0940;&#x0902; &#x0939;&#x0948;, &#x0914;&#x0930; &#x091c;&#x0939;&#x093e;&#x0901; &#x0939;&#x0948;&#x0902; &#x0935;&#x0939;&#x093e;&#x0901; &#x0909;&#x0928;&#x0915;&#x093e; &#x0930;&#x0916;-&#x0930;&#x0916;&#x093e;&#x0935; &#x0905;&#x0928;&#x093f;&#x092f;&#x092e;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0938;&#x094d;&#x0924;&#x0930;&#x0939;&#x0940;&#x0928; &#x0939;&#x0948;&#x0964; &#x0938;&#x092e;&#x0938;&#x094d;&#x0924; P.W.D. &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x0924;&#x0924;&#x094d;&#x0915;&#x093e;&#x0932; &#x092a;&#x094d;&#x0930;&#x092d;&#x093e;&#x0935; &#x0938;&#x0947; &#x092a;&#x0943;&#x0925;&#x0915; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0936;&#x094c;&#x091a;&#x093e;&#x0932;&#x092f; &#x0915;&#x0940; &#x0935;&#x094d;&#x092f;&#x0935;&#x0938;&#x094d;&#x0925;&#x093e; &#x0924;&#x0925;&#x093e; &#x0909;&#x0928;&#x0915;&#x093e; &#x0928;&#x093f;&#x092f;&#x092e;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0938;&#x094d;&#x0924;&#x0930;&#x0940;&#x092f; &#x0930;&#x0916;-&#x0930;&#x0916;&#x093e;&#x0935; &#x0938;&#x0941;&#x0928;&#x093f;&#x0936;&#x094d;&#x091a;&#x093f;&#x0924; &#x0915;&#x093f;&#x092f;&#x093e; &#x091c;&#x093e;&#x090f;&#x0964;</div></div>

<div class="np g16"><div class="n">4.</div><div class="t">&#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0905;&#x0924;&#x094d;&#x092f;&#x093e;&#x091a;&#x093e;&#x0930; &#x0928;&#x093f;&#x0935;&#x093e;&#x0930;&#x0923; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0915;&#x0940; &#x0938;&#x0941;&#x0928;&#x0935;&#x093e;&#x0908; &#x0939;&#x0947;&#x0924;&#x0941; &#x0917;&#x0920;&#x093f;&#x0924; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0928;&#x093f;&#x0937;&#x094d;&#x0915;&#x094d;&#x0930;&#x093f;&#x092f;, &#x0905;&#x092a;&#x094d;&#x0930;&#x0936;&#x093f;&#x0915;&#x094d;&#x0937;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0905;&#x0928;&#x0941;&#x092d;&#x0935;&#x0939;&#x0940;&#x0928; &#x0939;&#x0948;&#x0964; &#x0905;&#x0924;&#x0903; &#x0905;&#x0928;&#x094d;&#x092f; &#x0935;&#x093f;&#x092d;&#x093e;&#x0917;&#x094b;&#x0902; &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0915;&#x0940; &#x0928;&#x093e;&#x092e;&#x094b;&#x091a;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0935;&#x093f;&#x0927;&#x093f;&#x0938;&#x092e;&#x094d;&#x092e;&#x0924; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0917;&#x0920;&#x0928; &#x0915;&#x0930;&#x0935;&#x093e;&#x0928;&#x0947; &#x0939;&#x0947;&#x0924;&#x0941; &#x0906;&#x092a;&#x0938;&#x0947; &#x092a;&#x094d;&#x0930;&#x093e;&#x0930;&#x094d;&#x0925;&#x0928;&#x093e; &#x0915;&#x0930;&#x0924;&#x0947; &#x0939;&#x0948;&#x0902;&#x0964;</div></div>

<p class="g10">&#x0906;&#x092a;&#x0915;&#x0947; &#x0928;&#x093f;&#x0930;&#x094d;&#x0926;&#x0947;&#x0936; &#x0909;&#x092a;&#x0930;&#x093e;&#x0902;&#x0924; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;&#x094b;&#x0902; &#x0915;&#x094b; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f; &#x0906;&#x0935;&#x0902;&#x091f;&#x0928; &#x090f;&#x0935;&#x0902; &#x092a;&#x094d;&#x0930;&#x0936;&#x093f;&#x0915;&#x094d;&#x0937;&#x0923; &#x092e;&#x0947;&#x0902; &#x0939;&#x0941;&#x0908; &#x092a;&#x094d;&#x0930;&#x0917;&#x0924;&#x093f; &#x0915;&#x0940; &#x0938;&#x092e;&#x0940;&#x0915;&#x094d;&#x0937;&#x093e; &#x0928;&#x093f;&#x092f;&#x092e;&#x093f;&#x0924; &#x0930;&#x0942;&#x092a; &#x0938;&#x0947; &#x0915;&#x0930;&#x0928;&#x0947; &#x0939;&#x0947;&#x0924;&#x0941; &#x091c;&#x092f;&#x092a;&#x0941;&#x0930; &#x0915;&#x0947; &#x0915;&#x093f;&#x0928;&#x094d;&#x0939;&#x0940;&#x0902; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x0940; &#x0915;&#x094b; &#x0906;&#x0926;&#x0947;&#x0936;&#x093f;&#x0924; &#x0915;&#x0930;&#x093e;&#x0935;&#x0947;&#x0902;&#x0917;&#x0940; &#x0924;&#x094b; &#x0906;&#x092a;&#x0915;&#x0940; &#x092e;&#x0939;&#x0924;&#x0940; &#x0915;&#x0943;&#x092a;&#x093e; &#x0939;&#x094b;&#x0917;&#x0940;&#x0964;</p>

<p class="g20" style="page-break-before:always;">&#x0906;&#x092a;&#x0915;&#x0947; &#x090f;&#x0935;&#x0902; &#x092e;&#x093e;&#x0928;&#x0928;&#x0940;&#x092f; &#x0909;&#x092a;&#x092e;&#x0941;&#x0916;&#x094d;&#x092f;&#x092e;&#x0902;&#x0924;&#x094d;&#x0930;&#x0940; &#x0926;&#x093f;&#x092f;&#x093e; &#x0915;&#x0941;&#x092e;&#x093e;&#x0930;&#x0940; &#x091c;&#x0940; &#x0915;&#x0947; &#x0939;&#x094b;&#x0924;&#x0947; &#x0939;&#x0941;&#x090f; &#x0939;&#x092e;&#x093e;&#x0930;&#x0940; &#x0938;&#x0941;&#x0928;&#x0935;&#x093e;&#x0908; &#x0928;&#x0939;&#x0940;&#x0902; &#x0939;&#x094b;&#x0917;&#x0940; &#x0924;&#x094b; &#x0915;&#x092c; &#x0939;&#x094b;&#x0917;&#x0940;? &#x0905;&#x0924;&#x0903; &#x0907;&#x0938; &#x092a;&#x094d;&#x0930;&#x0915;&#x0930;&#x0923; &#x092e;&#x0947;&#x0902; &#x0936;&#x0940;&#x0918;&#x094d;&#x0930; &#x0939;&#x0938;&#x094d;&#x0924;&#x0915;&#x094d;&#x0937;&#x0947;&#x092a; &#x0915;&#x0930; &#x0924;&#x0924;&#x094d;&#x0915;&#x093e;&#x0932; &#x0930;&#x093e;&#x0939;&#x0924; &#x092a;&#x094d;&#x0930;&#x0926;&#x093e;&#x0928; &#x0915;&#x0930;&#x0928;&#x0947; &#x0915;&#x0940; &#x0915;&#x0943;&#x092a;&#x093e; &#x0915;&#x0930;&#x0947;&#x0902;&#x0964;</p>

<p class="r">&#x092a;&#x094d;&#x0930;&#x093e;&#x0930;&#x094d;&#x0925;&#x093f;&#x0928;&#x0940;</p>
<div class="sr" style="margin-top:14pt;">
  <div>&#x0926;&#x093f;&#x0928;&#x093e;&#x0902;&#x0915;: 24/12/2026</div>
  <div class="srr">P.W.D. &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x0930;&#x094d;&#x092e;&#x091a;&#x093e;&#x0930;&#x0940; &#x0938;&#x0902;&#x0918;<br/>&#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f; P.W.D., &#x0909;&#x0926;&#x092f;&#x092a;&#x0941;&#x0930;</div>
</div>
</body></html>"""

tmp = os.path.join(OUT_E, "_tmp3.html")
with open(tmp, "w", encoding="utf-8") as f:
    f.write(HTML)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
pdf_e  = os.path.join(OUT_E, "STAFF_TO_MANJU_LETTER.pdf")
uri    = "file:///" + tmp.replace("\\", "/").replace(" ", "%20")

subprocess.run([
    chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
    "--run-all-compositor-stages-before-draw",
    f"--print-to-pdf={pdf_e}",
    "--print-to-pdf-no-header",
    "--no-pdf-header-footer",
    uri
], capture_output=True, timeout=30)
time.sleep(5)

try:
    os.remove(tmp)
except Exception:
    pass

if os.path.exists(pdf_e):
    print(f"PDF  -> {pdf_e}  ({os.path.getsize(pdf_e):,} bytes)")
    for d in OUT_DIRS:
        if d != OUT_E:
            import shutil
            dst = os.path.join(d, "STAFF_TO_MANJU_LETTER.pdf")
            shutil.copy2(pdf_e, dst)
            print(f"PDF  -> {dst}  ({os.path.getsize(dst):,} bytes)")
else:
    print("ERROR: PDF not generated")

print("Done. DOCX + PDF only.")
