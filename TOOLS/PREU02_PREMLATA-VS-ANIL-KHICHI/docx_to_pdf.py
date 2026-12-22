# -*- coding: utf-8 -*-
"""
docx_to_pdf.py
==============
Generic DOCX → PDF converter via Microsoft Word COM automation
(ensures correct Hindi/Devanagari font rendering).

Usage:
    python scripts/docx_to_pdf.py "path/to/file.docx"
    python scripts/docx_to_pdf.py            # converts the newest *_office_note.docx
                                           # found under OUTPUT/
"""

import os, sys, glob, shutil, tempfile

try:
    import win32com.client
except ImportError:
    print("ERROR: pywin32 not installed. Run: pip install pywin32", file=sys.stderr)
    sys.exit(1)

try:
    _script = os.path.abspath(__file__)
except NameError:
    _script = os.path.abspath(sys.argv[0])

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(_script), ".."))
OUTPUT_DIR = os.path.join(REPO_ROOT, "OUTPUT")


def find_latest_office_note():
    candidates = glob.glob(os.path.join(OUTPUT_DIR, "**", "*_office_note.docx"),
                           recursive=True)
    if not candidates:
        return None
    return max(candidates, key=os.path.getmtime)


if len(sys.argv) > 1:
    DOCX_SRC = os.path.abspath(sys.argv[1])
else:
    DOCX_SRC = find_latest_office_note()
    if not DOCX_SRC:
        print("ERROR: No *_office_note.docx found under OUTPUT/", file=sys.stderr)
        sys.exit(1)

if not os.path.isfile(DOCX_SRC):
    print(f"ERROR: File not found: {DOCX_SRC}", file=sys.stderr)
    sys.exit(1)

PDF_PATH = os.path.splitext(DOCX_SRC)[0] + ".pdf"
print(f"Source DOCX : {DOCX_SRC}")
print(f"Target PDF  : {PDF_PATH}")

_tmp_dir   = tempfile.mkdtemp()
DOCX_TEMP  = os.path.join(_tmp_dir, "doc_temp.docx")
shutil.copy2(DOCX_SRC, DOCX_TEMP)
os.chmod(DOCX_TEMP, 0o666)

WD_FORMAT_PDF = 17
print("Opening Microsoft Word...")
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0  # wdAlertsNone — suppress dialogs in automation

try:
    print("Loading document...")
    doc = word.Documents.Open(DOCX_TEMP, ReadOnly=True)
    TMP_PDF = os.path.join(_tmp_dir, "output.pdf")
    print("Exporting PDF...")
    doc.ExportAsFixedFormat(
        OutputFileName=TMP_PDF, ExportFormat=WD_FORMAT_PDF,
        OpenAfterExport=False, OptimizeFor=0, Range=0,
        IncludeDocProps=True, KeepIRM=True, CreateBookmarks=0,
        DocStructureTags=True, BitmapMissingFonts=True, UseISO19005_1=False)
    doc.Close(False)
    shutil.copy2(TMP_PDF, PDF_PATH)
    size = os.path.getsize(PDF_PATH)
    print(f"\nPDF saved!\n   Path : {PDF_PATH}\n   Size : {size:,} bytes")
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    word.Quit()
    shutil.rmtree(_tmp_dir, ignore_errors=True)
