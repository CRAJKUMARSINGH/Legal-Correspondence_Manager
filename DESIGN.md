# Legal Correspondence Manager — DESIGN.md

> Design system for the app UI, the marketing page, and every document the app emits.
> Derived from the **Anthropic** entry in VoltAgent/awesome-design-md — the only system in
> that collection built on real paper ground.

**Version:** 1.1 · **Format:** Stitch design-md · **Scope:** web UI + DOCX/PDF output
**Source of truth for tokens:** §2 (colour), §3 (type), §4 (space). Do not invent values.

---

## 1. Overview & Atmosphere

**Atmosphere:** a court file opened on a desk at 4 p.m. — warm ivory stock, hairline rules,
one clay accent used sparingly. Editorial, not corporate. Documentary, not dashboard.

**What the user is doing:** tracking notices, reminders and representations across dozens
of PWD / construction contract disputes, and producing a letter that survives scrutiny by a
department clerk. Legibility and print fidelity matter more than visual excitement.

**Lead principle — "sans lead-in, serif sentence."** Small uppercase monospace labels act as
a clerk's margin note above every heading; the heading itself is a serif sentence. This
rhythm repeats at every level of the page.

**Ground rule:** the landing page must look like the app's output. Every document this repo
produces is A4, black-and-white, 12 pt Mangal. The interface therefore never uses a dark
hero, a gradient badge, a glowing border, or pure black on pure white.

---

## 2. Colour

Warm neutral paper family plus exactly one accent. Never introduce a second hue; status
colour is the only other family and it is muted.

| Token             | Hex       | Role                                              |
|-------------------|-----------|---------------------------------------------------|
| `--paper`         | `#FBFAF7` | Page ground. The default surface everywhere.       |
| `--paper-2`       | `#F4F1E8` | Alternating band, table header row, inset areas    |
| `--oat`           | `#E9E2D2` | Pill fills, tag backgrounds, quiet highlights      |
| `--ink`           | `#15140F` | Primary text. Never `#000000`.                    |
| `--ink-2`         | `#5A554A` | Secondary text, ledes, body copy in dense passages |
| `--ink-3`         | `#8A8377` | Captions, metadata, disabled                      |
| `--rule`          | `#DED6C6` | Every border, divider, table rule, input outline   |
| `--clay`          | `#B04A2C` | **The only accent.** Primary CTA, italic headline, eyebrow numerals |
| `--clay-deep`     | `#8B3720` | Hover/pressed accent, escalated status            |

**Status colours** (correspondence state — muted, never traffic-light):

| State      | Hex       | Tint for row background |
|------------|-----------|-------------------------|
| Draft      | `#8A8377` | `#F4F1E8`               |
| Sent       | `#15140F` | `#FBFAF7`               |
| Awaiting   | `#B04A2C` | `#F9F1ED`               |
| Replied    | `#46664A` | `#EDF1EC`               |
| Closed     | `#5A554A` | `#F0EDE6`               |

**Do not use:** blue links, gradients, drop shadows on cards, neon focus rings, `#FFF` on
`#000`. Links are `--ink` with a `1px solid --rule` underline that turns `--clay` on hover.

**The one permitted non-ink value in documents:** table header fill `#D9E1F2` (DOCX only,
see §6). No other colour may appear in any generated file.

---

## 3. Typography

| Role      | Family                                              | Size                          | Line height | Tracking |
|-----------|-----------------------------------------------------|-------------------------------|-------------|----------|
| Display   | DM Serif Display                                    | `clamp(2.5rem, 5.4vw, 4.15rem)` | 1.03      | -0.018em |
| H2        | DM Serif Display                                    | `clamp(1.9rem, 3.1vw, 2.7rem)`| 1.10        | -0.015em |
| H3        | DM Serif Display                                    | 21px                          | 1.22        | -0.010em |
| Lede      | Inter 400                                           | 18px                          | 1.62        | 0        |
| Body      | Inter 400                                           | 16.5px                        | 1.62        | 0        |
| Small UI  | Inter 400                                           | 14.5px                        | 1.58        | 0        |
| Eyebrow   | IBM Plex Mono 500, uppercase                         | 11px                          | 1.40        | 0.16em   |
| Numeral   | IBM Plex Mono 500                                   | 11.5px                        | 1.40        | 0.10em   |
| Code/CLI  | IBM Plex Mono 400                                   | 13.2px                        | 1.95        | 0        |

