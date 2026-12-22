/**
 * LandingHub.tsx  —  International-Standard Landing Page
 * ────────────────────────────────────────────────────────
 * Sections (top → bottom)
 *  1. Top Nav Bar        — brand, lang toggle, settings, sync
 *  2. Hero Banner        — animated gradient mesh, tagline, trust strip
 *  3. Primary CTA Rail   — Upload Input · Download Output · PDF Preview (always visible)
 *  4. Stats Dashboard    — 6 live KPI tiles
 *  5. Two-column layout
 *       LEFT  — Matters Board (kanban-style status columns)
 *       RIGHT — Document Intake (JSON/PDF drop zone) + Recent Output + Quick Nav
 *  6. Output Download Center — JSON + CSV exports
 *  7. Compliance Ribbon  — ISO 15489, MoReq2010, POSH, BNS badges
 *  8. Footer
 *
 *  Modals: PDF Preview · Import Confirm · Export Options
 */

import { useRef, useState, useCallback, useEffect } from 'react'
import {
  Scale, Upload, Download, FileText, Briefcase, WandSparkles,
  RefreshCw, Eye, TriangleExclamationPoint, Clock, IndianRupee,
  FolderOpen, CircleCheckBig, CircleX, File, FilePlus,
  ArrowRight, ChevronRight, Globe, Settings, FileDown,
  Layers, TrendingUp, Shield, Zap,
  X, ExternalLink, BookOpen,
  FileBraces, FileChartColumn,
  ChevronDown,
  CircleDot, CircleCheck,
} from 'lucide-react'
import type { Case, Correspondence, Lang } from '../types'
import { format, differenceInDays } from 'date-fns'
import { indiaCalendarDate, isOverdue } from '../lib/replyDeadline'
import { DataManager } from '../lib/dataManager'
import type { NotifyOptions } from '../hooks/useOutputNotification'

// ─────────────────────────────────────────────────────────────────────────────
// Types
// ─────────────────────────────────────────────────────────────────────────────

interface Props {
  cases: Case[]
  items: Correspondence[]
  lang: Lang
  onToggleLang: () => void
  onOpenSettings: () => void
  onTabChange: (tab: 'dashboard' | 'cases' | 'correspondence' | 'timeline') => void
  onSync: () => void
  syncing: boolean
  lastSync: string | null
  syncError: string | null
  onAdd: (item: Omit<Correspondence, 'id' | 'createdAt' | 'updatedAt'>) => void
  onAddCase: (c: Omit<Case, 'id' | 'createdAt'>) => void
  onNotify?: (opts: NotifyOptions) => void
}

type MatterStatus = 'active' | 'pending' | 'stalled' | 'closed'

interface MatterDef {
  code: string
  label: string
  label_hi: string
  color: string
  accentBg: string
  status: MatterStatus
  lastAction: string
  party: string
  forum: string
}

// ─────────────────────────────────────────────────────────────────────────────
// Static data
// ─────────────────────────────────────────────────────────────────────────────

const MATTERS: MatterDef[] = [
  { code: 'PREU02', label: 'Premlata vs Anil Khichi',   label_hi: 'प्रेमलता बनाम अनिल खीची',   color: 'bg-red-500',     accentBg: 'bg-red-50 border-red-200',     status: 'active',  lastAction: '21.12.2026 — DOC1–DOC4 finalised',         party: 'Smt. Premlata Jain, AAO, PWD-DD2', forum: 'ICC + Mahila PS + SE + ACE' },
  { code: 'PREU01', label: 'Premlata vs Deepak Pareek', label_hi: 'प्रेमलता बनाम दीपक पारीख', color: 'bg-orange-500',  accentBg: 'bg-orange-50 border-orange-200', status: 'stalled', lastAction: 'ACE inquiry stalled — 173+ days',            party: 'Smt. Premlata Jain, AAO, PWD-DD2', forum: 'ICC PWD Division I (Nisha Vyas)' },
  { code: 'BLLODHA', label: 'BL-Lodha — Hitesh Bhandari', label_hi: 'बीएल-लोधा — हितेश भंडारी', color: 'bg-blue-500', accentBg: 'bg-blue-50 border-blue-200',     status: 'closed',  lastAction: '11.12.2026 — Notice reply finalised',       party: 'BL-Lodha Sub-matter',              forum: 'Legal Notice Reply' },
  { code: 'EMDNK', label: 'Neel Kanth — EMD Refund',   label_hi: 'नील कंठ — EMD वापसी',       color: 'bg-green-500',  accentBg: 'bg-green-50 border-green-200',   status: 'pending', lastAction: '01.10.2026 — Refund application filed',      party: 'Neel Kanth',                       forum: 'Deposit Refund Application' },
  { code: 'AMLIFALA', label: 'Amli Fala — Forest Land', label_hi: 'आमली फाला — वन भूमि',     color: 'bg-emerald-500', accentBg: 'bg-emerald-50 border-emerald-200', status: 'pending', lastAction: '05.04.2026 — Seed documents generated',    party: 'Forest Land Matter',               forum: 'Written Order / Clearance' },
  { code: 'OFFICENOTE', label: 'Office Note (Pending)', label_hi: 'कार्यालय नोट (लंबित)',     color: 'bg-slate-400',  accentBg: 'bg-slate-50 border-slate-200',   status: 'pending', lastAction: 'Awaiting inputs',                           party: '—',                                forum: 'Internal Note' },
]

const STATUS_CFG: Record<MatterStatus, { label: string; label_hi: string; cls: string; dot: string }> = {
  active:  { label: 'Active',   label_hi: 'सक्रिय',   cls: 'bg-red-100 text-red-700 border-red-200',      dot: 'bg-red-500 animate-pulse' },
  pending: { label: 'Pending',  label_hi: 'लंबित',    cls: 'bg-amber-100 text-amber-700 border-amber-200', dot: 'bg-amber-400' },
  stalled: { label: 'Stalled',  label_hi: 'रुका हुआ', cls: 'bg-orange-100 text-orange-700 border-orange-200', dot: 'bg-orange-400' },
  closed:  { label: 'Closed',   label_hi: 'निराकृत',  cls: 'bg-green-100 text-green-700 border-green-200',  dot: 'bg-green-500' },
}

