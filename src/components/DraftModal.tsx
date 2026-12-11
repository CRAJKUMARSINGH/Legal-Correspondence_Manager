import { useEffect, useRef, useState } from 'react'
import { X, Wand2, Copy, Check, RefreshCw, Printer, ChevronDown, ChevronUp, FileDown } from 'lucide-react'
import type { Correspondence, Case, Lang, DraftRequest } from '../types'
import { t } from '../i18n'
import { generateDraft, paymentDetails, type DraftResult } from '../lib/aiDraft'
import type { NotifyOptions } from '../hooks/useOutputNotification'

interface Props {
  type: DraftRequest['type']
  correspondence?: Correspondence
  letterChain?: Correspondence[]
  caseInfo?: Case
  lang: Lang
  apiKey: string
  onClose: () => void
  onUseDraft: (text: string, language: Lang) => void
  onNotify?: (opts: NotifyOptions) => void
}

const TYPE_LABELS: Record<DraftRequest['type'], { en: string; hi: string }> = {
  reminder:       { en: 'Draft Reminder',       hi: 'स्मरण पत्र ड्राफ्ट' },
  payment_demand: { en: 'Payment Demand',        hi: 'भुगतान मांग पत्र' },
  escalation:     { en: 'Escalation Letter',     hi: 'उच्च अधिकारी को पत्र' },
  fresh_notice:   { en: 'Fresh Legal Notice',    hi: 'नया कानूनी नोटिस' },
  improve:        { en: 'Improve Letter',        hi: 'पत्र में सुधार करें' },
}

