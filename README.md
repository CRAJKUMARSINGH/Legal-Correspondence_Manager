# Legal Correspondence Manager

A bilingual (English/Hindi) legal correspondence tracking and AI drafting app for Indian PWD/construction contract disputes.

## Deploy to Netlify

[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start)

1. Push this folder to a GitHub repository
2. Connect the repo on [app.netlify.com](https://app.netlify.com)
3. Netlify auto-detects `netlify.toml` — just click **Deploy**

## Local dev

```bash
pnpm install
pnpm dev       # http://localhost:5173
pnpm build     # production build (tsc + vite)
pnpm preview   # preview production build
pnpm smoke     # build and check the production app over HTTP
```

## Standing Instructions — Generated Document Output

Every letter/document produced by this repo (DOCX, PDF, HTML print views) MUST follow these rules unless the user says otherwise:

- **Paper size:** A4 only
- **Colour:** black and white only (no colour, no shaded fills)
- **Header:** none — no running header on any page
- **Footer:** none — no page numbers, dates, or running footer
- **Paragraph spacing:** zero vertical space between paragraphs (no space-before/space-after, single spacing)
- **Horizontal rules:** no horizontal lines (no borders, no `__________` separators, no `<hr>`-style dividers) except where legally required signature lines are explicitly part of the letter format

### Standing order — Hindi formal correspondence (DOCX / PDF)

Applies to every DOCX or PDF produced for formal Hindi government letters, representations, applications, and legal notices (all matters under `MATTERS/`). The authoritative reference is `MATTERS/PREU02_PREMLATA-VS-ANIL-KHICHI/04_ARCHIVE/premlata_hearing_representation_2026-12-18.docx`.

| Property | Required value |
|---|---|
| **Font** | `Mangal` — set on **both** `w:ascii` / `w:hAnsi` and `w:cs` (complex-script) in every run; also set as the document-level default (`w:docDefaults → w:rPrDefault`) |
| **Body font size** | Inherited from document default (12 pt set in `docDefault`); do **not** set `w:sz` / `w:szCs` on individual body runs |
| **Heading / section title size** | 12 pt explicit (`w:sz` = 24 half-pts), bold |
| **Table cell font size** | 10 pt explicit (`w:sz` = 20 half-pts) |
| **Page size** | A4 — 8.27 × 11.69 inch (`w:pgSz w:w="11906" w:h="16838"`) |
| **Margins** | top = 0.748", bottom = 0.590", left = 0.748", right = 0.748" |
| **Line spacing** | `190500` EMU, rule = `exact` (≈ 15 pt) for body paragraphs; `177800` EMU exact for date / reference lines |
| **Space before** | Not set (inherited = 0); never add `w:before` |
| **Space after** | 2–5 pt contextually (`w:after` in twips = pt × 20) |
| **Address sub-line indent** | `left = 0.315"` for lines indented under "सेवा में," etc.; no first-line indent anywhere |
| **Body paragraph indent** | None — body paragraphs start flush (no `w:ind w:firstLine`, no `w:ind w:left` on body paras) |
| **Decorative rule lines** | **Prohibited** — no `═══`, `───`, `<hr>`, or box-drawing dividers; use clean bold section headings only |
| **Page numbers** | `PAGE` field code in footer, centre-aligned |
| **Colour / shading** | Table header rows may use light blue (`#D9E1F2`) fill; all text black |

**Python helper contract** (`scripts/gen_preu02_docs.py` and any future script):

```python
FONT    = "Mangal"           # both ascii/hAnsi and cs
A4_W    = Inches(8.27)
A4_H    = Inches(11.69)
LS_BODY = 190500             # EMU, rule="exact"
LS_REF  = 177800             # EMU, rule="exact"  (date/ref lines)
INDENT_ADDR = Inches(0.315)  # address sub-lines only
# Body size: inherited — do NOT pass size_hp to rfont() for body runs
# Heading size: size_hp = 24  (12 pt)
# Table cell size: size_hp = 20  (10 pt)
```

### Standing order — Notesheet (कार्यालय टिप्पणी) requests

For every future notesheet/office-note request, in addition to the rules above:

- **Black & white only** — no colour fills, shading, highlights, or coloured text anywhere (including embedded images — convert to grayscale)
- **A4 portrait**
- **15 mm top and bottom margins**
- **Uniform 12 pt font** for the entire document — no larger titles, no smaller footnotes
- **No titled/multi-section layout** — no numbered remark headings like "1. तथ्यात्मक विवरण"; only untitled paragraphs (bold inline labels like दिनांक/विषय are fine)
- Implemented via `apply_standards(doc, font_size=12, top_margin=Cm(1.5), bottom_margin=Cm(1.5))` in `scripts/docx_standards.py`

## Features

- Case management with opposing party tracking
- Full correspondence timeline per case
- AI-powered letter drafting (reminder, payment demand, escalation, fresh notice)
- Bilingual English/Hindi with print-ready output
- Interest calculator (Sec. 73/74 Indian Contract Act)
- Quick reply with threaded correspondence
- Luminaire Docs API sync (optional)
- All data stored in browser IndexedDB (Dexie.js) — no backend needed
- Full-text fuzzy search (Fuse.js)
- Keyboard shortcuts for power users
- Offline-capable with action queue

## Tech Stack

| Layer | Library | Version |
|-------|---------|---------|
| UI | React | ^19.3.1 |
| Language | TypeScript | ^7.0.2 (strict mode) |
| Build | Vite | ^8.4.2 |
| Styling | Tailwind CSS v4 | ^4.3.5 |
| Storage | Dexie (IndexedDB) | ^4.4.7 |
| Search | Fuse.js | ^7.5.0 |
| Icons | Lucide React | ^1.89.0 |

## Security

- `npm audit` — 0 vulnerabilities
- No hardcoded API keys or secrets in source (keys entered by user at runtime)
- TypeScript strict mode enabled (`noUnusedLocals`, `noUncheckedIndexedAccess`, `noImplicitOverride`, etc.)
- `.gitignore` excludes `.env`, `node_modules`, `dist`, `__pycache__`
