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
