# -*- coding: utf-8 -*-
"""
generate_hitesh_bhandari_reply_pdf.py
======================================
Converts the Hitesh Bhandari notice reply DOCX to PDF
using Microsoft Word COM automation (ensures correct Hindi/Devanagari rendering).

Run:
    python scripts/generate_hitesh_bhandari_reply_pdf.py
"""

import os, sys, shutil, tempfile

try:
    import win32com.client
except ImportError:
    print("ERROR: pywin32 not installed. Run: pip install pywin32", file=sys.stderr)
    sys.exit(1)

# ── Paths ─────────────────────────────────────────────────────────────────────
try:
    _script = os.path.abspath(__file__)
except NameError:
    _script = os.path.abspath(sys.argv[0])

REPO_ROOT  = os.path.normpath(os.path.join(os.path.dirname(_script), ".."))
NOTICE_DIR = os.path.join(
    REPO_ROOT, "OUTPUT", "BL-LODHA", "SUB", "hitesh-bhandari-notice"
)

# Find the most recent DOCX in the folder
docx_files = sorted(
    [f for f in os.listdir(NOTICE_DIR) if f.endswith(".docx")],
    reverse=True
)
if not docx_files:
    print("ERROR: No DOCX found in", NOTICE_DIR, file=sys.stderr)
    sys.exit(1)

DOCX_SRC  = os.path.join(NOTICE_DIR, docx_files[0])
PDF_PATH  = DOCX_SRC.replace(".docx", ".pdf")

print(f"Source DOCX : {DOCX_SRC}")
print(f"Target PDF  : {PDF_PATH}")

# ── Copy to temp to avoid lock issues ────────────────────────────────────────
_tmp_dir  = tempfile.mkdtemp()
DOCX_TEMP = os.path.join(_tmp_dir, "reply_temp.docx")
shutil.copy2(DOCX_SRC, DOCX_TEMP)
os.chmod(DOCX_TEMP, 0o666)

WD_FORMAT_PDF = 17

print("Opening Microsoft Word...")
word = win32com.client.Dispatch("Word.Application")
word.Visible = False

try:
    print("Loading document...")
    doc = word.Documents.Open(DOCX_TEMP)

    TMP_PDF = os.path.join(_tmp_dir, "reply_output.pdf")
    print(f"Exporting PDF...")
    doc.ExportAsFixedFormat(
        OutputFileName   = TMP_PDF,
        ExportFormat     = WD_FORMAT_PDF,
        OpenAfterExport  = False,
        OptimizeFor      = 0,
        Range            = 0,
        IncludeDocProps  = True,
        KeepIRM          = True,
        CreateBookmarks  = 0,
        DocStructureTags = True,
        BitmapMissingFonts = True,
        UseISO19005_1    = False
    )
    doc.Close(False)

    shutil.copy2(TMP_PDF, PDF_PATH)
    size = os.path.getsize(PDF_PATH)
    print(f"\n✅ PDF saved successfully!")
    print(f"   Path : {PDF_PATH}")
    print(f"   Size : {size:,} bytes")

except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    word.Quit()
    shutil.rmtree(_tmp_dir, ignore_errors=True)
