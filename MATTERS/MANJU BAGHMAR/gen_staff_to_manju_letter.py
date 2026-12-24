# -*- coding: utf-8 -*-
"""
gen_staff_to_manju_letter.py
STAFF_TO_MANJU_LETTER.docx + .pdf
Sender: P.W.D. Mahila Karmchari Sangh, Udaipur
To: Dr. Manju Baghmar, Rajya Mantri PWD
STANDING ORDERS: A4, 20mm all sides, Mangal 12pt, justified,
NO header, NO footer, NO page number. Sender right-aligned top. DOCX+PDF only.
"""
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
    subprocess.check_call([sys.executable,"-m","pip","install","python-docx"])
    from docx import Document
    from docx.shared import Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

FONT = "Mangal"
A4_W = Mm(210); A4_H = Mm(297)
MAR  = Mm(20)
LB   = 300
LR   = 280
AI   = Mm(8)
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
        el = OxmlElement(tag); el.set(qn("w:val"),v)
        for old in rPr.findall(qn(tag)): rPr.remove(old)
        rPr.append(el)

def sf(run, pt=12, bold=False):
    run.font.name = FONT; run.font.bold = bold
    rPr = run._r.get_or_add_rPr(); _rf(rPr,FONT); _sz(rPr,pt)

def ss(para, line=300, before=0, after=3):
    pPr = para._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:spacing")): pPr.remove(old)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"),str(line)); sp.set(qn("w:lineRule"),"exact")
    sp.set(qn("w:before"),str(int(before*20))); sp.set(qn("w:after"),str(int(after*20)))
    pPr.append(sp)

def defaults(doc):
    se = doc.styles.element
    dd = se.find(qn("w:docDefaults"))
    if dd is None: dd=OxmlElement("w:docDefaults"); se.insert(0,dd)
    rpd = dd.find(qn("w:rPrDefault"))
    if rpd is None: rpd=OxmlElement("w:rPrDefault"); dd.append(rpd)
    rpr = rpd.find(qn("w:rPr"))
    if rpr is None: rpr=OxmlElement("w:rPr"); rpd.append(rpr)
    _rf(rpr,FONT); _sz(rpr,12)

def clear_hf(doc):
    sec = doc.sections[0]
    for hf in (sec.header, sec.footer):
        hf.is_linked_to_previous = False
        for p in hf.paragraphs: p.clear()

def ap(doc, text, align=JUST, bold=False, pt=12, ind=None, after=3, line=300):
    p = doc.add_paragraph(); p.alignment = align; ss(p,line=line,after=after)
    if ind: p.paragraph_format.left_indent = ind
    r = p.add_run(text); sf(r,pt=pt,bold=bold); return p

def ap2(doc, runs, align=JUST, ind=None, after=3, line=300):
    p = doc.add_paragraph(); p.alignment = align; ss(p,line=line,after=after)
    if ind: p.paragraph_format.left_indent = ind
    for text, bold in runs:
        r = p.add_run(text); sf(r,bold=bold)
    return p

def nb(tbl):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcB = OxmlElement("w:tcBorders")
            for side in ("top","left","bottom","right","insideH","insideV"):
                b=OxmlElement(f"w:{side}"); b.set(qn("w:val"),"none"); tcB.append(b)
            for old in tcPr.findall(qn("w:tcBorders")): tcPr.remove(old)
            tcPr.append(tcB)

doc = Document()
sec = doc.sections[0]
sec.page_width=A4_W; sec.page_height=A4_H
sec.top_margin=MAR; sec.bottom_margin=MAR
sec.left_margin=MAR; sec.right_margin=MAR
defaults(doc); clear_hf(doc)

# SENDER right-aligned top
ap(doc, "\u092a\u094d\u0930\u0947\u0937\u0915: P.W.D. \u092e\u0939\u093f\u0932\u093e \u0915\u0930\u094d\u092e\u091a\u093e\u0930\u0940 \u0938\u0902\u0918,",    align=RIGHT, after=0, line=LR)
ap(doc, "\u0915\u093e\u0930\u094d\u092f\u093e\u0932\u092f P.W.D., \u0909\u0926\u092f\u092a\u0941\u0930",                                              align=RIGHT, after=10, line=LR)

# ADDRESSEE
ap(doc, "\u0938\u0947\u0935\u093e \u092e\u0947\u0902,",                                                                       align=LEFT, after=0, line=LR)
ap(doc, "\u092e\u093e\u0928\u0928\u0940\u092f \u0921\u0949\u0970 \u092e\u0902\u091c\u0942 \u092c\u093e\u0918\u092e\u093e\u0930",           align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "\u0930\u093e\u091c\u094d\u092f \u092e\u0902\u0924\u094d\u0930\u0940, \u0938\u093e\u0930\u094d\u0935\u091c\u0928\u093f\u0915 \u0928\u093f\u0930\u094d\u092e\u093e\u0923 \u0935\u093f\u092d\u093e\u0917 (PWD),", align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "\u092e\u0939\u093f\u0932\u093e \u092c\u093e\u0932 \u0935\u093f\u0915\u093e\u0938 \u0935\u093f\u092d\u093e\u0917 \u090f\u0935\u0902 \u092c\u093e\u0932 \u0905\u0927\u093f\u0915\u093e\u0930\u093f\u0924\u093e \u0935\u093f\u092d\u093a\u0917,",  align=LEFT, ind=AI, after=0, line=LR)
ap(doc, "\u0930\u093e\u091c\u0938\u094d\u0925\u093e\u0928 \u0938\u0930\u0915\u093e\u0930, \u091c\u092f\u092a\u0941\u0930\u0964",                   align=LEFT, ind=AI, after=10, line=LR)

