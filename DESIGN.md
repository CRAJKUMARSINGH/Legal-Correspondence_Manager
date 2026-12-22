---
version: "DESIGN.md 1.0"
name: Legal Correspondence Manager
analyzedBy: hand — adapted from Anthropic DESIGN.md (getdesign.md)
license: project-internal
description: "An editorial, paper-first interface for government legal correspondence. Warm ivory ground, sans-bold lead phrases flowing into serif sentences, hairline-ruled spec rows, oat-toned pills — the page looks like the printed output it produces."
---

## Design Philosophy

Every document this app generates is A4, black-and-white, 12 pt Mangal, zero paragraph spacing.
The UI should look like the output — a printed file — not a dark hero with glowing gradient badges.

The Anthropic token set is the closest public match: ivory canvas, editorial serif, hairline rules, no shadows. One clay accent is reserved for the primary CTA only. Everything else is ink on paper.

---

## Colors

```
canvas:          #faf9f5   /* ivory page ground */
surface-card:    #f5f4ed   /* oat card / nav pill background */
surface-strong:  #e8e6dc   /* oat button / active pill */
surface-dark:    #141413   /* footer, terminal bands */
hairline:        #dedcd1   /* list rules, card borders */
hairline-strong: #c2c0b6   /* FAQ dividers */
hairline-dark:   #3d3d3a   /* rules on dark bands */
ink:             #141413   /* headings and body */
ink-muted:       #5e5d59   /* dates, descriptions */
ink-subtle:      #87867f   /* footer links */
ink-faint:       #b0aea5   /* mono eyebrow labels */
charcoal:        #30302e   /* button labels, active text */
on-primary:      #faf9f5   /* text on dark */
clay:            #b04a2c   /* primary CTA only — one per view */
clay-dark:       #8b3720   /* clay hover */
```

---

## Typography

Three families. Never mix roles.

| Family | Tokens | Use |
|---|---|---|
| DM Serif Display (sub: Georgia) | `statement-serif`, `hero-heading`, `brand` | Hero statement continuation, page brand, body-serif reading copy |
| Inter (sub: system-ui) | `statement-sans`, `heading-*`, `body`, `caption` | Bold lead phrases, all headings, interface text, buttons |
| IBM Plex Mono (sub: Menlo) | `eyebrow`, `mono-label`, `code-chip`, `spec-chip` | Section counters, uppercase labels, inline code, output spec chips |
| Noto Serif Devanagari | `deva-body` | Devanagari specimen text in hero; Hindi letter output |

### Signature rhythm

> **Statement-sans** (bold, 41 px) names the subject.
> *Statement-serif* (regular, 41 px) explains it.
> Both share size, line-height and −0.01em tracking — the join is seamless.

```
"Correspondence,  kept like a case file."
 ^^^^^^^^^^^^^^^^^^^^  ^^^^^^^^^^^^^^^^^^^^^^^^^^
 Inter 700           DM Serif Display 400
```

---

## Spacing

```
base:    8px
xxs:     4px
xs:      8px
sm:      12px
md:      16px
lg:      24px
xl:      32px
xxl:     48px
gutter:  80px   (page padding; 40px tablet; 20px mobile)
section: 96px   (between major sections; 64px tablet; 48px mobile)
```

---

## Border Radius

```
none: 0px     — table rows, bands
xs:   4px     — spec chips, code chips, art thumbnails
sm:   8px     — small buttons, terminal, search fields
md:   10px    — primary/secondary buttons (36px height)
lg:   12px    — testimonial-style cards
xl:   16px    — announcement cards
full: 9999px  — nav pills
```

---

## Components

### Buttons

| Token | Fill | Label | Height | Radius | Use |
|---|---|---|---|---|---|
| `btn-primary` | `clay` | white | 36px | 10px | One per view — "Open App" |
| `btn-secondary` | `surface-strong` | `charcoal` | 36px | 10px | Paired with primary |
| `btn-light` | `canvas` | `ink` | 36px | 10px | On dark bands only |
| `btn-sm` | `surface-strong` | `charcoal` | 28px | 8px | "View more →" rows |
| `btn-sm-dark` | `charcoal` | `on-primary` | 28px | 8px | "See more" on dark band |

