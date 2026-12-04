import type { Correspondence } from '../types'

export function indiaCalendarDate(date = new Date()): string {
  return date.toLocaleDateString('sv-SE', { timeZone: 'Asia/Kolkata' })
}

export function replyDeadline(
  item: Pick<Correspondence, 'status' | 'dueDate'>,
  today = indiaCalendarDate(),
): 'late' | 'today' | 'upcoming' | undefined {
  if (!['sent', 'pending_reply', 'escalated', 'overdue'].includes(item.status)) return
  const due = item.dueDate
  if (!due || !/^\d{4}-\d{2}-\d{2}$/.test(due)) return
  const parsed = new Date(due)
  if (!Number.isFinite(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== due) return
  return due < today ? 'late' : due === today ? 'today' : 'upcoming'
}

export function isOverdue(item: Pick<Correspondence, 'status' | 'dueDate'>, today: string): boolean {
  return item.status === 'overdue' || replyDeadline(item, today) === 'late'
}
