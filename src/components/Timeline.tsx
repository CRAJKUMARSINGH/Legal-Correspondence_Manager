import type { Correspondence, Case, Lang } from '../types'
import { t } from '../i18n'
import { format } from 'date-fns'
import { Download } from 'lucide-react'
import { downloadChronology } from '../lib/caseChronology'

interface Props {
  items: Correspondence[]
  cases: Case[]
  lang: Lang
}

const typeIcons: Record<string, string> = {
  notice: 'NOTICE',
  reminder: 'REMINDER',
  payment_demand: 'DEMAND',
  escalation: 'ESCALATE',
  reply: 'REPLY',
  response: 'RESPONSE',
  order: 'ORDER',
  complaint: 'COMPLAINT',
  other: 'DOC',
}

// §2 status colours — muted, never traffic-light.
const statusDot: Record<string, string> = {
  sent: 'bg-status-sent',
  pending_reply: 'bg-status-awaiting',
  replied: 'bg-status-replied',
  escalated: 'bg-clay-deep',
  resolved: 'bg-status-closed',
  overdue: 'bg-status-awaiting',
  draft: 'bg-status-draft',
}

export default function Timeline({ items, cases, lang }: Props) {
  const sorted = [...items].sort((a, b) => b.date.localeCompare(a.date))

  const grouped: Record<string, Correspondence[]> = {}
  sorted.forEach(item => {
    const caseId = item.caseId
    if (!grouped[caseId]) grouped[caseId] = []
    grouped[caseId].push(item)
  })

  if (items.length === 0) {
    return (
      <div className="text-center py-12 text-gray-400">
        <p>{t('noCorrespondence', lang)}</p>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {Object.entries(grouped).map(([caseId, caseItems]) => {
        const caseInfo = cases.find(c => c.id === caseId)
        const title = (lang === 'hi' ? caseInfo?.title_hi : undefined) || caseInfo?.title
          || (lang === 'hi' ? 'अज्ञात मामला' : 'Unknown case')
        return (
          <div key={caseId} className="bg-white rounded-xl border border-gray-200 shadow-sm p-5">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-4 pb-2 border-b">
              <h3 className="font-serif text-ink">
                {title}
                {caseInfo?.contractNo && <span className="text-xs text-gray-500 ml-2">({caseInfo.contractNo})</span>}
              </h3>
              <button type="button" className="btn-secondary inline-flex items-center gap-2"
                onClick={() => downloadChronology(title, caseInfo?.contractNo, caseItems, lang)}>
                <Download className="w-4 h-4" aria-hidden="true" />
                {lang === 'hi' ? 'घटनाक्रम डाउनलोड करें' : 'Download chronology'}
              </button>
            </div>
            <div className="relative">
              {/* Vertical line */}
              <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200" />
              <div className="space-y-4">
                {caseItems.map((item) => (
                  <div key={item.id} className="relative flex gap-4 pl-10">
                    {/* Dot */}
                    <div className={`absolute left-3 top-2 w-3 h-3 rounded-full border-2 border-white ${statusDot[item.status]} z-10`} />
                    <div className="flex-1 bg-gray-50 rounded-lg p-3 hover:bg-gray-100 transition-colors">
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-mono text-[9.5px] uppercase tracking-[0.14em] text-ink-3 border border-rule rounded-full px-2 py-0.5">{typeIcons[item.type]}</span>
                            <span className="font-medium text-sm text-gray-800 truncate">
                              {lang === 'hi' && item.subject_hi ? item.subject_hi : item.subject}
                            </span>
                          </div>
                          <p className="text-xs text-gray-500 mt-0.5">{item.from} → {item.to}</p>
                          {item.amount && <p className="text-xs text-red-600 font-medium">₹{item.amount.toLocaleString('en-IN')}</p>}
                          {item.referenceNumber && <p className="text-xs text-ink-2 font-mono">#{item.referenceNumber}</p>}
                        </div>
                        <div className="text-right shrink-0">
                          <p className="text-xs text-gray-400">{format(new Date(item.date), 'dd MMM yy')}</p>
                          <span className="text-xs text-gray-500">{t(item.status, lang)}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