**Emphasis mechanism:** italic serif, coloured `--clay`. Never bold a serif headline — the
display face has no bold to use, and that constraint is intentional.

**Body emphasis:** `font-weight: 500` and `--ink`. Never bold 600+ in running prose.

**Devanagari (हिन्दी):** if a string contains any character in `U+0900–U+097F`, set it in
`"Noto Serif Devanagari", "Nirmala UI", "Mangal", serif` with `line-height: 1.6` and a
**+8% size bump** over the Latin equivalent — Devanagari needs more leading and reads small.
Never apply `text-transform: uppercase` or letter-spacing to Devanagari; both break matras.
For exact-appearance documents, use **Mangal** (§6), not Noto — Mangal is what the office
and the printer expect.

**Font stacks**
```
--serif:"DM Serif Display","Source Serif 4",Georgia,"Times New Roman",serif;
--sans:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
--mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
--deva:"Noto Serif Devanagari","Nirmala UI","Mangal",serif;
```

---

## 4. Spacing & Layout

**Scale:** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 60 · 86 px. No arbitrary values.

**Container:** `max-width: 1140px`, `padding-inline: 32px` (20px under 620px).

**Section rhythm:** `padding-block: 86px` desktop → `64px` mobile. Every section closes with
a `1px solid --rule` rule. Sections are divided by rules, **not** by cards or shadows.

**Radii:** `2px` inputs, tables, sheets, tags · `3px` terminal blocks · `999px` buttons and
pills. Nothing else. No `8px`/`16px` rounded rectangles.

**Borders:** `1px solid --rule` is the default structural device. A grid is built from
borders, not gaps: `border-top` + `border-left` on the container, `border-right` +
`border-bottom` on each cell — this gives the hairline table look with no seams.

**Elevation:** exactly one shadow, only for the floating "document sheet" specimen:
`0 1px 0 --rule, 0 24px 48px -34px rgba(30,24,12,.45)`.
Ordinary cards get **no shadow**.

**Grid:** 3-column feature grid → 2 at 960px → 1 at 620px. Hero and section heads use
`0.9fr 1.1fr` or `1.06fr 0.94fr`. Gutters: 60–70px desktop, 46px stacked.

---

## 5. Component Styles

### Buttons
| Variant | Spec |
|---|---|
| Primary | `--clay` fill, `#fff` text, 999px, `12px 22px`, `border: 1px solid transparent`; hover `--clay-deep`. No shadow, no gradient. |
| Ghost   | transparent fill, `1px solid --rule`, `--ink` text; hover `--paper-2`. |
| Small   | `10px 18px`, 13.5px text. Used once in the top bar. |

### Eyebrow label
Monospace, 11px, uppercase, `0.16em` tracking, `--ink-2`. Format: `§ 01 — What it does`.
The `§` is the repo's signature glyph; it also serves as the logo seal (28px box, 1px `--clay`
border, serif `§`, 2px radius).

### Specimen sheet (signature component)
White `#fff` surface, `1px solid --rule`, `34px 32px 26px` padding, the single permitted
shadow, plus a faint 34px vertical ledger rule overlay at 14% opacity. Contains live document
text at 11.2px in `--deva`. Always captioned with a mono label row and a `chips` row
(`A4` · `12 pt Mangal` · `Black & white` · `No running header` · `0 pt paragraph gap`).

**Specimen Hindi line** (from
`MATTERS/PREU02_PREMLATA-VS-ANIL-KHICHI/04_ARCHIVE/premlata_hearing_representation_2026-12-18.docx`):

