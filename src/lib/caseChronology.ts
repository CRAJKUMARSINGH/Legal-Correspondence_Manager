import { t } from '../i18n'
import type { Correspondence, Lang } from '../types'

export function formatChronology(title: string, contractNo: string | undefined, items: Correspondence[], lang: Lang) {
  const label = (en: string, hi: string) => lang === 'hi' ? hi : en
  const ordered = [...items].sort((a, b) => a.date.localeCompare(b.date) ||
    (a.createdAt ?? '').localeCompare(b.createdAt ?? ''))
  const entries = ordered.map(item => {
    const subject = (lang === 'hi' ? item.subject_hi || item.subject : item.subject || item.subject_hi)
      || label('Untitled', 'शीर्षक उपलब्ध नहीं')
    return [
      `${item.date} — ${subject}`,
      item.referenceNumber && `${label('Reference', 'संदर्भ')}: ${item.referenceNumber}`,
      item.from && `${label('From', 'प्रेषक')}: ${item.from}`,
      item.to && `${label('To', 'प्राप्तकर्ता')}: ${item.to}`,
      `${label('Status', 'स्थिति')}: ${t(item.status, lang)}`,
      item.dueDate && `${label('Recorded due date', 'दर्ज नियत तिथि')}: ${item.dueDate}`,
    ].filter(Boolean).join('\r\n')
  })
  const heading = [
    `${label('Case chronology', 'मामले का घटनाक्रम')} — ${title}`,
    contractNo && `${label('Contract', 'अनुबंध')}: ${contractNo}`,
  ].filter(Boolean).join('\r\n')
  return [heading, ...entries].join('\r\n\r\n') + '\r\n'
}

export function downloadChronology(title: string, contractNo: string | undefined, items: Correspondence[], lang: Lang) {
  const blob = new Blob(['\ufeff', formatChronology(title, contractNo, items, lang)], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  const filename = title.replace(/[^\p{L}\p{M}\p{N} _-]/gu, '_').trim().slice(0, 70) || 'case'
  link.href = url
  link.download = `${filename}-chronology.txt`
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