const COMPLIANCE_BADGES = [
  { label: 'ISO 15489-1:2016', title: 'Records Management', color: 'border-blue-300 text-blue-700 bg-blue-50' },
  { label: 'MoReq2010',        title: 'EU Records Standard', color: 'border-indigo-300 text-indigo-700 bg-indigo-50' },
  { label: 'POSH Act 2013',    title: 'Sexual Harassment Prevention', color: 'border-purple-300 text-purple-700 bg-purple-50' },
  { label: 'BNS 2023',         title: 'Bharatiya Nyaya Sanhita', color: 'border-rose-300 text-rose-700 bg-rose-50' },
  { label: 'Raj. Rules 1971',  title: 'Rajasthan Service Rules', color: 'border-teal-300 text-teal-700 bg-teal-50' },
  { label: 'Vishakha 1997',    title: 'Landmark SC Guidelines', color: 'border-amber-300 text-amber-700 bg-amber-50' },
  { label: 'Art. 21 Const.',   title: 'Right to Dignity', color: 'border-green-300 text-green-700 bg-green-50' },
]

// ─────────────────────────────────────────────────────────────────────────────
// Sub-components
// ─────────────────────────────────────────────────────────────────────────────

/** Animated gradient mesh background blobs */
function MeshBackground() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none" aria-hidden>
      <div className="absolute -top-32 -left-32 w-[480px] h-[480px] rounded-full bg-blue-500/10 blur-3xl" />
      <div className="absolute top-0 right-0 w-[400px] h-[400px] rounded-full bg-indigo-500/10 blur-3xl" />
      <div className="absolute bottom-0 left-1/4 w-[520px] h-[320px] rounded-full bg-amber-400/8 blur-3xl" />
      {/* Geometric lines */}
      <svg className="absolute inset-0 w-full h-full opacity-5" aria-hidden>
        <defs>
          <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
            <path d="M 40 0 L 0 0 0 40" fill="none" stroke="white" strokeWidth="0.5" />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#grid)" />
      </svg>
    </div>
  )
}

// ── PDF Preview Modal ─────────────────────────────────────────────────────────