# SUBJECT
ap2(doc,[("\u0935\u093f\u0937\u092f:- ",True),
("P.W.D. \u0938\u0902\u092d\u093e\u0917 \u0909\u0926\u092f\u092a\u0941\u0930 \u092e\u0947\u0902 \u092e\u0939\u093f\u0932\u093e \u0915\u093e\u0930\u094d\u092e\u093f\u0915\u094b\u0902 \u0915\u0947 \u0909\u0924\u094d\u092a\u0940\u0921\u093c\u0928, \u0905\u092a\u0947\u0915\u094d\u0937\u093f\u0924 \u0938\u0941\u0935\u093f\u0927\u093e\u0913\u0902 \u0915\u0947 \u0905\u092d\u093e\u0935 \u090f\u0935\u0902 \u092e\u0939\u093f\u0932\u093e\u0913\u0902 \u0915\u0947 \u092a\u094d\u0930\u0924\u093f \u0928\u094d\u092f\u093e\u092f\u093e\u091a\u0930\u0923 \u2014 \u0939\u0938\u094d\u0924\u0915\u094d\u0937\u0947\u092a \u092c\u093e\u092c\u0924\u0964",False)],after=8)

# SALUTATION
ap(doc,"\u092e\u0939\u094b\u0926\u092f\u093e,",align=LEFT,after=4)
ap(doc,"\u0935\u093f\u0937\u092f\u093e\u0928\u094d\u0924\u0930\u094d\u0917\u0924 \u0939\u092e\u093e\u0930\u093e \u0938\u0902\u0915\u094d\u0937\u093f\u092a\u094d\u0924 \u0928\u093f\u0935\u0947\u0926\u0928 \u0928\u093f\u092e\u094d\u0928\u093e\u0928\u0941\u0938\u093e\u0930 \u0939\u0948 \u2014",align=LEFT,after=6)