### Nav pill

```
height:     28px
radius:     9999px
padding:    0 16px
font:       Inter 13px
inactive:   surface-card fill, hairline-dark label, surface-strong border
active:     surface-strong fill, charcoal label, hairline border
```

### Feature cell

Hairline top rule. No fill. No shadow. Icon (24–32px, `ink-muted`) → `title-sm` → `body-sm` in `ink-muted`. Columns separated by hairline vertical rules only.

### Spec row (output standards table)

```
height:     auto (min 48px)
border:     1px hairline top
padding:    14px 0
col-1:      charcoal 600 — property name (220px)
col-2:      ink — value
col-3:      ink-muted — notes
header:     mono-xs, ink-faint, uppercase, spaced 0.1em
```

### Document specimen (hero)

White fill (`#fff`), 1px `hairline` border, `xs` radius, light box-shadow. Toolbar: `surface-card` with three `hairline-strong` dots + mono label. Body: `Noto Serif Devanagari` 13px, 2× line-height, black ink. Chips strip: `surface-card` with `spec-chip` pills.

### Terminal block (dark band)

`charcoal` fill, `sm` radius. Bar: `hairline-dark` with traffic-light dots. Code: `font-mono` 13px, 2× line-height, `on-primary` text. Comments in `ink-subtle`. Paths in `#87cefa`.

---

## Layout

### Grid

1280px max content column. `var(--gutter)` padding each side.

Feature section: 3 columns, hairline separators — no card fills, no shadows.
Hero: 2 columns (statement + specimen). Stack to 1 column below 1024px.
Stack list: 2 columns inside dark band. Stack to 1 below 768px.

### Bands

```
Light bands:  canvas background, hairline bottom rule
Card bands:   surface-card background, hairline borders
Dark bands:   surface-dark background, hairline-dark rules
```

Alternate light → card → dark. Never two dark bands in a row.

### Elevation

No shadows on the interface. Depth comes from tone:
- Level 0 — flat on canvas (statements, lists)
- Level 1 — surface-card fill (cards, pills)
- Level 2 — surface-strong fill (buttons, active state)
- Level 3 — surface-dark band (footer, terminal)

The document specimen is the only element with a box-shadow — it represents a physical sheet of paper sitting on the desk.

---

## Do's and Don'ts

### Do
- Keep all interface chrome on `canvas` or `surface-card` — never colored backgrounds.
- Open every statement with a short bold sans phrase; continue in serif at the same size and weight-optical alignment.
- Use `clay` for exactly one primary button per view.
- Separate sections with 1px `hairline` rules, not cards with shadows.
- Set Devanagari in `Noto Serif Devanagari` or `Mangal` — never in a Latin serif.
- Keep nav pills at 28px with `full` radius.
- End every page in `surface-dark`.

### Don't
- Never add a colored hero background — the page IS the document.
- Never use `clay` for more than one button per view.
- Never add box-shadows to cards or sections.
- Never mix Devanagari in a Latin font.
- Never break the sans-lead → serif-continuation rhythm by putting both phrases in the same family.
- Never use pure `#000` / `#fff` in the UI — always use `ink` / `canvas` so the warmth is consistent.

---

## Document Output Contract

All generated documents (`.doc` export, print path) must satisfy:

```
page:          A4 portrait (210 × 297 mm)
margins:       15mm top/bottom, 30mm left, 20mm right
font (Hindi):  Mangal → Nirmala UI → Noto Sans Devanagari, 13pt
font (English): Times New Roman → Georgia, 13pt
line-height:   1.9
para-spacing:  0pt before, 0pt after
color:         #000 on #fff only
header/footer: none (office name in body text)
word-export:   .doc blob with UTF-8 BOM + xmlns:w namespace
```

Enforced in `scripts/docx_standards.py` and `src/components/DraftModal.tsx → buildPrintHtml()`.