export default function DraftModal({ type, correspondence, letterChain, caseInfo, lang, apiKey, onClose, onUseDraft, onNotify }: Props) {
  const [draftLang, setDraftLang] = useState<Lang>(lang)
  const [context, setContext] = useState('')
  const [amount, setAmount] = useState(correspondence?.amount?.toString() ?? '')
  const [interestRate, setInterestRate] = useState(correspondence?.interestRate?.toString() ?? '')
  const [daysOverdue, setDaysOverdue] = useState(correspondence?.daysOverdue?.toString() ?? '')
  const [escalateTo, setEscalateTo] = useState('Chief Engineer')
  const [negligence, setNegligence] = useState('')
  const [draft, setDraft] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)
  const [showChain, setShowChain] = useState(false)

  const [excludedIds, setExcludedIds] = useState<string[]>([])
  const [review, setReview] = useState<DraftResult>()
  const [usedSources, setUsedSources] = useState<Correspondence[]>([])
  const [resultLang, setResultLang] = useState<Lang>(lang)
  const [revision, setRevision] = useState('')
  const request = useRef<AbortController | undefined>(undefined)
  const sources = letterChain?.length ? letterChain : correspondence ? [correspondence] : []
  const selectedSources = sources.filter(source => !excludedIds.includes(source.id))
  const payment = paymentDetails(
    amount ? Number(amount) : undefined,
    interestRate ? Number(interestRate) : undefined,
    daysOverdue ? Number(daysOverdue) : undefined,
  )
  const labelFor = (english: string, hindi: string) => lang === 'hi' ? hindi : english

  useEffect(() => () => request.current?.abort(), [])

  const handleGenerate = async (revise = false) => {
    if (request.current) return
    if (!apiKey.trim()) {
      setError(labelFor('Set your OpenAI API key in Settings first.', 'पहले सेटिंग्स में अपनी OpenAI API कुंजी दर्ज करें।'))
      return
    }
    const controller = new AbortController()
    request.current = controller
    setLoading(true)
    setError('')
    try {
      const paymentTask = type === 'payment_demand' || type === 'reminder'
      const req: DraftRequest = {
        type,
        originalCorrespondence: correspondence,
        letterChain: selectedSources,
        caseInfo,
        lang: draftLang,
        additionalContext: context.trim() || undefined,
        amount: paymentTask && amount ? Number(amount) : undefined,
        interestRate: paymentTask && interestRate ? Number(interestRate) : undefined,
        daysOverdue: paymentTask && daysOverdue ? Number(daysOverdue) : undefined,
        escalateTo: type === 'escalation' ? escalateTo : undefined,
        negligenceDetails: type === 'escalation' ? negligence.trim() || undefined : undefined,
      }
      const result = await generateDraft(req, apiKey.trim(), {
        signal: controller.signal,
        previousDraft: revise ? draft : undefined,
        revision: revise ? revision.trim() : undefined,
      })
      if (controller.signal.aborted) return
      setDraft(result.draft)
      setReview(result)
      setUsedSources(selectedSources.filter((_, index) => result.sourceIds.includes(`S${index + 1}`)))
      setResultLang(draftLang)
      setRevision('')
    } catch (e) {
      if (!controller.signal.aborted) setError((e as Error).message)
    } finally {
      if (request.current === controller) {
        request.current = undefined
        if (!controller.signal.aborted) setLoading(false)
      }
    }
  }

  const cancelRequest = () => {
    request.current?.abort()
    request.current = undefined
    setLoading(false)
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(draft)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  // Builds a standalone A4 HTML document matching monorepo print standards
  const buildPrintHtml = (content: string, isHindi: boolean): string => {
    const fontFamily = isHindi
      ? "'Mangal', 'Noto Sans Devanagari', 'Nirmala UI', 'Arial Unicode MS', sans-serif"
      : "'Times New Roman', 'Georgia', serif"
    const escaped = content.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    return `<!DOCTYPE html>
<html lang="${isHindi ? 'hi' : 'en'}"
      xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="UTF-8"/>
<title>Legal Letter — PWD District Div-II Udaipur</title>
<!--[if gte mso 9]><xml><w:WordDocument><w:View>Print</w:View><w:Zoom>100</w:Zoom></w:WordDocument></xml><![endif]-->
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;700&display=swap" rel="stylesheet">
<style>
  @page {
    size: A4 portrait;
    margin-top: 15mm;
    margin-bottom: 15mm;
    margin-left: 30mm;   /* wider left — official doc standard */
    margin-right: 20mm;
    marks: none;
  }
  *, *::before, *::after { box-sizing: border-box; }
  body {
    font-family: ${fontFamily};
    font-size: 13pt;
    line-height: 1.9;
    color: #1a1a1a;
    margin: 0;
    padding: 0;
    background: #fff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .wrap {
    max-width: 165mm;
    margin: 0 auto;
  }
  /* Office header — centred, bold */
  .office-header {
    text-align: center;
    margin-bottom: 18px;
    border-bottom: 2px solid #003580;
    padding-bottom: 10px;
  }
  .office-header .office-name {
    font-size: 14pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #003580;
  }
  .office-header .dept-name {
    font-size: 12pt;
    font-weight: bold;
    margin-top: 3px;
    color: #003580;
  }
  /* क्रमांक / दिनांक row */
  .ref-date-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 16px;
    font-size: 12pt;
  }
  /* Addressee block */
  .addressee {
    margin-bottom: 16px;
    font-size: 12pt;
  }
  /* विषय / सन्दर्भ lines */
  .subject-line {
    font-weight: bold;
    margin-bottom: 8px;
    font-size: 12pt;
  }
  .ref-line {
    margin-bottom: 16px;
    font-size: 12pt;
  }
  /* Body paragraphs */
  p {
    text-align: justify;
    margin-bottom: 10px;
    font-size: 13pt;
    line-height: 1.9;
  }
  pre {
    font-family: inherit;
    white-space: pre-wrap;
    font-size: 13pt;
    line-height: 1.9;
    text-align: justify;
    margin: 0;
  }
  /* Signature block — right aligned with 40px spacer */
  .signature-block {
    margin-top: 32px;
    text-align: right;
  }
  .signature-block .spacer { height: 40px; }
  .signature-block .sig-name { font-weight: bold; }
  .signature-block .sig-desig { font-size: 11pt; }
  /* CC / प्रतिलिपि section */
  .cc-section {
    margin-top: 24px;
    font-size: 11pt;
    border-top: 1px solid #aaa;
    padding-top: 10px;
  }
  /* Hide screen-only elements */
  .hide-on-print { display: none !important; }
</style>
</head>
<body>
<div class="wrap contractor-output">
<pre>${escaped}</pre>
</div>
</body>
</html>`
  }

  const handlePrint = () => {
    const win = window.open('', '_blank')
    if (!win) return
    win.document.write(buildPrintHtml(draft, resultLang === 'hi'))
    win.document.close()
    const filename = `${(caseInfo?.title ?? 'legal-letter').slice(0, 60)}.pdf (Print)`
    setTimeout(() => {
      win.print()
      onNotify?.({ filename })
    }, 500)
  }

  // Export as .doc (Word-compatible HTML blob) — monorepo pattern
  const handleExportWord = () => {
    const html = buildPrintHtml(draft, resultLang === 'hi')
    const safeTitle = (caseInfo?.title ?? 'legal-letter')
      .replace(/[^a-zA-Z0-9\u0900-\u097F _-]/g, '')
      .trim()
      .slice(0, 60) || 'legal-letter'
    const filename = `${safeTitle}.doc`
    const blob = new Blob(['\ufeff', html], { type: 'application/msword' })
    const blobUrl = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = blobUrl
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    setTimeout(() => {
      URL.revokeObjectURL(blobUrl)
      onNotify?.({ filename })
    }, 500)
  }

  const label = TYPE_LABELS[type][lang === 'hi' ? 'hi' : 'en']

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div role="dialog" aria-modal="true" aria-labelledby="draft-title" className="bg-white rounded-2xl shadow-2xl w-full max-w-3xl max-h-[92vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <div className="flex items-center gap-2">
            <Wand2 className="w-5 h-5 text-legal-700" />
            <h2 id="draft-title" className="font-semibold text-gray-800">{label}</h2>
            {caseInfo && <span className="text-xs text-gray-400 hidden sm:block">— {caseInfo.title}</span>}
          </div>
          <button aria-label={t('close', lang)} onClick={onClose} className="p-1 hover:bg-gray-100 rounded-lg"><X className="w-5 h-5" /></button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {/* Language */}
          <div className="flex gap-2 items-center">
            <span className="text-xs font-medium text-gray-500">{t('language', lang)}:</span>
            {(['en', 'hi'] as Lang[]).map(l => (
              <button key={l} onClick={() => setDraftLang(l)}
                className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${draftLang === l ? 'bg-legal-700 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}>
                {l === 'en' ? 'English' : 'हिंदी'}
              </button>
            ))}
          </div>

          <p className="text-xs text-gray-600">
            {labelFor(
              'Generating sends case details, selected letter excerpts, and your instructions to OpenAI. Improve Letter also sends the full original. Revision sends the current draft.',
              'ड्राफ्ट बनाने पर मामले की जानकारी, चुने हुए पत्रों के अंश और आपके निर्देश OpenAI को भेजे जाते हैं। सुधार के लिए पूरा मूल पत्र और संशोधन के लिए मौजूदा ड्राफ्ट भेजा जाता है।',
            )}
          </p>
          {sources.length > 0 && (
            <div className="border border-blue-100 rounded-lg overflow-hidden">
              <button onClick={() => setShowChain(!showChain)} aria-expanded={showChain}
                className="w-full flex items-center justify-between px-3 py-2 bg-blue-50 text-xs font-medium text-blue-700 hover:bg-blue-100">
                <span>{labelFor('Source letters', 'स्रोत पत्र')} ({selectedSources.length}/{sources.length})</span>
                {showChain ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
              </button>
              {showChain && (
                <div className="p-2 space-y-2 max-h-48 overflow-y-auto">
                  {sources.map(source => (
                    <label key={source.id} className="text-xs text-gray-700 flex items-start gap-2">
                      <input type="checkbox" checked={!excludedIds.includes(source.id)} disabled={loading || (type === 'improve' && source.id === correspondence?.id)}
                        onChange={event => {
                          const include = event.target.checked
                          setExcludedIds(ids => include ? ids.filter(id => id !== source.id) : [...ids, source.id])
                        }} />
                      <span>{source.date} · {source.referenceNumber && `${source.referenceNumber} · `}{source.subject || source.subject_hi}</span>
                    </label>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Opposing parties info */}
          {caseInfo?.opposingParties && caseInfo.opposingParties.length > 0 && (
            <div className="bg-gray-50 rounded-lg p-3 text-xs text-gray-600">
              <p className="font-medium text-gray-700 mb-1">
                {lang === 'hi' ? 'विपक्षी अधिकारी (AI संदर्भ में शामिल)' : 'Opposing officers (included in AI context)'}
              </p>
              {caseInfo.opposingParties.map((p, i) => (
                <p key={i}>{p.designation}: {p.name} — {p.department}</p>
              ))}
            </div>
          )}

          {/* Payment fields */}
          {(type === 'payment_demand' || type === 'reminder') && (
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="label">{t('amount', lang)} (₹)</label>
                <input type="number" className="input-field" value={amount} onChange={e => setAmount(e.target.value)} placeholder="21996292" />
              </div>
              <div>
                <label className="label">{t('interestRate', lang)}</label>
                <input type="number" step="0.1" className="input-field" value={interestRate} onChange={e => setInterestRate(e.target.value)} />
              </div>
              <div>
                <label className="label">{t('daysOverdue', lang)}</label>
                <input type="number" className="input-field" value={daysOverdue} onChange={e => setDaysOverdue(e.target.value)} />
              </div>
              {payment && (
                <div className="col-span-3 bg-gray-50 rounded-lg px-3 py-2 text-xs text-gray-700">
                  {labelFor('Simple interest', 'साधारण ब्याज')} = ₹{payment.interest.toLocaleString('en-IN')}
                  {' · '}{labelFor('Total', 'कुल')} = ₹{payment.total.toLocaleString('en-IN')}
                </div>
              )}
            </div>
          )}

          {/* Escalation fields */}
          {type === 'escalation' && (
            <div className="space-y-3">
              <div>
                <label className="label">{t('escalateTo', lang)}</label>
                <select className="input-field" value={escalateTo} onChange={e => setEscalateTo(e.target.value)}>
                  <option value="Chief Engineer">{t('chiefEngineer', lang)}</option>
                  <option value="Additional Chief Engineer">{t('additionalChiefEngineer', lang)}</option>
                  <option value="Superintending Engineer">{t('superEngineer', lang)}</option>
                </select>
              </div>
              <div>
                <label className="label" htmlFor="draft-events">{labelFor('Documented events', 'दर्ज घटनाएँ')}</label>
                <textarea id="draft-events" className="input-field min-h-[100px]" value={negligence}
                  onChange={e => setNegligence(e.target.value)}
                  placeholder={labelFor('Describe documented events and dates', 'दर्ज घटनाएँ और तारीखें लिखें')} />
              </div>
            </div>
          )}

          {/* Additional context */}
          <div>
            <label className="label">{t('additionalContext', lang)}</label>
            <textarea className="input-field min-h-[60px]" value={context}
              onChange={e => setContext(e.target.value)}
              placeholder={lang === 'hi' ? 'कोई विशेष निर्देश...' : 'Any specific points to include...'} />
          </div>

          {error && <p role="alert" className="text-red-600 text-sm bg-red-50 p-3 rounded-lg">{error}</p>}

          {/* Generated draft */}
          {review && (
            <div className="border border-gray-200 rounded-xl">
              <div className="flex items-center justify-between px-4 py-2 bg-gray-50 rounded-t-xl border-b">
                <span className="text-sm font-medium text-gray-600">{t('generatedDraft', lang)}</span>
                <div className="flex gap-2">
                  <button onClick={handleCopy} className="flex items-center gap-1 text-xs px-3 py-1 bg-white border rounded-md hover:bg-gray-50">
                    {copied ? <Check className="w-3 h-3 text-green-500" /> : <Copy className="w-3 h-3" />}
                    {copied ? t('copied', lang) : t('copy', lang)}
                  </button>
                  <button onClick={handlePrint} className="flex items-center gap-1 text-xs px-3 py-1 bg-legal-700 text-white rounded-md hover:bg-legal-600">
                    <Printer className="w-3 h-3" /> Print
                  </button>
                  <button onClick={handleExportWord} className="flex items-center gap-1 text-xs px-3 py-1 bg-emerald-700 text-white rounded-md hover:bg-emerald-800">
                    <FileDown className="w-3 h-3" /> Word
                  </button>
                </div>
              </div>
              <textarea aria-label={t('generatedDraft', lang)} value={draft} disabled={loading}
                onChange={event => setDraft(event.target.value)}
                className={`w-full min-h-64 p-4 text-sm text-gray-700 leading-relaxed resize-y ${resultLang === 'hi' ? 'font-devanagari text-base' : 'font-sans'}`} />
              {review && (
                <div className="border-t p-4 space-y-2 text-sm text-gray-700">
                  <h3 className="font-semibold">{labelFor('Review before use', 'उपयोग से पहले जाँचें')}</h3>
                  <p>{labelFor('Verify references, figures, legal claims, and placeholders against the originals.', 'संदर्भ, राशि, कानूनी दावे और रिक्त स्थान मूल दस्तावेज़ों से मिलाएँ।')}</p>
                  {review.checks.length > 0 && (
                    <ul className="list-disc pl-5">{review.checks.map((check, index) => <li key={index}>{check}</li>)}</ul>
                  )}
                  {usedSources.length > 0 && (
                    <>
                      <h4 className="font-medium">{labelFor('Sources reported by AI', 'AI द्वारा बताए गए स्रोत')}</h4>
                      <ul className="list-disc pl-5">
                        {usedSources.map(source => <li key={source.id}>{source.date} · {source.referenceNumber && `${source.referenceNumber} · `}{source.subject || source.subject_hi}</li>)}
                      </ul>
                    </>
                  )}
                </div>
              )}
              <div className="border-t p-4 space-y-2">
                <label className="label" htmlFor="draft-revision">{labelFor('Revision instructions', 'संशोधन निर्देश')}</label>
                <textarea id="draft-revision" className="input-field" value={revision} disabled={loading}
                  onChange={event => setRevision(event.target.value)} />
                <button className="btn-secondary" disabled={loading || !revision.trim() || !draft.trim()}
                  onClick={() => handleGenerate(true)}>{labelFor('Revise draft', 'ड्राफ्ट संशोधित करें')}</button>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t flex gap-3 justify-end flex-wrap">
          {loading && <button onClick={cancelRequest} className="btn-secondary">{labelFor('Cancel request', 'अनुरोध रद्द करें')}</button>}
          <button onClick={onClose} className="btn-secondary">{t('close', lang)}</button>
          {review && (
            <button onClick={() => handleGenerate()} disabled={loading} className="btn-secondary flex items-center gap-2">
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
              {t('regenerate', lang)}
            </button>
          )}
          {review && (
            <button disabled={loading || !draft.trim()} onClick={() => { onUseDraft(draft.trim(), resultLang); onClose() }} className="btn-primary">
              {t('useThisDraft', lang)}
            </button>
          )}
          {!review && (
            <button onClick={() => handleGenerate()} disabled={loading} className="btn-primary flex items-center gap-2">
              <Wand2 className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
              {loading ? t('generating', lang) : t('generate', lang)}
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