# BODY
bp = [
("1.",
"\u0938\u0902\u092d\u093e\u0917 \u0915\u0940 \u092a\u094d\u0930\u0924\u094d\u092f\u0947\u0915 \u092e\u0939\u093f\u0932\u093e \u0915\u093e\u0930\u094d\u092e\u093f\u0915, \u091a\u093e\u0939\u0947 \u0905\u0927\u093f\u0915\u093e\u0930\u0940 \u0939\u094b \u0905\u0925\u0935\u093e \u0915\u0930\u094d\u092e\u091a\u093e\u0930\u0940, \u0905\u092a\u0928\u0947 \u0915\u093e\u0930\u094d\u092f\u093e\u0932\u092f \u0915\u0947 \u0926\u0948\u0928\u0902\u0926\u093f\u0928\u0940 \u0915\u093e\u0930\u094d\u092f\u094b\u0902 \u092e\u0947\u0902 \u0905\u0938\u0939\u093e\u092f \u090f\u0935\u0902 \u0935\u093f\u092a\u0930\u0940\u0924 \u092a\u0930\u093f\u0938\u094d\u0925\u093f\u0924\u093f\u092f\u094b\u0902 \u092e\u0947\u0902 \u0915\u093e\u0930\u094d\u092f \u0915\u0930\u0928\u0947 \u0915\u094b \u0935\u093f\u0935\u0936 \u0939\u0948\u0964 \u0906\u092f\u0947 \u0926\u093f\u0928 \u0909\u0928\u094d\u0939\u0947\u0902 \u092a\u0941\u0930\u0941\u0937 \u0905\u0927\u093f\u0915\u093e\u0930\u093f\u092f\u094b\u0902 \u0926\u094d\u0935\u093e\u0930\u093e \u0926\u0941\u0930\u094d\u0935\u094d\u092f\u0935\u0939\u093e\u0930 \u0938\u0939\u0928\u093e \u092a\u0921\u093c\u0924\u093e \u0939\u0948\u0964 \u0935\u0947 \u0921\u0930 \u0915\u0947 \u0915\u093e\u0930\u0923 \u0915\u094b\u0908 \u0938\u093e\u092e\u0942\u0939\u093f\u0915 \u0936\u093f\u0915\u093e\u092f\u0924 \u0928\u0939\u0940\u0902 \u0915\u0930\u0924\u0940\u0902 \u0914\u0930 \u0932\u093f\u0916\u093f\u0924 \u0930\u0942\u092a \u092e\u0947\u0902 \u092d\u0940 \u0928\u0939\u0940\u0902 \u0906\u0924\u0940\u0902\u0964 \u0938\u0902\u092d\u093e\u0917\u0940\u092f \u0905\u0927\u093f\u0915\u093e\u0930\u093f\u092f\u094b\u0902 \u090f\u0935\u0902 \u0930\u093e\u091c\u094d\u092f\u0935\u093f\u0927\u093e\u0928 \u092e\u0947\u0902 \u0939\u092e\u093e\u0930\u0947 \u0938\u093e\u0902\u0938\u094d\u0925\u093e\u0928\u093f\u0915 \u0905\u0927\u093f\u0915\u093e\u0930\u094b\u0902 \u090f\u0935\u0902 \u0938\u0939\u092d\u093e\u0917\u093f\u0924\u093e \u0915\u0947 \u0905\u0927\u093f\u0915\u093e\u0930 \u0915\u093e \u0918\u094b\u0930 \u0939\u0928\u0928 \u0939\u094b \u0930\u0939\u093e \u0939\u0948\u0964"),
("2.",
"\u0907\u0928\u092e\u0947\u0902 \u0938\u0947 \u0915\u094b\u0908 \u092d\u0940 \u092c\u093f\u0928\u093e \u0930\u093e\u091c\u0915\u0940\u092f \u0915\u093e\u0930\u094d\u092f \u0938\u093f\u0926\u094d\u0927 \u0915\u093f\u090f \u0905\u0927\u093f\u0915\u093e\u0930\u093f\u092f\u094b\u0902 \u0915\u0940 \u092a\u094d\u0930\u0924\u093e\u0921\u093c\u0928\u093e \u0938\u0939\u0928 \u0915\u0930 \u0905\u092a\u0928\u0947 \u0906\u092a \u0915\u094b \u0909\u0928\u094d\u0939\u0940\u0902 \u0915\u0940 \u0926\u0936\u093e \u092e\u0947\u0902 \u0938\u0940\u092e\u093f\u0924 \u0930\u0916\u0924\u0940 \u0939\u0948\u0902\u0964 \u0907\u0928 \u0938\u092c \u0915\u0947 \u0932\u093f\u090f \u0935\u093f\u0936\u0947\u0937 \u092a\u094d\u0930\u0936\u093f\u0915\u094d\u0937\u0923 \u0905\u092d\u093f\u092f\u093e\u0928 \u091a\u0932\u093e\u0915\u0930 \u092e\u0939\u093f\u0932\u093e \u0905\u0924\u094d\u092f\u093e\u091a\u093e\u0930 \u0928\u093f\u0935\u093e\u0930\u0923 \u0915\u0940 \u091c\u093e\u0917\u0930\u0942\u0915\u0924\u093e \u0915\u0940 \u092e\u0939\u0924\u0940 \u0906\u0935\u0936\u094d\u092f\u0915\u0924\u093e \u0939\u0948\u0964"),
("3.",
"P.W.D. \u0915\u0947 \u0905\u0927\u093f\u0915\u093e\u0902\u0936 \u0915\u093e\u0930\u094d\u092f\u093e\u0932\u092f\u094b\u0902 \u092e\u0947\u0902 \u092e\u0939\u093f\u0932\u093e \u0915\u093e\u0930\u094d\u092e\u093f\u0915\u094b\u0902 \u0915\u0947 \u0932\u093f\u090f \u0936\u094c\u091a\u093e\u0932\u092f \u0924\u0915 \u0915\u0940 \u0938\u0941\u0935\u093f\u0927\u093e \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u0939\u0940\u0902 \u0939\u0948, \u0914\u0930 \u091c\u0939\u093e\u0901 \u0939\u0948\u0902 \u0935\u0939\u093e\u0901 \u0909\u0928\u0915\u093e \u0930\u0916-\u0930\u0916\u093e\u0935 \u0905\u0928\u093f\u092f\u092e\u093f\u0924 \u090f\u0935\u0902 \u0938\u094d\u0924\u0930\u0939\u0940\u0928 \u0939\u0948\u0964 \u092f\u0939 \u092e\u0942\u0932\u092d\u0942\u0924 \u0938\u0941\u0935\u093f\u0927\u093e \u0915\u093e \u0905\u092d\u093e\u0935 \u092e\u0939\u093f\u0932\u093e \u0915\u0930\u094d\u092e\u091a\u093e\u0930\u093f\u092f\u094b\u0902 \u0915\u0947 \u0938\u094d\u0935\u093e\u0938\u094d\u0925\u094d\u092f \u090f\u0935\u0902 \u0938\u092e\u094d\u092e\u093e\u0928 \u0926\u094b\u0928\u094b\u0902 \u092a\u0930 \u092a\u094d\u0930\u0924\u093f\u0915\u0942\u0932 \u092a\u094d\u0930\u092d\u093e\u0935 \u0921\u093e\u0932\u0924\u093e \u0939\u0948\u0964 \u0906\u092a\u0938\u0947 \u0905\u0928\u0941\u0930\u094b\u0927 \u0939\u0948 \u0915\u093f \u0938\u092e\u0938\u094d\u0924 P.W.D. \u0915\u093e\u0930\u094d\u092f\u093e\u0932\u092f\u094b\u0902 \u092e\u0947\u0902 \u0924\u0924\u094d\u0915\u093e\u0932 \u092a\u094d\u0930\u092d\u093e\u0935 \u0938\u0947 \u092a\u0943\u0925\u0915 \u092e\u0939\u093f\u0932\u093e \u0936\u094c\u091a\u093e\u0932\u092f \u0915\u0940 \u0935\u094d\u092f\u0935\u0938\u094d\u0925\u093e \u0924\u0925\u093e \u0909\u0928\u0915\u093e \u0928\u093f\u092f\u092e\u093f\u0924 \u090f\u0935\u0902 \u0938\u094d\u0924\u0930\u0940\u092f \u0930\u0916-\u0930\u0916\u093e\u0935 \u0938\u0941\u0928\u093f\u0936\u094d\u091a\u093f\u0924 \u0915\u093f\u092f\u093e \u091c\u093e\u090f\u0964"),
("4.",
"\u092e\u0939\u093f\u0932\u093e \u0905\u0924\u094d\u092f\u093e\u091a\u093e\u0930 \u0928\u093f\u0935\u093e\u0930\u0923 \u0938\u092e\u093f\u0924\u093f \u0915\u0940 \u0938\u0941\u0928\u0935\u093e\u0908 \u0939\u0947\u0924\u0941 \u0917\u0920\u093f\u0924 \u0938\u092e\u093f\u0924\u093f \u0928\u093f\u0937\u094d\u0915\u094d\u0930\u093f\u092f \u0914\u0930 \u0905\u092a\u094d\u0930\u0936\u093f\u0915\u094d\u0937\u093f\u0924-\u0905\u0928\u0941\u092d\u0935\u0939\u0940\u0928 \u0939\u0948, \u091c\u093f\u0938\u0938\u0947 \u0915\u093f\u0938\u0940 \u092d\u0940 \u092e\u0939\u093f\u0932\u093e \u0915\u0940 \u0909\u091a\u093f\u0924 \u0938\u0941\u0928\u0935\u093e\u0908 \u0914\u0930 \u0909\u0938\u0915\u0940 \u0924\u0930\u0915\u094d\u0915\u0940 \u0915\u0947 \u092a\u094d\u0930\u0924\u093f \u0905\u0928\u0941\u0924\u094b\u0937 \u092a\u094d\u0930\u093e\u092a\u094d\u0924 \u0939\u094b\u0928\u0947 \u0915\u0940 \u0938\u092e\u094d\u092d\u093e\u0935\u0928\u093e \u0928\u0939\u0940\u0902 \u0939\u0948\u0964 \u0905\u0924\u0903 \u0905\u0928\u094d\u092f \u0935\u093f\u092d\u093e\u0917\u094b\u0902 \u0915\u0947 \u0905\u0927\u093f\u0915\u093e\u0930\u093f\u092f\u094b\u0902 \u0915\u0940 \u0928\u093e\u092e\u094b\u091a\u093f\u0924 \u090f\u0935\u0902 \u0935\u093f\u0927\u093f\u0938\u092e\u094d\u092e\u0924 \u0938\u092e\u093f\u0924\u093f \u0917\u0920\u0928 \u0915\u0930\u0935\u093e\u0928\u0947 \u0939\u0947\u0924\u0941 \u0906\u092a\u0938\u0947 \u092a\u094d\u0930\u093e\u0930\u094d\u0925\u0928\u093e \u0915\u0930\u0924\u0947 \u0939\u0948\u0902\u0964"),
]
for num,text in bp:
    ap2(doc,[(num+"   ",True),(text,False)],align=JUST,after=5)