> सेवा में,  
> अध्यक्ष, महिला उत्पीड़न जाँच समिति,  
> कार्यालय अधिशाषी अभियन्ता, सार्व.नि.वि., नगर खण्ड, उदयपुर।

Use these lines verbatim as the visible specimen text. Do not substitute Lorem Ipsum or
placeholder Hindi.

### Spec table (standing orders)
No vertical borders. `th`: mono 10.5px uppercase, `0.14em`, `--ink-3`, `border-bottom: 1px
solid --ink`. `td`: `14px 0` padding, `border-bottom: 1px solid --rule`. Value column in
12.5px `--mono` at `#463E2E`.

### Terminal block
`#0E0D09` on the inverted `--ink` section, `1px solid #2A271F`, 3px radius. Three 8px dots
in `#3A352A`, mono label. Comments `#7C7462`, commands `#E0A08B`, output `#DCD5C2`.

### Pills / tags
`--oat` fill, `#4B4232` text, mono 11px uppercase, `6px 13px`, 999px radius.
Status chips instead use the tint + status colour from §2 with a `1px` border.

### Inputs
`--paper` fill, `1px solid --rule`, 2px radius, 16.5px Inter, `12px 14px` padding.
Focus: `outline: 2px solid --clay; outline-offset: 2px` — never a glow.

### Inverted band
Used once per page (quickstart). `--ink` background, `#F2EEE4` text, `#A79E8C` captions,
dividers `#2A271F`. This is the only dark surface in the system.

---

## 6. Document Output Standards (standing orders)

These are **hard constraints**, not styling preferences. They override §2–§5 for any file the
app emits. Every DOCX, PDF and HTML print view must comply.

**Universal defaults**
- Paper: **A4 only**
- Colour: **black and white only** — no colour, no shaded fills
- Header: **none** — no running header on any page
- Footer: **none by default** — see the Hindi-letter exception below
- Paragraph spacing: **zero** vertical space between paragraphs, single spacing
- Horizontal rules: **none** (`<hr>`, `───`, `═══`, `__________` all prohibited) except where
  a signature line is legally part of the letter format

**Footer exception — formal Hindi correspondence (DOCX/PDF):**
The authoritative reference document
(`MATTERS/PREU02_PREMLATA-VS-ANIL-KHICHI/04_ARCHIVE/premlata_hearing_representation_2026-12-18.docx`)
carries a footer with a centred `PAGE` field code. Inspection confirms this is intentional:
the footer paragraph contains `instrText: PAGE` and is not linked-to-previous. Formal Hindi
letters therefore **must** include a centred page number in the footer; all other templates
must not. This exception is specific to the `HindiFormalLetter` template class — do not apply
it to English letters, notices, or export snapshots.

**Hindi formal correspondence (DOCX / PDF) — authoritative reference:**
`MATTERS/PREU02_PREMLATA-VS-ANIL-KHICHI/04_ARCHIVE/premlata_hearing_representation_2026-12-18.docx`

| Property | Required value |
|---|---|
| Font | `Mangal` — set on **both** `w:ascii`/`w:hAnsi` **and** `w:cs`; also `w:docDefaults → w:rPrDefault` |
| Body size | Inherited from document default (12 pt); do **not** set `w:sz`/`w:szCs` per body run |
| Heading size | 12 pt explicit (`w:sz` = 24 half-points), bold |
| Table cell size | 10 pt explicit (`w:sz` = 20 half-points) |
| Page size | A4 — `w:pgSz w:w="11906" w:h="16838"` |
| Margins | top 0.748″ · bottom 0.590″ · left 0.748″ · right 0.748″ |
| Line spacing | `190500` EMU exact (≈15 pt) body · `177800` EMU exact for date/reference lines |
| Space before | Never set; must inherit 0 |
| Space after | 2–5 pt, contextual (`w:after` twips = pt × 20) |
| Address sub-line indent | `left = 0.315"` under "सेवा में," etc. |
| Body indent | None — body paragraphs flush, no `w:firstLine` |
| Decorative rules | Prohibited — use clean bold section headings only |
| Colour | Text black; table header rows may use `#D9E1F2` fill |
| Footer | Centred `PAGE` field code — applies to `HindiFormalLetter` template only |

