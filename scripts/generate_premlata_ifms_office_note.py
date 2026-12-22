# -*- coding: utf-8 -*-
"""
generate_premlata_ifms_office_note.py
=====================================
Generates a Word (.docx) Hindi Office Note:
  "IFMS 3.0 — Cashier ID पर AS एवं FD ID Generation
   Configuration अनुपस्थित होने की सूचना"
  by SHRIMATI PREMLATA JAIN, Atirikt Prashasanik Adhikari.

Output is written to a date-time + subject-prefixed sub-folder:
  OUTPUT/
    YYYY-MM-DD_HHMM_IFMS-3.0-ADHASTAKSHARKARTA-ID/
      YYYY-MM-DD_HHMM_IFMS-3.0-ADHASTAKSHARKARTA-ID_office_note.docx

Requirements:
    pip install python-docx

Run:
    python scripts/generate_premlata_ifms_office_note.py
"""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from docx_standards import apply_standards
from generate_office_note_docx import (
    set_font, add_paragraph, add_heading, add_divider,
    add_bullet, shade_paragraph,
    MANGAL, BLACK, BLUE, RED,
)

# ── Subject prefix (short, filesystem-safe) ──────────────────────────────────
SUBJECT_PREFIX = "IFMS-3.0-ADHASTAKSHARKARTA-ID"
NOTE_DATE      = "15 दिसंबर 2026"