# CLOSING
doc.add_paragraph()
ap(doc,
"\u092e\u093e\u0928\u0928\u0940\u092f \u0921\u0949\u0970 \u0926\u093f\u092f\u093e \u0915\u0941\u092e\u093e\u0930\u0940 \u091c\u0940 \u0915\u0947 \u0939\u094b\u0924\u0947 \u0939\u0941\u090f \u0906\u092a\u0915\u0947 \u090f\u0935\u0902 \u0939\u092e \u0938\u092c \u0909\u092a\u0938\u094d\u0925\u093f\u0924 \u0930\u0939\u0947\u0902 \u0924\u094b \u0939\u092e\u093e\u0930\u0940 \u0938\u0941\u0928\u0935\u093e\u0908 \u0905\u0935\u0936\u094d\u092f \u0939\u094b\u0917\u0940\u0964 \u0905\u0924\u0903 \u0907\u0938 \u092a\u094d\u0930\u0915\u0930\u0923 \u092e\u0947\u0902 \u0936\u0940\u0918\u094d\u0930 \u0939\u0938\u094d\u0924\u0915\u094d\u0937\u0947\u092a \u0915\u0930 \u0924\u0924\u094d\u0915\u093e\u0932 \u0930\u093e\u0939\u0924 \u092a\u094d\u0930\u0926\u093e\u0928 \u0915\u0930\u0928\u0947 \u0915\u0940 \u0915\u0943\u092a\u093e \u0915\u0930\u0947\u0902\u0964",
align=JUST,after=20)

