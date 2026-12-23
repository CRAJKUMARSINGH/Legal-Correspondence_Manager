// §6 document output contract (DESIGN.md → "Document Output Standards").
// Single source for every standalone letter document the app emits:
// the Print window and the Word export in DraftModal/ViewModal.
// Class names here (.lcm-*) are the shared markup contract; src/index.css
// mirrors the same rules for in-app screen previews.

export function escapeHtml(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

// §6: Hindi documents use Mangal (office/printer standard); Nirmala UI and
// Noto Sans Devanagari are fallbacks for non-Windows rendering only.
export function letterFontStack(isHindi: boolean): string {
  return isHindi
    ? "'Mangal', 'Nirmala UI', 'Noto Sans Devanagari', serif"
    : "'Times New Roman', 'Georgia', serif"
}

// Shared §6 stylesheet for standalone print documents.
// @page margins are the §6 DOCX values expressed in their source units.
export const LCM_CSS = `
  @page { size: A4 portrait; margin: 0.748in 0.748in 0.590in 0.748in; marks: none; }
  html, body { margin: 0; padding: 0; background: #fff; color: #000; }
  *, *::before, *::after { box-sizing: border-box; }

  .lcm-doc {
    font-size: 12pt;            /* §6 body size */
    line-height: 15pt;          /* §6 exact body leading (190500 EMU) */
    color: #000;
    margin: 0;
  }
  .lcm-doc p, .lcm-doc pre, .lcm-doc h1, .lcm-doc h2, .lcm-doc h3,
  .lcm-doc div, .lcm-doc table { margin: 0; padding: 0; }

  /* Date / reference lines: §6 exact 14pt leading (177800 EMU) */
  .lcm-date, .lcm-ref { line-height: 14pt; }

  /* Addressee block: sub-lines carry the §6 0.315" indent under सेवा में, */
  .lcm-addr { margin: 0; }
  .lcm-addr-sub { margin-left: 0.315in; }

  /* Headings: clean bold only — §6 prohibits underlines and decorative rules */
  .lcm-heading { font-size: 12pt; font-weight: bold; }

  .lcm-body { white-space: pre-wrap; text-align: justify; }

  /* Tables: 10pt cells; borders off by default, on only where the letter format
     requires them (.lcm-ruled). The #D9E1F2 thead fill is DOCX-only. */
  .lcm-table { font-size: 10pt; border-collapse: collapse; }
  .lcm-table th, .lcm-table td { font-size: 10pt; border: none; padding: 1pt 4pt; }
  .lcm-table.lcm-ruled th, .lcm-table.lcm-ruled td { border: 0.5pt solid #000; }

  /* Signature block — the signature line is the one permitted horizontal rule */
  .lcm-sign { text-align: right; margin-top: 24pt; page-break-inside: avoid; }
  .lcm-sign-space { height: 36pt; }
  .lcm-sign .lcm-sign-line {
    display: inline-block; min-width: 2.2in;
    border-bottom: 0.5pt solid #000; height: 0;
  }
  .lcm-sign .sig-name { font-weight: bold; }

  /* प्रतिलिपि / CC: bold heading, no border (§6 prohibits the rule) */
  .lcm-cc { margin-top: 16pt; font-weight: bold; }

  /* §6 Hindi footer exception — centred page number, Word export only.
     The markup ships inside an MSO conditional block (see footerMarkup),
     so browser print windows never render it. */
  .lcm-footer, .MsoFooter { text-align: center; margin: 0; }

  /* Forced page break (e.g. before अनुलग्नक) */
  .lcm-page-break { page-break-after: always; height: 0; }

  .hide-on-print { display: none !important; }
`

function escapeBodyLine(line: string): string {
  return escapeHtml(line).replace(/\n/g, '<br>')
}

// Renders free letter text as §6 body paragraphs: blank lines separate
// paragraphs, single newlines are preserved inside a paragraph.
export function renderBodyParagraphs(text: string): string {
  const paragraphs = (text ?? '').split(/\n\s*\n+/).map(p => p.trim()).filter(Boolean)
  return paragraphs.map(p => `<p class="lcm-body">${escapeHtml(p).replace(/\n/g, '<br>')}</p>`).join('\n')
}

const DATE_REF_PREFIXES = ['दिनांक', 'क्रमांक', 'क्र.', 'संदर्भ', 'सं.', 'ref', 'date', 'dated', 'no.']
const ADDR_PREFIXES = ['सेवा में', 'to,', 'to:', 'to —']
const HEADING_PREFIXES = ['विषय', 'subject', 'अनुलग्नक', 'annexure']
const SIGN_PREFIXES = ['भवदीय', 'सधन्यवाद', 'यथार्थतः', 'हस्ताक्षर', 'yours', 'with regards', 'sincerely']

function startsWithAny(lower: string, prefixes: string[]): boolean {
  return prefixes.some(prefix => lower.startsWith(prefix))
}

function isDateRefLine(line: string): boolean {
  return startsWithAny(line.trim().toLowerCase(), DATE_REF_PREFIXES)
}

function isAddresseeLine(line: string): boolean {
  const trimmed = line.trim()
  if (trimmed === 'सेवा में,' || trimmed === 'सेवा में') return true
  return startsWithAny(trimmed.toLowerCase(), ADDR_PREFIXES)
}

function isHeadingLine(line: string): boolean {
  return startsWithAny(line.trim().toLowerCase(), HEADING_PREFIXES)
}

function isSignatureLine(line: string): boolean {
  return startsWithAny(line.trim().toLowerCase(), SIGN_PREFIXES)
}

// Parses a raw draft into the §6 block classes. Conservative: any line that
// does not match a known construct stays body text, so no content is lost.
export function renderLetterBlocks(content: string): string {
  const lines = (content ?? '').replace(/\r/g, '').split('\n')
  const out: string[] = []
  let body: string[] = []
  let sign: string[] = []
  let inAddress = false

  const flushBody = () => {
    const text = body.join('\n').trim()
    body = []
    if (text) out.push(renderBodyParagraphs(text))
  }
  const flushSign = () => {
    const lines2 = sign.map(s => s.trim()).filter(Boolean)
    sign = []
    if (!lines2.length) return
    const name = lines2[lines2.length - 1] || ''
    const lead = lines2.slice(0, -1)
    out.push([
      '<div class="lcm-sign">',
      '<div class="lcm-sign-space"></div>',
      lead.map(l => `<p>${escapeBodyLine(l)}</p>`).join(''),
      `<span class="lcm-sign-line"></span>`,
      `<p class="sig-name">${escapeHtml(name)}</p>`,
      '</div>',
    ].join(''))
  }

  for (const raw of lines) {
    const line = raw.trim()

    if (!line) { inAddress = false; continue }

    if (isSignatureLine(line)) {
      flushBody()
      sign.push(raw)
      continue
    }
    if (sign.length) flushSign()

    if (line.startsWith('अनुलग्नक') || /^annexure/i.test(line)) {
      flushBody()
      out.push('<div class="lcm-page-break"></div>')
      out.push(`<p class="lcm-heading">${escapeHtml(line)}</p>`)
      continue
    }
    if (isHeadingLine(line)) {
      flushBody()
      out.push(`<p class="lcm-heading">${escapeHtml(line)}</p>`)
      continue
    }
    if (isAddresseeLine(line)) {
      flushBody()
      out.push(`<p class="lcm-addr">${escapeHtml(line)}</p>`)
      inAddress = true
      continue
    }
    if (inAddress && line.length <= 90) {
      out.push(`<p class="lcm-addr-sub">${escapeHtml(line)}</p>`)
      continue
    }
    if (isDateRefLine(line)) {
      flushBody()
      out.push(`<p class="${line.startsWith('संदर्भ') || /^ref/i.test(line) ? 'lcm-ref' : 'lcm-date'}">${escapeHtml(line)}</p>`)
      continue
    }

    body.push(raw)
  }
  flushBody()
  flushSign()
  return out.join('\n')
}

export interface LetterHtmlOptions {
  title: string
  isHindi: boolean
  dateLine?: string
  refLine?: string
  addresseeLines?: string[]
  subjectLine?: string
  bodyHtml: string
  signatureName?: string
  ccLine?: string
  headExtra?: string
  /** §6 footer exception: centred PAGE field. Defaults to isHindi. */
  pageNumbers?: boolean
}

// §6 Hindi formal letters carry a centred PAGE field in the footer (confirmed
// in the reference DOCX). Word reads the MSO conditional and the
// mso-element:footer div; browsers treat the whole block as a comment, so
// the browser print path keeps the §6 default of footer:none.
export function footerMarkup(): string {
  return `<!--[if gte mso 9]>
<div class="lcm-footer" style="mso-element:footer;mso-element-wrap:not-beside-para" id="f1">
<p class="lcm-footer"><span style="mso-field-code:' PAGE '">1</span></p>
</div>
<![endif]-->`
}

// When the footer is enabled, content must sit in a Word section that
// references footer f1; margins repeat the §6 @page values for Word, which
// does not inherit the anonymous @page rule into named sections.
export function footerCss(): string {
  return `
  @page Section1 { margin: 0.748in 0.748in 0.590in 0.748in; mso-footer: f1; }
  div.Section1 { page: Section1; }
`
}

// Assembles a standalone, §6-compliant letter document.
// All text fields are escaped here; bodyHtml must already be escaped markup.
export function buildLetterHtml(o: LetterHtmlOptions): string {
  const parts: string[] = []
  if (o.dateLine) parts.push(`<p class="lcm-date">${escapeHtml(o.dateLine)}</p>`)
  if (o.refLine) parts.push(`<p class="lcm-ref">${escapeHtml(o.refLine)}</p>`)
  if (o.addresseeLines?.length) {
    parts.push(`<p class="lcm-addr">${o.isHindi ? 'सेवा में,' : 'To,'}</p>`)
    for (const line of o.addresseeLines) {
      if (line.trim()) parts.push(`<p class="lcm-addr-sub">${escapeHtml(line)}</p>`)
    }
  }
  if (o.subjectLine) parts.push(`<p class="lcm-heading">${escapeHtml(o.subjectLine)}</p>`)
  parts.push(o.bodyHtml)
  if (o.signatureName?.trim()) {
    parts.push([
      '<div class="lcm-sign">',
      '<div class="lcm-sign-space"></div>',
      '<span class="lcm-sign-line"></span>',
      `<p class="sig-name">${escapeHtml(o.signatureName)}</p>`,
      '</div>',
    ].join(''))
  }
  if (o.ccLine) parts.push(`<p class="lcm-cc">${escapeHtml(o.ccLine)}</p>`)

  const fontRule = `.lcm-doc { font-family: ${letterFontStack(o.isHindi)}; }`
  const pageNumbers = o.pageNumbers ?? o.isHindi
  const sectionClass = pageNumbers ? 'lcm-doc Section1' : 'lcm-doc'
  const fontLink = o.isHindi
    ? '\n<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari&display=swap" rel="stylesheet">'
    : ''

  return `<!DOCTYPE html>
<html lang="${o.isHindi ? 'hi' : 'en'}"
      xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="UTF-8"/>
<title>${escapeHtml(o.title)}</title>
<!--[if gte mso 9]><xml><w:WordDocument><w:View>Print</w:View><w:Zoom>100</w:Zoom></w:WordDocument></xml><![endif]-->${fontLink}
<style>
${LCM_CSS}
${pageNumbers ? footerCss() : ''}
${fontRule}
</style>
</head>
<body>
<div class="${sectionClass}">
${parts.join('\n')}
</div>
${pageNumbers ? footerMarkup() : ''}
</body>
</html>`
}