**Python helper contract** — `scripts/gen_preu02_docs.py` and successors must define the
constants above at module level (`FONT = "Mangal"`, `A4_W = Inches(8.27)`, …) and apply them
through the docDefaults, never per-run.

---

## 7. Do's and Don'ts

**Do**
- Build structure from `1px solid --rule` hairlines; let the rules do the work.
- Open every block with a mono uppercase label, then a serif sentence.
- Use `--clay` once per view — the primary action, or the italic word in the headline.
- Set Devanagari at +8% with 1.6 leading, and never letter-space it.
- Reserve the single shadow for the floating document sheet.
- Show a real specimen of output instead of an abstract feature icon.

**Don't**
- Don't add a second accent hue, a gradient, or a coloured badge.
- Don't put shadows on cards, and don't use radii above 3px on rectilinear elements.
- Don't bold a serif headline; use italic + `--clay`.
- Don't use pure `#000` text or pure `#FFF` page ground.
- Don't use emoji, icon libraries as decoration, or stock photography.
- Don't use traffic-light red/amber/green for status — use the muted §2 status set.
- Don't let the marketing page drift from §6: if the app prints it, the page must respect it.

---

## 8. Responsive Behavior

| Breakpoint | Behaviour |
|---|---|
| `≥ 960px` | 3-column feature grid; `0.9fr 1.1fr` section heads; `86px` section padding; full nav visible |
| `< 960px` | All splits collapse to 1 column, 46px gap; grid → 2 columns; nav hidden (action button remains); hero padding `60px 0 56px`; section padding `64px 0`; sheet padding `26px 22px 20px` |
| `< 620px` | Grid → 1 column; container padding 20px; spec-table label column `46%` |
| Print (`@media print`) | Inherit §6: A4, black text, no header/footer, no rules; hide nav, CTA and inverted band |

**Touch targets:** minimum 44px height on buttons and pills in the app view.
**No horizontal scroll** at 320px; tables collapse to stacked label/value pairs under 480px.

---

## 9. Agent Prompt Guide

Paste into any agent working in this repo:

> You are building UI and documents for **Legal Correspondence Manager**, a bilingual
> (English/हिन्दी) legal correspondence tracker for Indian PWD and construction contract
> disputes. Follow `DESIGN.md` exactly and take no values from memory.
>
> **Ground:** `--paper #FBFAF7`; secondary band `--paper-2 #F4F1E8`; pills `--oat #E9E2D2`.
> **Ink:** `#15140F` primary, `#5A554A` secondary, `#8A8377` caption. **Rules:** every border
> is `1px solid #DED6C6`. **Accent:** `#B04A2C` only, once per view.
> **Type:** headlines in DM Serif Display, never bold — emphasis is italic in `--clay`.
> Body in Inter 16.5px/1.62. Eyebrows in IBM Plex Mono 11px, uppercase, `0.16em`, prefix `§ 01 —`.
> Devanagari in Noto Serif Devanagari at +8% size, `line-height: 1.6`, no uppercase, no tracking.
> **Structure:** sections separated by hairlines, not cards. Radii 2px (pills 999px). One shadow
> only, for the document-sheet specimen. No gradients, no icons as decoration, no pure black.
> **Documents:** A4 only, black and white only, Mangal 12 pt set on w:ascii/w:hAnsi/w:cs plus
> docDefaults, margins 0.748″/0.590″, zero paragraph spacing, no horizontal rules, no header.
> Footer: none by default; formal Hindi letters use a centred PAGE field (HindiFormalLetter
> template only — see §6).
> **Devanagari rule:** any string containing U+0900–U+097F uses the Devanagari stack.
>
> Build the requested component to these tokens; if a token is missing, ask rather than invent.