# SIGNATURE
ap(doc,"\u092a\u094d\u0930\u093e\u0930\u094d\u0925\u093f\u0928\u0940",align=RIGHT,after=0,line=LR)
doc.add_paragraph()

tbl=doc.add_table(rows=2,cols=2); tbl.autofit=True; nb(tbl)
r0l=tbl.cell(0,0).paragraphs[0]; r0l.alignment=LEFT; ss(r0l,line=LR,after=0)
sf(r0l.add_run("\u0926\u093f\u0928\u093e\u0902\u0915: 24/12/2026"))
r0r=tbl.cell(0,1).paragraphs[0]; r0r.alignment=RIGHT; ss(r0r,line=LR,after=0)
sf(r0r.add_run("P.W.D. \u092e\u0939\u093f\u0932\u093e \u0915\u0930\u094d\u092e\u091a\u093e\u0930\u0940 \u0938\u0902\u0918"))
tbl.cell(1,0).paragraphs[0].text=""
r1r=tbl.cell(1,1).paragraphs[0]; r1r.alignment=RIGHT; ss(r1r,line=LR,after=0)
sf(r1r.add_run("\u0915\u093e\u0930\u094d\u092f\u093e\u0932\u092f P.W.D., \u0909\u0926\u092f\u092a\u0941\u0930"))
nb(tbl)

# SAVE DOCX
for d in OUT_DIRS:
    path=os.path.join(d,"STAFF_TO_MANJU_LETTER.docx")
    doc.save(path); print(f"DOCX -> {path}  ({os.path.getsize(path):,} bytes)")