function PdfPreviewModal({ onClose, lang }: { onClose: () => void; lang: Lang }) {
  const [pdfUrl, setPdfUrl] = useState<string | null>(null)
  const [fileName, setFileName] = useState('')
  const [dragging, setDragging] = useState(false)
  const fileRef = useRef<HTMLInputElement>(null)

  const handleFile = (file: File) => {
    if (!file.type.includes('pdf') && !file.name.toLowerCase().endsWith('.pdf')) return
    if (pdfUrl) URL.revokeObjectURL(pdfUrl)
    setPdfUrl(URL.createObjectURL(file))
    setFileName(file.name)
  }

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  // Keyboard close
  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [onClose])

  return (
    <div
      role="dialog" aria-modal aria-label="PDF Preview"
      className="fixed inset-0 z-50 flex items-center justify-center p-3 bg-black/70 backdrop-blur-sm"
      onClick={e => { if (e.target === e.currentTarget) onClose() }}
    >
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-5xl max-h-[96vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-3 bg-legal-800 rounded-t-2xl shrink-0">
          <div className="flex items-center gap-2 text-white min-w-0">
            <Eye className="w-5 h-5 text-amber-400 shrink-0" />
            <span className="font-bold text-sm truncate">
              {lang === 'hi' ? 'PDF पूर्वावलोकन' : 'PDF Preview'}
            </span>
            {fileName && (
              <span className="hidden sm:inline text-blue-200 text-xs font-normal truncate max-w-xs">
                — {fileName}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {pdfUrl && (
              <>
                <a
                  href={pdfUrl} target="_blank" rel="noopener"
                  className="flex items-center gap-1 text-xs px-3 py-1.5 bg-white/15 hover:bg-white/25 text-white rounded-lg transition-colors"
                >
                  <ExternalLink className="w-3 h-3" />
                  <span className="hidden sm:inline">{lang === 'hi' ? 'नई टैब' : 'Open tab'}</span>
                </a>
                <a
                  href={pdfUrl} download={fileName}
                  className="flex items-center gap-1 text-xs px-3 py-1.5 bg-amber-500 hover:bg-amber-400 text-white rounded-lg transition-colors"
                >
                  <Download className="w-3 h-3" />
                  <span className="hidden sm:inline">{lang === 'hi' ? 'डाउनलोड' : 'Download'}</span>
                </a>
                <button
                  onClick={() => { setPdfUrl(null); setFileName('') }}
                  className="text-xs px-2 py-1.5 bg-white/10 hover:bg-white/20 text-white rounded-lg transition-colors"
                  title="Load another PDF"
                >
                  <Upload className="w-3.5 h-3.5" />
                </button>
              </>
            )}
            <button onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors" aria-label="Close">
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-hidden min-h-0">
          {!pdfUrl ? (
            <div
              className={`h-full min-h-96 flex flex-col items-center justify-center m-4 rounded-xl border-2 border-dashed transition-all cursor-pointer
                ${dragging ? 'border-legal-500 bg-legal-50 scale-[1.01]' : 'border-gray-200 hover:border-legal-400 hover:bg-gray-50'}`}
              onDrop={onDrop}
              onDragOver={e => { e.preventDefault(); setDragging(true) }}
              onDragLeave={() => setDragging(false)}
              onClick={() => fileRef.current?.click()}
            >
              <div className="w-20 h-20 rounded-2xl bg-red-50 border-2 border-red-100 flex items-center justify-center mb-4">
                <FileText className="w-10 h-10 text-red-400" />
              </div>
              <p className="font-bold text-gray-700 text-lg mb-1">
                {lang === 'hi' ? 'PDF फ़ाइल खींचें या चुनें' : 'Drop a PDF or click to browse'}
              </p>
              <p className="text-sm text-gray-400 mb-6">
                {lang === 'hi' ? 'A4 · ISO 32000 · अधिकतम 50MB' : 'A4 · ISO 32000 · Max 50 MB'}
              </p>
              <button className="px-6 py-2.5 bg-legal-700 hover:bg-legal-600 text-white rounded-xl text-sm font-semibold transition-colors shadow-md">
                {lang === 'hi' ? 'फ़ाइल चुनें' : 'Choose File'}
              </button>
              <input ref={fileRef} type="file" accept=".pdf,application/pdf" className="hidden"
                onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f) }} />
            </div>
          ) : (
            <iframe
              src={`${pdfUrl}#toolbar=1&view=FitH`}
              title="PDF Preview"
              className="w-full h-full border-0"
              style={{ minHeight: '70vh' }}
            />
          )}
        </div>

        {/* Footer info */}
        {!pdfUrl && (
          <div className="px-5 py-2 bg-gray-50 border-t border-gray-100 rounded-b-2xl shrink-0">
            <p className="text-xs text-gray-400 text-center">
              {lang === 'hi'
                ? 'फ़ाइलें स्थानीय रूप से खोली जाती हैं · कोई डेटा अपलोड नहीं होता'
                : 'Files open locally — no data is uploaded to any server'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

// ── Export Options Modal ──────────────────────────────────────────────────────

function ExportModal({
  onClose, onExportJSON, onExportCSV, exportStatus, lang,
}: {
  onClose: () => void
  onExportJSON: () => void
  onExportCSV: () => void
  exportStatus: 'idle' | 'working' | 'done'
  lang: Lang
}) {
  useEffect(() => {
    const h = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [onClose])

  return (
    <div
      role="dialog" aria-modal aria-label="Export Options"
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
      onClick={e => { if (e.target === e.currentTarget) onClose() }}
    >
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-sm overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <Download className="w-5 h-5 text-green-600" />
            <h3 className="font-bold text-gray-800 text-sm">
              {lang === 'hi' ? 'आउटपुट डाउनलोड' : 'Download Output'}
            </h3>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg hover:bg-gray-100 text-gray-400">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-5 space-y-3">
          <button
            onClick={onExportJSON}
            disabled={exportStatus === 'working'}
            className="w-full flex items-center gap-3 p-4 rounded-xl border-2 border-green-100 bg-green-50 hover:bg-green-100 hover:border-green-200 transition-all group text-left disabled:opacity-60"
          >
            <div className="w-10 h-10 rounded-xl bg-green-600 flex items-center justify-center shrink-0">
              <FileBraces className="w-5 h-5 text-white" />
            </div>
            <div>
              <p className="font-bold text-gray-800 text-sm">
                {lang === 'hi' ? 'JSON बैकअप' : 'JSON Backup'}
              </p>
              <p className="text-xs text-gray-500">
                {lang === 'hi' ? 'पूर्ण डेटा बैकअप · पुनर्स्थापना योग्य' : 'Full data backup · Restorable'}
              </p>
            </div>
            <ArrowRight className="w-4 h-4 text-green-600 ml-auto group-hover:translate-x-0.5 transition-transform" />
          </button>

          <button
            onClick={onExportCSV}
            disabled={exportStatus === 'working'}
            className="w-full flex items-center gap-3 p-4 rounded-xl border-2 border-blue-100 bg-blue-50 hover:bg-blue-100 hover:border-blue-200 transition-all group text-left disabled:opacity-60"
          >
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center shrink-0">
              <FileChartColumn className="w-5 h-5 text-white" />
            </div>
            <div>
              <p className="font-bold text-gray-800 text-sm">
                {lang === 'hi' ? 'CSV स्प्रेडशीट' : 'CSV Spreadsheet'}
              </p>
              <p className="text-xs text-gray-500">
                {lang === 'hi' ? 'Excel / Sheets के लिए' : 'For Excel / Google Sheets'}
              </p>
            </div>
            <ArrowRight className="w-4 h-4 text-blue-600 ml-auto group-hover:translate-x-0.5 transition-transform" />
          </button>

          {exportStatus === 'working' && (
            <div className="flex items-center justify-center gap-2 py-2 text-sm text-gray-500">
              <RefreshCw className="w-4 h-4 animate-spin" />
              {lang === 'hi' ? 'निर्यात हो रहा है…' : 'Exporting…'}
            </div>
          )}
          {exportStatus === 'done' && (
            <div className="flex items-center justify-center gap-2 py-2 text-sm text-green-600 font-semibold">
              <CircleCheckBig className="w-4 h-4" />
              {lang === 'hi' ? 'डाउनलोड हो गया!' : 'Downloaded!'}
            </div>
          )}
        </div>

        <div className="px-5 py-3 bg-gray-50 border-t border-gray-100 rounded-b-2xl">
          <p className="text-xs text-gray-400 text-center">
            {lang === 'hi'
              ? 'डेटा आपके डिवाइस पर सुरक्षित है'
              : 'Data is stored locally on your device'}
          </p>
        </div>
      </div>
    </div>
  )
}

// ── Upload Zone ───────────────────────────────────────────────────────────────

function UploadZone({ onImported, lang }: { onImported: () => void; lang: Lang }) {
  const [dragging, setDragging] = useState(false)
  const [status, setStatus] = useState<'idle' | 'processing' | 'success' | 'error'>('idle')
  const [msg, setMsg] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  const processFile = async (file: File) => {
    if (!file.name.endsWith('.json')) {
      setStatus('error')
      setMsg(lang === 'hi' ? 'केवल .json फ़ाइल स्वीकार है' : 'Only .json backup files accepted')
      setTimeout(() => { setStatus('idle'); setMsg('') }, 3000)
      return
    }
    setStatus('processing')
    setMsg(lang === 'hi' ? 'आयात हो रहा है…' : 'Importing…')
    try {
      const text = await file.text()
      await DataManager.importFromJSON(text)
      setStatus('success')
      setMsg(lang === 'hi' ? 'आयात सफल — रीफ्रेश हो रहा है' : 'Import successful — reloading…')
      setTimeout(() => { onImported(); window.location.reload() }, 1200)
    } catch {
      setStatus('error')
      setMsg(lang === 'hi' ? 'अमान्य फ़ाइल या आयात विफल' : 'Invalid file or import failed')
      setTimeout(() => { setStatus('idle'); setMsg('') }, 3000)
    }
  }

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) processFile(file)
  }, [lang])

  const borderCls = dragging
    ? 'border-legal-500 bg-legal-50 scale-[1.01]'
    : status === 'success' ? 'border-green-400 bg-green-50'
    : status === 'error'   ? 'border-red-400 bg-red-50'
    : 'border-gray-200 hover:border-legal-400 hover:bg-gray-50'

  return (
    <div
      role="region" aria-label="Upload Input"
      className={`relative border-2 border-dashed rounded-2xl p-5 text-center transition-all cursor-pointer ${borderCls}`}
      onDrop={onDrop}
      onDragOver={e => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onClick={() => status === 'idle' && fileRef.current?.click()}
    >
      <input ref={fileRef} type="file" accept=".json" className="hidden"
        onChange={e => { const f = e.target.files?.[0]; if (f) processFile(f) }} />

      {status === 'idle' && (
        <>
          <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto mb-3">
            <Upload className="w-6 h-6 text-blue-500" />
          </div>
          <p className="font-bold text-gray-700 text-sm">
            {lang === 'hi' ? 'JSON बैकअप अपलोड करें' : 'Upload JSON Backup'}
          </p>
          <p className="text-xs text-gray-400 mt-1">
            {lang === 'hi' ? 'फ़ाइल खींचें या क्लिक करें · .json' : 'Drag & drop or click · .json'}
          </p>
        </>
      )}
      {status === 'processing' && (
        <div className="py-2">
          <RefreshCw className="w-8 h-8 text-legal-600 mx-auto mb-2 animate-spin" />
          <p className="text-sm text-gray-600 font-medium">{msg}</p>
        </div>
      )}
      {status === 'success' && (
        <div className="py-2">
          <CircleCheckBig className="w-8 h-8 text-green-500 mx-auto mb-2" />
          <p className="text-sm text-green-700 font-semibold">{msg}</p>
        </div>
      )}
      {status === 'error' && (
        <div className="py-2">
          <CircleX className="w-8 h-8 text-red-500 mx-auto mb-2" />
          <p className="text-sm text-red-700 font-semibold">{msg}</p>
        </div>
      )}
    </div>
  )
}

// ── Stat Tile ─────────────────────────────────────────────────────────────────

function StatTile({
  icon: Icon, value, label, sublabel, color, bgColor, onClick,
}: {
  icon: React.ComponentType<{ className?: string }>
  value: string | number
  label: string
  sublabel?: string
  color: string
  bgColor: string
  onClick?: () => void
}) {
  return (
    <div
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onClick={onClick}
      onKeyDown={e => { if (onClick && (e.key === 'Enter' || e.key === ' ')) onClick() }}
      className={`bg-white/95 backdrop-blur-sm rounded-2xl p-4 border border-white/20 shadow-sm transition-all
        ${onClick ? 'cursor-pointer hover:shadow-lg hover:-translate-y-0.5 active:translate-y-0' : ''}`}
    >
      <div className={`w-10 h-10 rounded-xl ${bgColor} flex items-center justify-center mb-3`}>
        <Icon className={`w-5 h-5 ${color}`} />
      </div>
      <p className="text-2xl font-black text-gray-900 leading-none mb-1">{value}</p>
      <p className="text-xs font-semibold text-gray-600">{label}</p>
      {sublabel && <p className="text-xs text-gray-400 mt-0.5">{sublabel}</p>}
    </div>
  )
}

// ── Matter Card ───────────────────────────────────────────────────────────────

function MatterCard({
  matter, cases, items, lang, onView, expanded, onToggle,
}: {
  matter: MatterDef
  cases: Case[]
  items: Correspondence[]
  lang: Lang
  onView: () => void
  expanded: boolean
  onToggle: () => void
}) {
  const cfg = STATUS_CFG[matter.status]
  const linkedCases = cases.filter(c => c.title.toLowerCase().includes(matter.code.toLowerCase()))
  const linkedLetters = items.filter(i => linkedCases.some(c => c.id === i.caseId))

  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow overflow-hidden">
      {/* Card header — always visible */}
      <div
        className="flex items-center gap-3 p-4 cursor-pointer select-none"
        onClick={onToggle}
        role="button"
        tabIndex={0}
        aria-expanded={expanded}
        onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') onToggle() }}
      >
        {/* Color accent stripe */}
        <div className={`w-1 self-stretch rounded-full ${matter.color} shrink-0`} />

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-bold text-sm text-gray-900">
              {lang === 'hi' ? matter.label_hi : matter.label}
            </span>
            {/* Status badge */}
            <span className={`inline-flex items-center gap-1.5 text-xs px-2 py-0.5 rounded-full border font-semibold ${cfg.cls}`}>
              <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
              {lang === 'hi' ? cfg.label_hi : cfg.label}
            </span>
          </div>
          <p className="text-xs text-gray-400 mt-0.5 truncate font-mono">{matter.code}</p>
        </div>

        {/* Counts */}
        <div className="hidden sm:flex items-center gap-3 text-xs text-gray-400 shrink-0">
          <span className="flex items-center gap-1">
            <Briefcase className="w-3 h-3" />
            {linkedCases.length}
          </span>
          <span className="flex items-center gap-1">
            <FileText className="w-3 h-3" />
            {linkedLetters.length}
          </span>
        </div>

        <ChevronDown className={`w-4 h-4 text-gray-400 shrink-0 transition-transform duration-200 ${expanded ? 'rotate-180' : ''}`} />
      </div>

      {/* Expanded detail */}
      {expanded && (
        <div className="border-t border-gray-100 px-5 pb-4 pt-3 space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div>
              <p className="text-gray-400 uppercase tracking-wide font-bold mb-1">Party</p>
              <p className="text-gray-700 font-medium">{matter.party}</p>
            </div>
            <div>
              <p className="text-gray-400 uppercase tracking-wide font-bold mb-1">Forum</p>
              <p className="text-gray-700 font-medium">{matter.forum}</p>
            </div>
            <div className="sm:col-span-2">
              <p className="text-gray-400 uppercase tracking-wide font-bold mb-1">Last Action</p>
              <p className="text-gray-700 font-medium">{matter.lastAction}</p>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-1">
            <span className="inline-flex items-center gap-1 text-xs text-gray-500 bg-gray-50 px-2 py-1 rounded-lg">
              <Briefcase className="w-3 h-3" />
              {linkedCases.length} case{linkedCases.length !== 1 ? 's' : ''} linked
            </span>
            <span className="inline-flex items-center gap-1 text-xs text-gray-500 bg-gray-50 px-2 py-1 rounded-lg">
              <FileText className="w-3 h-3" />
              {linkedLetters.length} letter{linkedLetters.length !== 1 ? 's' : ''}
            </span>
          </div>

          <button
            onClick={e => { e.stopPropagation(); onView() }}
            className="inline-flex items-center gap-1.5 text-xs font-bold text-legal-700 hover:text-legal-600 transition-colors"
          >
            {lang === 'hi' ? 'पत्राचार देखें' : 'View correspondence'}
            <ArrowRight className="w-3 h-3" />
          </button>
        </div>
      )}
    </div>
  )
}

// ─────────────────────────────────────────────────────────────────────────────
// Main Component
// ─────────────────────────────────────────────────────────────────────────────

export default function LandingHub({
  cases, items, lang, onToggleLang, onOpenSettings,
  onTabChange, onSync, syncing, lastSync, syncError,
  onNotify,
}: Props) {
  const [showPdf, setShowPdf]           = useState(false)
  const [showExport, setShowExport]     = useState(false)
  const [exportStatus, setExportStatus] = useState<'idle' | 'working' | 'done'>('idle')
  const [expandedMatter, setExpandedMatter] = useState<string | null>(null)

  // ── Stats ──────────────────────────────────────────────────────────────────
  const today    = indiaCalendarDate()
  const pending  = items.filter(i => i.status === 'pending_reply' && !isOverdue(i, today)).length
  const overdue  = items.filter(i => isOverdue(i, today)).length
  const totalAmt = items
    .filter(i => i.amount && !['resolved', 'replied'].includes(i.status))
    .reduce((s, i) => s + (i.amount ?? 0), 0)
  const oldest = items
    .filter(i => !['resolved', 'replied'].includes(i.status))
    .sort((a, b) => a.date.localeCompare(b.date))[0]
  const oldestDays = oldest ? differenceInDays(new Date(), new Date(oldest.date)) : 0

  // ── Export handlers ────────────────────────────────────────────────────────
  const handleExportJSON = async () => {
    setExportStatus('working')
    try {
      const json = await DataManager.exportToJSON()
      const ts   = format(new Date(), 'yyyyMMdd-HHmm')
      DataManager.downloadFile(json, `lcm-backup-${ts}.json`, 'application/json')
      setExportStatus('done')
      onNotify?.({ filename: `lcm-backup-${ts}.json` })
      setTimeout(() => { setExportStatus('idle') }, 2500)
    } catch { setExportStatus('idle') }
  }

  const handleExportCSV = async () => {
    setExportStatus('working')
    try {
      await DataManager.downloadCSV()
      setExportStatus('done')
      onNotify?.({ filename: `legal-correspondence-${format(new Date(), 'yyyy-MM-dd')}.csv` })
      setTimeout(() => { setExportStatus('idle') }, 2500)
    } catch { setExportStatus('idle') }
  }

  // ── Upload handler (for primary CTA) ──────────────────────────────────────
  const handleUpload = async (file: File) => {
    if (!file.name.endsWith('.json')) return
    try {
      const text = await file.text()
      await DataManager.importFromJSON(text)
      window.location.reload()
    } catch { /* UploadZone in sidebar shows error */ }
  }

  // ── Recent items ───────────────────────────────────────────────────────────
  const recentItems = [...items]
    .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
    .slice(0, 5)

  // ── Active matters ─────────────────────────────────────────────────────────
  const activeMatterCount  = MATTERS.filter(m => m.status === 'active').length
  const pendingMatterCount = MATTERS.filter(m => m.status === 'pending' || m.status === 'stalled').length

  return (
    <div className="min-h-screen bg-gradient-to-br from-legal-900 via-legal-800 to-legal-700">

      {/* ═══════════════════════════════════════════════════════════════════
          TOP NAV BAR
      ═══════════════════════════════════════════════════════════════════ */}
      <nav className="sticky top-0 z-30 bg-legal-900/80 backdrop-blur-md border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between gap-3">
          {/* Brand */}
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 bg-amber-400 rounded-lg flex items-center justify-center shrink-0">
              <Scale className="w-4.5 h-4.5 text-legal-900" style={{ width: 18, height: 18 }} />
            </div>
            <div className="hidden sm:block min-w-0">
              <p className="text-white text-sm font-black leading-tight truncate">
                {lang === 'hi' ? 'कानूनी पत्राचार प्रबंधक' : 'Legal Correspondence Manager'}
              </p>
              <p className="text-blue-300 text-xs leading-tight">ISO 15489 · POSH 2013 · BNS 2023</p>
            </div>
          </div>

          {/* Nav links — hidden on mobile */}
          <div className="hidden lg:flex items-center gap-1">
            {([
              { label: lang === 'hi' ? 'डैशबोर्ड' : 'Dashboard', tab: 'dashboard' as const },
              { label: lang === 'hi' ? 'मामले' : 'Cases', tab: 'cases' as const },
              { label: lang === 'hi' ? 'पत्राचार' : 'Correspondence', tab: 'correspondence' as const },
              { label: lang === 'hi' ? 'समयरेखा' : 'Timeline', tab: 'timeline' as const },
            ] as const).map(({ label, tab }) => (
              <button
                key={tab}
                onClick={() => onTabChange(tab)}
                className="text-xs font-semibold text-white/70 hover:text-white px-3 py-1.5 rounded-lg hover:bg-white/10 transition-colors"
              >
                {label}
              </button>
            ))}
          </div>

          {/* Right controls */}
          <div className="flex items-center gap-2 shrink-0">
            {/* Sync */}
            <button
              onClick={onSync}
              disabled={syncing}
              title={syncError ?? (lastSync ? `Synced ${new Date(lastSync).toLocaleTimeString()}` : 'Luminaire Sync')}
              className={`flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg transition-colors
                ${syncError ? 'bg-red-500/80 text-white' : 'bg-amber-500 hover:bg-amber-400 text-white'} disabled:opacity-60`}
            >
              {syncError
                ? <CircleX className="w-3.5 h-3.5" />
                : lastSync && !syncing
                ? <CircleCheck className="w-3.5 h-3.5" />
                : <RefreshCw className={`w-3.5 h-3.5 ${syncing ? 'animate-spin' : ''}`} />}
              <span className="hidden sm:inline">{syncing ? (lang === 'hi' ? 'सिंक…' : 'Syncing…') : 'Sync'}</span>
            </button>

            {/* Lang toggle */}
            <button
              onClick={onToggleLang}
              className="flex items-center gap-1 text-xs font-semibold px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-white transition-colors"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang === 'en' ? 'हिंदी' : 'EN'}
            </button>

            {/* Settings */}
            <button
              onClick={onOpenSettings}
              className="p-2 rounded-lg bg-white/10 hover:bg-white/20 text-white transition-colors"
              aria-label="Settings"
            >
              <Settings className="w-4 h-4" />
            </button>
          </div>
        </div>
      </nav>

      {/* ═══════════════════════════════════════════════════════════════════
          HERO BANNER
      ═══════════════════════════════════════════════════════════════════ */}
      <section className="relative overflow-hidden pt-12 pb-10">
        <MeshBackground />
        <div className="relative max-w-7xl mx-auto px-4">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-amber-400/20 border border-amber-400/30 text-amber-300 text-xs font-bold mb-5 uppercase tracking-widest">
              <Shield className="w-3.5 h-3.5" />
              {lang === 'hi' ? 'सरकारी कानूनी पत्राचार प्रणाली' : 'Government Legal Records System'}
            </div>
            <h1 className="text-4xl sm:text-5xl font-black text-white leading-tight mb-4">
              {lang === 'hi' ? (
                <>ट्रैक करें · <span className="text-amber-400">ड्राफ्ट करें</span> · लड़ें</>
              ) : (
                <>Track · <span className="text-amber-400">Draft</span> · Fight</>
              )}
            </h1>
            <p className="text-blue-200 text-base leading-relaxed">
              {lang === 'hi'
                ? 'POSH, BNS, राजस्थान सेवा नियम — सम्पूर्ण कानूनी पत्राचार प्रबंधन'
                : 'Complete legal correspondence management under POSH Act, BNS 2023, and Rajasthan Service Rules'}
            </p>
          </div>

          {/* ── KPI STAT GRID ──────────────────────────────────────────────── */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <StatTile
              icon={Briefcase}
              value={cases.length}
              label={lang === 'hi' ? 'मामले' : 'Cases'}
              color="text-blue-600" bgColor="bg-blue-100"
              onClick={() => onTabChange('cases')}
            />
            <StatTile
              icon={FileText}
              value={items.length}
              label={lang === 'hi' ? 'पत्र' : 'Letters'}
              color="text-indigo-600" bgColor="bg-indigo-100"
              onClick={() => onTabChange('correspondence')}
            />
            <StatTile
              icon={Clock}
              value={pending}
              label={lang === 'hi' ? 'प्रतीक्षित' : 'Pending'}
              color="text-amber-600" bgColor="bg-amber-100"
              onClick={() => onTabChange('correspondence')}
            />
            <StatTile
              icon={TriangleExclamationPoint}
              value={overdue}
              label={lang === 'hi' ? 'विलंबित' : 'Overdue'}
              sublabel={overdue > 0 ? (lang === 'hi' ? 'तत्काल' : 'Urgent') : undefined}
              color="text-red-600" bgColor="bg-red-100"
              onClick={() => onTabChange('correspondence')}
            />
            <StatTile
              icon={IndianRupee}
              value={totalAmt > 0 ? `₹${(totalAmt / 100000).toFixed(1)}L` : '₹0'}
              label={lang === 'hi' ? 'जोखिम राशि' : 'At Risk'}
              color="text-rose-600" bgColor="bg-rose-100"
            />
            <StatTile
              icon={TrendingUp}
              value={oldestDays > 0 ? `${oldestDays}d` : '—'}
              label={lang === 'hi' ? 'सबसे पुराना' : 'Oldest'}
              color="text-orange-600" bgColor="bg-orange-100"
            />
          </div>
        </div>
      </section>

      {/* ═══════════════════════════════════════════════════════════════════
          PRIMARY CTA RAIL  —  Upload · Download · PDF Preview (always first)
      ═══════════════════════════════════════════════════════════════════ */}
      <section className="max-w-7xl mx-auto px-4 -mt-2 mb-6">
        <div className="bg-white/95 backdrop-blur-sm rounded-3xl shadow-2xl p-5 border border-white/30">
          {/* Section label */}
          <div className="flex items-center justify-between mb-5">
            <p className="text-xs font-black uppercase tracking-widest text-gray-400">
              {lang === 'hi' ? 'त्वरित क्रियाएँ' : 'Quick Actions'}
            </p>
            <span className="text-xs text-gray-300 font-mono">v3.0</span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
            {/* ① Upload Input  — primary CTA */}
            <label className={`flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
              shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
              bg-gradient-to-br from-blue-500 to-blue-600 hover:from-blue-400 hover:to-blue-500 shadow-blue-200
              lg:col-span-1`}
            >
              <Upload className="w-7 h-7" />
              <div>
                <p className="text-xs font-bold leading-tight">
                  {lang === 'hi' ? 'INPUT अपलोड' : 'Upload Input'}
                </p>
                <p className="text-xs opacity-80 font-normal mt-0.5 leading-tight">.json</p>
              </div>
              <input type="file" accept=".json" className="hidden"
                onChange={e => { const f = e.target.files?.[0]; if (f) handleUpload(f) }} />
            </label>

            {/* ② Download Output  — primary CTA */}
            <button
              onClick={() => setShowExport(true)}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-green-500 to-emerald-600 hover:from-green-400 hover:to-emerald-500 shadow-green-200"
            >
              <Download className="w-7 h-7" />
              <div>
                <p className="text-xs font-bold leading-tight">
                  {lang === 'hi' ? 'OUTPUT डाउनलोड' : 'Download Output'}
                </p>
                <p className="text-xs opacity-80 font-normal mt-0.5 leading-tight">JSON · CSV</p>
              </div>
            </button>

            {/* ③ PDF Preview  — primary CTA */}
            <button
              onClick={() => setShowPdf(true)}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-red-500 to-rose-600 hover:from-red-400 hover:to-rose-500 shadow-red-200"
            >
              <Eye className="w-7 h-7" />
              <div>
                <p className="text-xs font-bold leading-tight">
                  {lang === 'hi' ? 'PDF पूर्वावलोकन' : 'PDF Preview'}
                </p>
                <p className="text-xs opacity-80 font-normal mt-0.5 leading-tight">A4 · ISO 32000</p>
              </div>
            </button>

            {/* Divider — visible on lg */}
            <div className="hidden lg:flex items-center justify-center">
              <div className="w-px h-10 bg-gray-100" />
            </div>

            {/* ④ New Case */}
            <button
              onClick={() => onTabChange('cases')}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-indigo-500 to-indigo-600 hover:from-indigo-400 hover:to-indigo-500 shadow-indigo-200"
            >
              <Briefcase className="w-7 h-7" />
              <p className="text-xs font-bold leading-tight">{lang === 'hi' ? 'नया मामला' : 'New Case'}</p>
            </button>

            {/* ⑤ New Letter */}
            <button
              onClick={() => onTabChange('correspondence')}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-amber-500 to-orange-500 hover:from-amber-400 hover:to-orange-400 shadow-amber-200"
            >
              <FilePlus className="w-7 h-7" />
              <p className="text-xs font-bold leading-tight">{lang === 'hi' ? 'नया पत्र' : 'New Letter'}</p>
            </button>

            {/* ⑥ AI Draft */}
            <button
              onClick={() => onTabChange('correspondence')}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-purple-500 to-violet-600 hover:from-purple-400 hover:to-violet-500 shadow-purple-200"
            >
              <WandSparkles className="w-7 h-7" />
              <p className="text-xs font-bold leading-tight">{lang === 'hi' ? 'AI ड्राफ्ट' : 'AI Draft'}</p>
            </button>

            {/* ⑦ Timeline */}
            <button
              onClick={() => onTabChange('timeline')}
              className="flex flex-col items-center gap-2 p-4 rounded-2xl text-white font-semibold text-center
                shadow-lg cursor-pointer transition-all hover:-translate-y-1 hover:shadow-xl active:translate-y-0
                bg-gradient-to-br from-teal-500 to-cyan-600 hover:from-teal-400 hover:to-cyan-500 shadow-teal-200"
            >
              <Layers className="w-7 h-7" />
              <p className="text-xs font-bold leading-tight">{lang === 'hi' ? 'समयरेखा' : 'Timeline'}</p>
            </button>
          </div>

          {/* Quick note under the rail */}
          <p className="text-center text-xs text-gray-300 mt-4 font-medium">
            {lang === 'hi'
              ? 'सभी डेटा आपके डिवाइस पर सुरक्षित · कोई क्लाउड अपलोड नहीं'
              : 'All data stored locally on your device · No cloud upload required'}
          </p>
        </div>
      </section>

      {/* ═══════════════════════════════════════════════════════════════════
          OVERDUE ALERT BANNER
      ═══════════════════════════════════════════════════════════════════ */}
      {overdue > 0 && (
        <div className="max-w-7xl mx-auto px-4 mb-6">
          <div className="bg-red-500/90 backdrop-blur-sm rounded-2xl p-4 flex items-center gap-4 border border-red-400/30 shadow-lg">
            <div className="w-10 h-10 rounded-xl bg-red-600 flex items-center justify-center shrink-0">
              <TriangleExclamationPoint className="w-5 h-5 text-white" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-black text-white text-sm">
                {overdue} {lang === 'hi' ? `पत्र${overdue > 1 ? '' : ''} विलंबित` : `letter${overdue > 1 ? 's are' : ' is'} overdue`}
              </p>
              <p className="text-red-100 text-xs">
                {lang === 'hi' ? 'तत्काल उत्तर / कार्यवाही आवश्यक है' : 'Immediate response or escalation required'}
              </p>
            </div>
            <button
              onClick={() => onTabChange('correspondence')}
              className="flex items-center gap-1.5 px-4 py-2 bg-white text-red-600 rounded-xl text-xs font-black hover:bg-red-50 transition-colors whitespace-nowrap shadow-sm"
            >
              {lang === 'hi' ? 'अभी देखें' : 'Review now'}
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
        </div>
      )}

      {/* ═══════════════════════════════════════════════════════════════════
          TWO-COLUMN LAYOUT: Matters Board | Sidebar
      ═══════════════════════════════════════════════════════════════════ */}
      <div className="max-w-7xl mx-auto px-4 pb-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* ── LEFT: MATTERS BOARD ──────────────────────────────────────── */}
          <div className="lg:col-span-2 space-y-4">

            {/* Section header */}
            <div className="flex items-center justify-between">
              <h2 className="text-white font-black text-sm flex items-center gap-2">
                <FolderOpen className="w-4 h-4 text-amber-400" />
                {lang === 'hi' ? 'सक्रिय मामले (MATTERS)' : 'Active Matters'}
                <span className="ml-1 text-xs font-semibold text-white/50 bg-white/10 px-2 py-0.5 rounded-full">
                  {MATTERS.length}
                </span>
              </h2>
              <button
                onClick={() => onTabChange('cases')}
                className="text-xs text-blue-200 hover:text-white flex items-center gap-1 transition-colors font-semibold"
              >
                {lang === 'hi' ? 'सभी देखें' : 'View all'}
                <ChevronRight className="w-3 h-3" />
              </button>
            </div>

            {/* Status legend */}
            <div className="flex items-center gap-3 flex-wrap">
              {(Object.entries(STATUS_CFG) as [MatterStatus, typeof STATUS_CFG[MatterStatus]][]).map(([k, v]) => (
                <span key={k} className="inline-flex items-center gap-1.5 text-xs text-white/60 font-medium">
                  <span className={`w-2 h-2 rounded-full ${v.dot}`} />
                  {lang === 'hi' ? v.label_hi : v.label}
                </span>
              ))}
            </div>

            {/* Matter cards */}
            <div className="space-y-2">
              {MATTERS.map(m => (
                <MatterCard
                  key={m.code}
                  matter={m}
                  cases={cases}
                  items={items}
                  lang={lang}
                  expanded={expandedMatter === m.code}
                  onToggle={() => setExpandedMatter(expandedMatter === m.code ? null : m.code)}
                  onView={() => onTabChange('correspondence')}
                />
              ))}
            </div>

            {/* ── Summary row ───────────────────────────────────────── */}
            <div className="grid grid-cols-3 gap-3 mt-2">
              {[
                { icon: CircleDot, label: lang === 'hi' ? 'सक्रिय मामले' : 'Active', value: activeMatterCount,  color: 'text-red-400',   bg: 'bg-red-500/20' },
                { icon: Clock,     label: lang === 'hi' ? 'लंबित / रुके' : 'Pending/Stalled', value: pendingMatterCount, color: 'text-amber-400', bg: 'bg-amber-500/20' },
                { icon: CircleCheck, label: lang === 'hi' ? 'निराकृत' : 'Closed',  value: MATTERS.filter(m => m.status === 'closed').length, color: 'text-green-400', bg: 'bg-green-500/20' },
              ].map(({ icon: Icon, label, value, color, bg }) => (
                <div key={label} className={`${bg} rounded-xl px-4 py-3 flex items-center gap-3`}>
                  <Icon className={`w-5 h-5 ${color} shrink-0`} />
                  <div>
                    <p className="text-white font-black text-xl leading-none">{value}</p>
                    <p className={`text-xs font-semibold ${color} opacity-80`}>{label}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* ── RIGHT: SIDEBAR ───────────────────────────────────────────── */}
          <div className="space-y-4">

            {/* Upload Zone card */}
            <div className="bg-white/95 rounded-2xl p-4 shadow-lg border border-white/20">
              <h4 className="text-xs font-black text-gray-400 uppercase tracking-widest mb-3 flex items-center gap-2">
                <Upload className="w-3.5 h-3.5" />
                {lang === 'hi' ? 'INPUT अपलोड / पुनर्स्थापना' : 'Upload Input / Restore'}
              </h4>
              <UploadZone onImported={() => {}} lang={lang} />
              <p className="text-xs text-gray-400 mt-2 text-center">
                {lang === 'hi' ? 'JSON बैकअप · .json प्रारूप' : 'Accepts .json backup format'}
              </p>
            </div>

            {/* Recent Correspondence card */}
            <div className="bg-white/95 rounded-2xl p-4 shadow-lg border border-white/20">
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-xs font-black text-gray-400 uppercase tracking-widest flex items-center gap-2">
                  <FileDown className="w-3.5 h-3.5" />
                  {lang === 'hi' ? 'हालिया पत्राचार' : 'Recent Correspondence'}
                </h4>
                <span className="text-xs text-gray-300 bg-gray-100 px-2 py-0.5 rounded-full font-semibold">
                  {items.length}
                </span>
              </div>

              {recentItems.length === 0 ? (
                <div className="py-6 text-center">
                  <File className="w-8 h-8 text-gray-200 mx-auto mb-2" />
                  <p className="text-xs text-gray-400">
                    {lang === 'hi' ? 'कोई पत्र नहीं' : 'No letters yet'}
                  </p>
                </div>
              ) : (
                <div className="space-y-1.5">
                  {recentItems.map(item => {
                    const c = cases.find(c => c.id === item.caseId)
                    const isOvd = isOverdue(item, today)
                    return (
                      <button
                        key={item.id}
                        onClick={() => onTabChange('correspondence')}
                        className="w-full flex items-start gap-2.5 p-2.5 rounded-xl bg-gray-50 hover:bg-legal-50 hover:border-legal-100 border border-transparent transition-all text-left group"
                      >
                        <div className={`w-7 h-7 rounded-lg flex items-center justify-center shrink-0 mt-0.5
                          ${isOvd ? 'bg-red-100' : 'bg-gray-100'}`}>
                          <FileText className={`w-3.5 h-3.5 ${isOvd ? 'text-red-500' : 'text-gray-400'}`} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-xs font-bold text-gray-800 truncate group-hover:text-legal-700">
                            {item.subject}
                          </p>
                          <p className="text-xs text-gray-400 truncate">
                            {c?.title ?? '—'} · {format(new Date(item.date), 'dd MMM yy')}
                          </p>
                        </div>
                        {isOvd && (
                          <span className="text-xs text-red-500 font-bold shrink-0 mt-0.5">!</span>
                        )}
                      </button>
                    )
                  })}
                </div>
              )}

              <button
                onClick={() => onTabChange('correspondence')}
                className="mt-3 w-full flex items-center justify-center gap-1.5 py-2.5 text-xs font-bold text-legal-700 hover:text-legal-600 border border-legal-100 hover:border-legal-200 rounded-xl hover:bg-legal-50 transition-all"
              >
                {lang === 'hi' ? 'सभी पत्र देखें' : 'View all correspondence'}
                <ArrowRight className="w-3 h-3" />
              </button>
            </div>

            {/* Quick Nav Grid */}
            <div className="bg-white/95 rounded-2xl p-4 shadow-lg border border-white/20">
              <h4 className="text-xs font-black text-gray-400 uppercase tracking-widest mb-3 flex items-center gap-2">
                <Zap className="w-3.5 h-3.5" />
                {lang === 'hi' ? 'त्वरित पहुँच' : 'Quick Access'}
              </h4>
              <div className="grid grid-cols-2 gap-2">
                {[
                  { icon: Briefcase,  label_en: 'Cases',          label_hi: 'मामले',      tab: 'cases' as const,          color: 'bg-blue-50 text-blue-700 border-blue-100 hover:bg-blue-100' },
                  { icon: FileText,   label_en: 'Correspondence', label_hi: 'पत्राचार',   tab: 'correspondence' as const,  color: 'bg-indigo-50 text-indigo-700 border-indigo-100 hover:bg-indigo-100' },
                  { icon: BookOpen,   label_en: 'Timeline',       label_hi: 'समयरेखा',    tab: 'timeline' as const,        color: 'bg-teal-50 text-teal-700 border-teal-100 hover:bg-teal-100' },
                  { icon: TrendingUp, label_en: 'Dashboard',      label_hi: 'डैशबोर्ड',   tab: 'dashboard' as const,       color: 'bg-legal-50 text-legal-700 border-legal-100 hover:bg-legal-100' },
                ].map(f => (
                  <button
                    key={f.tab}
                    onClick={() => onTabChange(f.tab)}
                    className={`flex items-center gap-2 p-3 rounded-xl border font-semibold text-xs transition-all hover:shadow-sm ${f.color}`}
                  >
                    <f.icon className="w-4 h-4 shrink-0" />
                    {lang === 'hi' ? f.label_hi : f.label_en}
                  </button>
                ))}
              </div>

              {/* Lang + Settings */}
              <div className="grid grid-cols-2 gap-2 mt-2">
                <button
                  onClick={onToggleLang}
                  className="flex items-center gap-2 p-3 rounded-xl border border-amber-100 bg-amber-50 text-amber-700 hover:bg-amber-100 font-semibold text-xs transition-all"
                >
                  <Globe className="w-4 h-4 shrink-0" />
                  {lang === 'en' ? 'हिंदी' : 'English'}
                </button>
                <button
                  onClick={onOpenSettings}
                  className="flex items-center gap-2 p-3 rounded-xl border border-gray-200 bg-gray-50 text-gray-600 hover:bg-gray-100 font-semibold text-xs transition-all"
                >
                  <Settings className="w-4 h-4 shrink-0" />
                  {lang === 'hi' ? 'सेटिंग्स' : 'Settings'}
                </button>
              </div>
            </div>

          </div>
        </div>
      </div>

      {/* ═══════════════════════════════════════════════════════════════════
          COMPLIANCE RIBBON
      ═══════════════════════════════════════════════════════════════════ */}
      <section className="max-w-7xl mx-auto px-4 pb-6">
        <div className="bg-white/95 backdrop-blur-sm rounded-2xl shadow-xl p-5 border border-white/20">
          <div className="flex items-center gap-2 mb-4">
            <Shield className="w-4 h-4 text-legal-700" />
            <h3 className="text-xs font-black text-gray-500 uppercase tracking-widest">
              {lang === 'hi' ? 'अनुपालन मानक' : 'Compliance Standards'}
            </h3>
          </div>
          <div className="flex flex-wrap gap-2">
            {COMPLIANCE_BADGES.map(b => (
              <span
                key={b.label}
                title={b.title}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border font-bold text-xs cursor-default select-none transition-all hover:shadow-sm ${b.color}`}
              >
                <CircleCheckBig className="w-3 h-3" />
                {b.label}
              </span>
            ))}
          </div>
          <p className="text-xs text-gray-400 mt-3">
            {lang === 'hi'
              ? 'यह प्रणाली उपरोक्त अंतर्राष्ट्रीय एवं राष्ट्रीय मानकों के अनुसार अभिलेखों का प्रबंधन करती है।'
              : 'This system manages records in accordance with the above international and national standards.'}
          </p>
        </div>
      </section>

      {/* ═══════════════════════════════════════════════════════════════════
          FOOTER
      ═══════════════════════════════════════════════════════════════════ */}
      <footer className="max-w-7xl mx-auto px-4 pb-8">
        <div className="text-center space-y-1">
          <div className="flex items-center justify-center gap-2 mb-2">
            <div className="w-6 h-6 bg-amber-400 rounded-lg flex items-center justify-center">
              <Scale className="w-3.5 h-3.5 text-legal-900" />
            </div>
            <span className="text-white/60 text-xs font-bold">Legal Correspondence Manager</span>
          </div>
          <p className="text-white/30 text-xs">
            ISO 15489 · MoReq2010 · POSH Act 2013 · BNS 2023 · Art. 21 Constitution of India
          </p>
          <p className="text-white/20 text-xs">
            © 2026 Rajkumar · All data stored locally · Session {new Date().getFullYear()}
          </p>
        </div>
      </footer>

      {/* ═══════════════════════════════════════════════════════════════════
          MODALS
      ═══════════════════════════════════════════════════════════════════ */}
      {showPdf && (
        <PdfPreviewModal onClose={() => setShowPdf(false)} lang={lang} />
      )}
      {showExport && (
        <ExportModal
          onClose={() => setShowExport(false)}
          onExportJSON={handleExportJSON}
          onExportCSV={handleExportCSV}
          exportStatus={exportStatus}
          lang={lang}
        />
      )}
    </div>
  )
}