# ── Resolve paths ─────────────────────────────────────────────────────────────
BASE_DIR   = os.path.normpath(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(os.path.dirname(BASE_DIR), "OUTPUT")


def make_output_folder():
    """Create OUTPUT/<timestamp>_<subject>/ and return the path + stem."""
    stamp       = datetime.now().strftime("%Y-%m-%d_%H%M")
    folder_name = f"{stamp}_{SUBJECT_PREFIX}"
    folder_path = os.path.join(OUTPUT_DIR, folder_name)
    os.makedirs(folder_path, exist_ok=True)
    return folder_path, folder_name


# ─────────────────────────────────────────────────────────────────────────────
# DOCUMENT BUILDER
# ─────────────────────────────────────────────────────────────────────────────
def build_document(out_path):
    doc = Document()

    sec = doc.sections[0]
    sec.page_height   = Cm(29.7)
    sec.page_width    = Cm(21.0)
    sec.left_margin   = Cm(3.0)
    sec.right_margin  = Cm(2.5)
    sec.top_margin    = Cm(2.5)
    sec.bottom_margin = Cm(2.5)

    # ── NOTESHEET HEADER ──────────────────────────────────────────────────────
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(title_p.add_run("कार्यालय टिप्पणी"), bold=True, size=16, color=BLACK)

    for label, value in [
        ("दिनांक", NOTE_DATE),
        ("विषय",  "IFMS 3.0 — Cashier Login में Administration Sanction Application Configure न होने से प्रक्रिया प्रारंभ न होने एवं कार्य की FD ID Generation न होने की सूचना"),
        ("संदर्भ", "Cashier Login में Administration Sanction Application की Configuration का अभाव"),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_font(p.add_run(label + " : "), bold=True, size=12, color=BLACK)
        set_font(p.add_run(value), size=12, color=BLACK)

    # ── REMARKS ───────────────────────────────────────────────────────────────

    add_paragraph(doc,
        "दिनांक " + NOTE_DATE + " को सूचित किया गया कि IFMS 3.0 प्रणाली में "
        "Cashier के Login में Administration Sanction Application "
        "आपके द्वारा Configure नहीं करवाई गई है।")

    add_paragraph(doc,
        "चूँकि Cashier के Login में Administration Sanction "
        "Application Configure नहीं है, इसलिए उस Login से यह प्रक्रिया "
        "प्रारंभ नहीं की जा सकती। फलतः किसी कार्य की FD ID Generation नहीं हो "
        "रही है और संबंधित कार्य की आगे की कार्यवाही (बिल/भुगतान प्रक्रिया) "
        "रुक गई है।")

    add_paragraph(doc,
        "उल्लेखनीय है कि आज से पूर्व इस Login से उपरोक्त Application हेतु आपने "
        "मुझे अनुमति दी थी और Login Credentials उपलब्ध करवाए गए थे, तब "
        "सुचारु कार्य संपादित किया जा रहा था।")

    add_paragraph(doc,
        "यह भी उल्लेखनीय है कि उस परिस्थिति में Maker, Checker एवं Approver "
        "तीनों Role की Computer प्रविष्टियाँ Cashier द्वारा ही "
        "संपादित की जाती रहीं हैं।")

    # ── SECTION 2 ─────────────────────────────────────────────────────────────
    # ── REMARK 2 ──────────────────────────────────────────────────────────────

    add_paragraph(doc,
        "Administration Sanction Application के Configure न होने से "
        "Cashier के Login से प्रक्रिया प्रारंभ नहीं हो पा रही, जिससे "
        "कार्य की FD ID Generation एवं भुगतान प्रक्रिया प्रभावित हो "
        "रही है।")

    for b in [
        "Cashier के Login में Administration Sanction Application की तत्काल Configure कराई जाए।",
        "Configure होने के पश्चात् Login से प्रक्रिया प्रारंभ कर कार्य की FD ID यथाशीघ्र Generate कराई जाए।",
        "प्रभावित कार्य/अभिलेख की सूची बनाकर आवश्यक सुधार (Rectification) सुनिश्चित किया जाए।",
        "भविष्य में ऐसी Configuration त्रुटि की पुनरावृत्ति रोकी जाए।",
    ]:
        add_bullet(doc, b, indent=0.5)

    # ── REMARK 3 ──────────────────────────────────────────────────────────────

    add_paragraph(doc,
        "कृपया इस विषय का गंभीरता से संज्ञान लें और संबंधित अनुभाग/प्रणाली "
        "प्रशासक से जाँच कराएँ तथा आवश्यक सुधार हेतु निर्देश दें:")

    numbered = [
        ("तत्काल Configuration",
         " — Cashier के Login में Administration Sanction "
         "Application को Configure कराया जाए।"),
        ("प्रक्रिया प्रारंभ",
         " — Configure होने के पश्चात् उस Login से प्रक्रिया प्रारंभ कर कार्य की "
         "FD ID बिना रुकावट Generate कराई जाए।"),
        ("कार्यवाही",
         " — FD ID Generate होने के पश्चात् संबंधित कार्य की बिल/भुगतान "
         "प्रक्रिया को यथावत् आगे बढ़ाया जाए तथा अभिलेख ठीक किए जाएँ।"),
    ]
    for bold_part, rest in numbered:
        p = doc.add_paragraph(style='List Number')
        p.paragraph_format.left_indent  = Cm(0.8)
        set_font(p.add_run(bold_part), bold=True, size=12, color=BLUE)
        set_font(p.add_run(rest),                 size=12, color=BLACK)

    # ── REMARK 4: filing request ──────────────────────────────────────────────

    add_paragraph(doc,
        "इस कार्यालय टिप्पणी को विभागीय अभिलेख/फाइल में दर्ज (File) किए जाने "
        "का अनुरोध है:")

    for bb in [
        "संबंधित IFMS 3.0 Configuration/ID Generation रिकॉर्ड संलग्न अभिलेख के रूप में safe रखा जाए।",
        "आपकी स्वीकृति/टिप्पणी/कार्रवाई अभिलेख पर अंकित की जाए।",
        "आवश्यकतानुसार उच्च अधिकारियों को भी अवगत कराया जाए।",
    ]:
        add_bullet(doc, bb, indent=0.5)

    # ── REMARK 5 ──────────────────────────────────────────────────────────────
    add_paragraph(doc,
        "यह टिप्पणी वित्तीय अभिलेखों की शुद्धता, ID Generation Configuration "
        "के अनुपालन एवं लोकहित के उद्देश्य से प्रस्तुत की जा रही है।")

    # ── ANNEXURE ──────────────────────────────────────────────────────────────
    ann_p = doc.add_paragraph()
    set_font(ann_p.add_run("संलग्नक: "),
             bold=True, size=12, color=BLACK)
    set_font(ann_p.add_run(
        "Cashier लॉगिन पेज का Screen Shot (IFMS 3.0) — जिसमें "
        "Administration Sanction Application Configure नहीं है"),
             size=12, color=BLACK)

    # ── SIGNATURE BLOCK (right-aligned, notesheet style) ──────────────────────
    doc.add_paragraph()
    for label, value in [
        ("(हस्ताक्षर)", ""),
        ("प्रस्तुतकर्ता", "श्रीमती प्रीमलता जैन"),
        ("पदनाम",      "अतिरिक्त प्रशासकीय अधिकारी"),
        ("दिनांक",      NOTE_DATE),
    ]:
        sp = doc.add_paragraph()
        sp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if label == "(हस्ताक्षर)":
            set_font(sp.add_run("(हस्ताक्षर)  " + "_" * 30), size=12, color=BLACK)
        else:
            set_font(sp.add_run(label + " : "), bold=True, size=12, color=BLACK)
            set_font(sp.add_run(value), size=12, color=BLACK)

    # ── ANNEXURE: login page screenshot ───────────────────────────────────────
    img_path = os.path.join(
        os.path.dirname(BASE_DIR), "INPUT", "OFFICE NOTE", "FDID.png")
    if os.path.exists(img_path):
        doc.add_page_break()
        ann_h = doc.add_paragraph()
        ann_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(ann_h.add_run("संलग्नक — Cashier लॉगिन पेज (IFMS 3.0)"),
                 bold=True, size=13, color=BLACK)
        pic_p = doc.add_paragraph()
        pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = pic_p.add_run()
        # embed a grayscale copy — standing rule: black & white only
        try:
            from PIL import Image
            import tempfile
            gray = Image.open(img_path).convert("L")
            tmp_img = os.path.join(tempfile.gettempdir(), "ifms_login_gray.png")
            gray.save(tmp_img)
            embed_path = tmp_img
        except Exception:
            embed_path = img_path
        run.add_picture(embed_path, width=Cm(16.0))
        # copy the screenshot next to the docx for convenience
        import shutil
        shutil.copy2(img_path, os.path.join(os.path.dirname(out_path), "FDID.png"))

    apply_standards(doc, font_size=12, top_margin=Cm(1.5), bottom_margin=Cm(1.5))
    doc.save(out_path)


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    folder_path, stem = make_output_folder()
    docx_name = f"{stem}_office_note.docx"
    docx_path = os.path.join(folder_path, docx_name)
    build_document(docx_path)
    print(f"[DOCX] {docx_path}")
    print(f"\n✅ Done. File saved to:\n   {docx_path}")