# PDF via Chrome headless
PHTML="""<!DOCTYPE html>
<html lang="hi"><head><meta charset="UTF-8"/>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@400;700&display=swap" rel="stylesheet"/>
<style>
@page{size:A4 portrait;margin:20mm;}
*{box-sizing:border-box;}
body{font-family:Mangal,"Noto Serif Devanagari","Nirmala UI",Kokila,serif;font-size:12pt;line-height:1.5;color:#000;background:#fff;margin:0;padding:0;}
p{margin:0 0 3pt 0;text-align:justify;}
.r{text-align:right;}.l{text-align:left;}.ind{padding-left:8mm;}
.g6{margin-bottom:6pt;}.g8{margin-bottom:8pt;}.g10{margin-bottom:10pt;}.g16{margin-bottom:16pt;}.g20{margin-bottom:20pt;}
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
<div class="np g8"><div class="n">1.</div><div class="t">&#x0938;&#x0902;&#x092d;&#x093e;&#x0917; &#x0915;&#x0940; &#x092a;&#x094d;&#x0930;&#x0924;&#x094d;&#x092f;&#x0947;&#x0915; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;, &#x091a;&#x093e;&#x0939;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x0940; &#x0939;&#x094b; &#x0905;&#x0925;&#x0935;&#x093e; &#x0915;&#x0930;&#x094d;&#x092e;&#x091a;&#x093e;&#x0930;&#x0940;, &#x0905;&#x092a;&#x0928;&#x0947; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f; &#x0915;&#x0947; &#x0926;&#x0948;&#x0928;&#x0902;&#x0926;&#x093f;&#x0928;&#x0940; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x0905;&#x0938;&#x0939;&#x093e;&#x092f; &#x090f;&#x0935;&#x0902; &#x0935;&#x093f;&#x092a;&#x0930;&#x0940;&#x0924; &#x092a;&#x0930;&#x093f;&#x0938;&#x094d;&#x0925;&#x093f;&#x0924;&#x093f;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f; &#x0915;&#x0930;&#x0928;&#x0947; &#x0915;&#x094b; &#x0935;&#x093f;&#x0935;&#x0936; &#x0939;&#x0948;&#x0964; &#x0906;&#x092f;&#x0947; &#x0926;&#x093f;&#x0928; &#x0909;&#x0928;&#x094d;&#x0939;&#x0947;&#x0902; &#x092a;&#x0941;&#x0930;&#x0941;&#x0937; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0926;&#x094d;&#x0935;&#x093e;&#x0930;&#x093e; &#x0926;&#x0941;&#x0930;&#x094d;&#x0935;&#x094d;&#x092f;&#x0935;&#x0939;&#x093e;&#x0930; &#x0938;&#x0939;&#x0928;&#x093e; &#x092a;&#x0921;&#x093c;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964; &#x0935;&#x0947; &#x0921;&#x0930; &#x0915;&#x0947; &#x0915;&#x093e;&#x0930;&#x0923; &#x0915;&#x094b;&#x0908; &#x0938;&#x093e;&#x092e;&#x0942;&#x0939;&#x093f;&#x0915; &#x0936;&#x093f;&#x0915;&#x093e;&#x092f;&#x0924; &#x0928;&#x0939;&#x0940;&#x0902; &#x0915;&#x0930;&#x0924;&#x0940;&#x0902; &#x0914;&#x0930; &#x0932;&#x093f;&#x0916;&#x093f;&#x0924; &#x0930;&#x0942;&#x092a; &#x092e;&#x0947;&#x0902; &#x092d;&#x0940; &#x0928;&#x0939;&#x0940;&#x0902; &#x0906;&#x0924;&#x0940;&#x0902;&#x0964; &#x0938;&#x0902;&#x092d;&#x093e;&#x0917;&#x0940;&#x092f; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x090f;&#x0935;&#x0902; &#x0930;&#x093e;&#x091c;&#x094d;&#x092f;&#x0935;&#x093f;&#x0927;&#x093e;&#x0928; &#x092e;&#x0947;&#x0902; &#x0939;&#x092e;&#x093e;&#x0930;&#x0947; &#x0938;&#x093e;&#x0902;&#x0938;&#x094d;&#x0925;&#x093e;&#x0928;&#x093f;&#x0915; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x094b;&#x0902; &#x090f;&#x0935;&#x0902; &#x0938;&#x0939;&#x092d;&#x093e;&#x0917;&#x093f;&#x0924;&#x093e; &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930; &#x0915;&#x093e; &#x0918;&#x094b;&#x0930; &#x0939;&#x0928;&#x0928; &#x0939;&#x094b; &#x0930;&#x0939;&#x093e; &#x0939;&#x0948;&#x0964;</div></div>
<div class="np g8"><div class="n">2.</div><div class="t">&#x0907;&#x0928;&#x092e;&#x0947;&#x0902; &#x0938;&#x0947; &#x0915;&#x094b;&#x0908; &#x092d;&#x0940; &#x092c;&#x093f;&#x0928;&#x093e; &#x0930;&#x093e;&#x091c;&#x0915;&#x0940;&#x092f; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f; &#x0938;&#x093f;&#x0926;&#x094d;&#x0927; &#x0915;&#x093f;&#x090f; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0915;&#x0940; &#x092a;&#x094d;&#x0930;&#x0924;&#x093e;&#x0921;&#x093c;&#x0928;&#x093e; &#x0938;&#x0939;&#x0928; &#x0915;&#x0930; &#x0905;&#x092a;&#x0928;&#x0947; &#x0906;&#x092a; &#x0915;&#x094b; &#x0909;&#x0928;&#x094d;&#x0939;&#x0940;&#x0902; &#x0915;&#x0940; &#x0926;&#x0936;&#x093e; &#x092e;&#x0947;&#x0902; &#x0938;&#x0940;&#x092e;&#x093f;&#x0924; &#x0930;&#x0916;&#x0924;&#x0940; &#x0939;&#x0948;&#x0902;&#x0964; &#x0907;&#x0928; &#x0938;&#x092c; &#x0915;&#x0947; &#x0932;&#x093f;&#x090f; &#x0935;&#x093f;&#x0936;&#x0947;&#x0937; &#x092a;&#x094d;&#x0930;&#x0936;&#x093f;&#x0915;&#x094d;&#x0937;&#x0923; &#x0905;&#x092d;&#x093f;&#x092f;&#x093e;&#x0928; &#x091a;&#x0932;&#x093e;&#x0915;&#x0930; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0905;&#x0924;&#x094d;&#x092f;&#x093e;&#x091a;&#x093e;&#x0930; &#x0928;&#x093f;&#x0935;&#x093e;&#x0930;&#x0923; &#x0915;&#x0940; &#x091c;&#x093e;&#x0917;&#x0930;&#x0942;&#x0915;&#x0924;&#x093e; &#x0915;&#x0940; &#x092e;&#x0939;&#x0924;&#x0940; &#x0906;&#x0935;&#x0936;&#x094d;&#x092f;&#x0915;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964;</div></div>
<div class="np g8"><div class="n">3.</div><div class="t">P.W.D. &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0902;&#x0936; &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x093e;&#x0930;&#x094d;&#x092e;&#x093f;&#x0915;&#x094b;&#x0902; &#x0915;&#x0947; &#x0932;&#x093f;&#x090f; &#x0936;&#x094c;&#x091a;&#x093e;&#x0932;&#x092f; &#x0924;&#x0915; &#x0915;&#x0940; &#x0938;&#x0941;&#x0935;&#x093f;&#x0927;&#x093e; &#x0909;&#x092a;&#x0932;&#x092c;&#x094d;&#x0927; &#x0928;&#x0939;&#x0940;&#x0902; &#x0939;&#x0948;, &#x0914;&#x0930; &#x091c;&#x0939;&#x093e;&#x0901; &#x0939;&#x0948;&#x0902; &#x0935;&#x0939;&#x093e;&#x0901; &#x0909;&#x0928;&#x0915;&#x093e; &#x0930;&#x0916;-&#x0930;&#x0916;&#x093e;&#x0935; &#x0905;&#x0928;&#x093f;&#x092f;&#x092e;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0938;&#x094d;&#x0924;&#x0930;&#x0939;&#x0940;&#x0928; &#x0939;&#x0948;&#x0964; &#x092f;&#x0939; &#x092e;&#x0942;&#x0932;&#x092d;&#x0942;&#x0924; &#x0938;&#x0941;&#x0935;&#x093f;&#x0927;&#x093e; &#x0915;&#x093e; &#x0905;&#x092d;&#x093e;&#x0935; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x0930;&#x094d;&#x092e;&#x091a;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0915;&#x0947; &#x0938;&#x094d;&#x0935;&#x093e;&#x0938;&#x094d;&#x0925;&#x094d;&#x092f; &#x090f;&#x0935;&#x0902; &#x0938;&#x092e;&#x094d;&#x092e;&#x093e;&#x0928; &#x0926;&#x094b;&#x0928;&#x094b;&#x0902; &#x092a;&#x0930; &#x092a;&#x094d;&#x0930;&#x0924;&#x093f;&#x0915;&#x0942;&#x0932; &#x092a;&#x094d;&#x0930;&#x092d;&#x093e;&#x0935; &#x0921;&#x093e;&#x0932;&#x0924;&#x093e; &#x0939;&#x0948;&#x0964; &#x0906;&#x092a;&#x0938;&#x0947; &#x0905;&#x0928;&#x0941;&#x0930;&#x094b;&#x0927; &#x0939;&#x0948; &#x0915;&#x093f; &#x0938;&#x092e;&#x0938;&#x094d;&#x0924; P.W.D. &#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f;&#x094b;&#x0902; &#x092e;&#x0947;&#x0902; &#x0924;&#x0924;&#x094d;&#x0915;&#x093e;&#x0932; &#x092a;&#x094d;&#x0930;&#x092d;&#x093e;&#x0935; &#x0938;&#x0947; &#x092a;&#x0943;&#x0925;&#x0915; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0936;&#x094c;&#x091a;&#x093e;&#x0932;&#x092f; &#x0915;&#x0940; &#x0935;&#x094d;&#x092f;&#x0935;&#x0938;&#x094d;&#x0925;&#x093e; &#x0924;&#x0925;&#x093e; &#x0909;&#x0928;&#x0915;&#x093e; &#x0928;&#x093f;&#x092f;&#x092e;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0938;&#x094d;&#x0924;&#x0930;&#x0940;&#x092f; &#x0930;&#x0916;-&#x0930;&#x0916;&#x093e;&#x0935; &#x0938;&#x0941;&#x0928;&#x093f;&#x0936;&#x094d;&#x091a;&#x093f;&#x0924; &#x0915;&#x093f;&#x092f;&#x093e; &#x091c;&#x093e;&#x090f;&#x0964;</div></div>
<div class="np g16"><div class="n">4.</div><div class="t">&#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0905;&#x0924;&#x094d;&#x092f;&#x093e;&#x091a;&#x093e;&#x0930; &#x0928;&#x093f;&#x0935;&#x093e;&#x0930;&#x0923; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0915;&#x0940; &#x0938;&#x0941;&#x0928;&#x0935;&#x093e;&#x0908; &#x0939;&#x0947;&#x0924;&#x0941; &#x0917;&#x0920;&#x093f;&#x0924; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0928;&#x093f;&#x0937;&#x094d;&#x0915;&#x094d;&#x0930;&#x093f;&#x092f; &#x0914;&#x0930; &#x0905;&#x092a;&#x094d;&#x0930;&#x0936;&#x093f;&#x0915;&#x094d;&#x0937;&#x093f;&#x0924;-&#x0905;&#x0928;&#x0941;&#x092d;&#x0935;&#x0939;&#x0940;&#x0928; &#x0939;&#x0948;, &#x091c;&#x093f;&#x0938;&#x0938;&#x0947; &#x0915;&#x093f;&#x0938;&#x0940; &#x092d;&#x0940; &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x0940; &#x0909;&#x091a;&#x093f;&#x0924; &#x0938;&#x0941;&#x0928;&#x0935;&#x093e;&#x0908; &#x0914;&#x0930; &#x0909;&#x0938;&#x0915;&#x0940; &#x0924;&#x0930;&#x0915;&#x094d;&#x0915;&#x0940; &#x0915;&#x0947; &#x092a;&#x094d;&#x0930;&#x0924;&#x093f; &#x0905;&#x0928;&#x0941;&#x0924;&#x094b;&#x0937; &#x092a;&#x094d;&#x0930;&#x093e;&#x092a;&#x094d;&#x0924; &#x0939;&#x094b;&#x0928;&#x0947; &#x0915;&#x0940; &#x0938;&#x092e;&#x094d;&#x092d;&#x093e;&#x0935;&#x0928;&#x093e; &#x0928;&#x0939;&#x0940;&#x0902; &#x0939;&#x0948;&#x0964; &#x0905;&#x0924;&#x0903; &#x0905;&#x0928;&#x094d;&#x092f; &#x0935;&#x093f;&#x092d;&#x093e;&#x0917;&#x094b;&#x0902; &#x0915;&#x0947; &#x0905;&#x0927;&#x093f;&#x0915;&#x093e;&#x0930;&#x093f;&#x092f;&#x094b;&#x0902; &#x0915;&#x0940; &#x0928;&#x093e;&#x092e;&#x094b;&#x091a;&#x093f;&#x0924; &#x090f;&#x0935;&#x0902; &#x0935;&#x093f;&#x0927;&#x093f;&#x0938;&#x092e;&#x094d;&#x092e;&#x0924; &#x0938;&#x092e;&#x093f;&#x0924;&#x093f; &#x0917;&#x0920;&#x0928; &#x0915;&#x0930;&#x0935;&#x093e;&#x0928;&#x0947; &#x0939;&#x0947;&#x0924;&#x0941; &#x0906;&#x092a;&#x0938;&#x0947; &#x092a;&#x094d;&#x0930;&#x093e;&#x0930;&#x094d;&#x0925;&#x0928;&#x093e; &#x0915;&#x0930;&#x0924;&#x0947; &#x0939;&#x0948;&#x0902;&#x0964;</div></div>
<p class="g20">&#x092e;&#x093e;&#x0928;&#x0928;&#x0940;&#x092f; &#x0921;&#x0949;&#x0970; &#x0926;&#x093f;&#x092f;&#x093e; &#x0915;&#x0941;&#x092e;&#x093e;&#x0930;&#x0940; &#x091c;&#x0940; &#x0915;&#x0947; &#x0939;&#x094b;&#x0924;&#x0947; &#x0939;&#x0941;&#x090f; &#x0906;&#x092a;&#x0915;&#x0947; &#x090f;&#x0935;&#x0902; &#x0939;&#x092e; &#x0938;&#x092c; &#x0909;&#x092a;&#x0938;&#x094d;&#x0925;&#x093f;&#x0924; &#x0930;&#x0939;&#x0947;&#x0902; &#x0924;&#x094b; &#x0939;&#x092e;&#x093e;&#x0930;&#x0940; &#x0938;&#x0941;&#x0928;&#x0935;&#x093e;&#x0908; &#x0905;&#x0935;&#x0936;&#x094d;&#x092f; &#x0939;&#x094b;&#x0917;&#x0940;&#x0964; &#x0905;&#x0924;&#x0903; &#x0907;&#x0938; &#x092a;&#x094d;&#x0930;&#x0915;&#x0930;&#x0923; &#x092e;&#x0947;&#x0902; &#x0936;&#x0940;&#x0918;&#x094d;&#x0930; &#x0939;&#x0938;&#x094d;&#x0924;&#x0915;&#x094d;&#x0937;&#x0947;&#x092a; &#x0915;&#x0930; &#x0924;&#x0924;&#x094d;&#x0915;&#x093e;&#x0932; &#x0930;&#x093e;&#x0939;&#x0924; &#x092a;&#x094d;&#x0930;&#x0926;&#x093e;&#x0928; &#x0915;&#x0930;&#x0928;&#x0947; &#x0915;&#x0940; &#x0915;&#x0943;&#x092a;&#x093e; &#x0915;&#x0930;&#x0947;&#x0902;&#x0964;</p>
<p class="r">&#x092a;&#x094d;&#x0930;&#x093e;&#x0930;&#x094d;&#x0925;&#x093f;&#x0928;&#x0940;</p><br/>
<div class="sr"><div>&#x0926;&#x093f;&#x0928;&#x093e;&#x0902;&#x0915;: 24/12/2026</div><div class="srr">P.W.D. &#x092e;&#x0939;&#x093f;&#x0932;&#x093e; &#x0915;&#x0930;&#x094d;&#x092e;&#x091a;&#x093e;&#x0930;&#x0940; &#x0938;&#x0902;&#x0918;<br/>&#x0915;&#x093e;&#x0930;&#x094d;&#x092f;&#x093e;&#x0932;&#x092f; P.W.D., &#x0909;&#x0926;&#x092f;&#x092a;&#x0941;&#x0930;</div></div>
</body></html>"""

tmp=os.path.join(OUT_E,"_tmp2.html")
with open(tmp,"w",encoding="utf-8") as f: f.write(PHTML)
chrome=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
pdf_e=os.path.join(OUT_E,"STAFF_TO_MANJU_LETTER.pdf")
uri="file:///"+tmp.replace("\\","/").replace(" ","%20")
subprocess.run([chrome,"--headless=new","--disable-gpu","--no-sandbox",
    "--run-all-compositor-stages-before-draw",
    f"--print-to-pdf={pdf_e}","--print-to-pdf-no-header","--no-pdf-header-footer",uri],
    capture_output=True,timeout=30)
time.sleep(5)
try: os.remove(tmp)
except: pass
if os.path.exists(pdf_e):
    print(f"PDF  -> {pdf_e}  ({os.path.getsize(pdf_e):,} bytes)")
    for d in OUT_DIRS:
        if d!=OUT_E:
            import shutil; dst=os.path.join(d,"STAFF_TO_MANJU_LETTER.pdf")
            shutil.copy2(pdf_e,dst); print(f"PDF  -> {dst}  ({os.path.getsize(dst):,} bytes)")
else:
    print("ERROR: PDF not generated")
print("Done. DOCX + PDF only.")