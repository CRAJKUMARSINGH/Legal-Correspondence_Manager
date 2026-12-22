import React, { useCallback, useMemo, useState, useEffect } from 'react'
import { List, type RowComponentProps } from 'react-window'
import type { Correspondence } from '../types'
import { format } from 'date-fns'

// ── Types ─────────────────────────────────────────────────────────────────────

interface VirtualizedCorrespondenceListProps {
  items: Correspondence[]
  loading?: boolean
  hasNextPage?: boolean
  isNextPageLoading?: boolean
  loadNextPage?: () => void
  onItemClick?: (item: Correspondence) => void
  onItemSelect?: (item: Correspondence, selected: boolean) => void
  selectedItems?: Set<string>
  itemHeight?: number
  height?: number
  className?: string
  searchQuery?: string
}

// RowProps are passed through react-window's `rowProps` and merged into the
// component's props alongside the injected { ariaAttributes, index, style }.
interface RowExtraProps {
  items: Correspondence[]
  onItemClick?: (item: Correspondence) => void
  onItemSelect?: (item: Correspondence, selected: boolean) => void
  selectedItems?: Set<string>
  searchQuery?: string
}

// ── Row component ─────────────────────────────────────────────────────────────

function CorrespondenceRow({
  ariaAttributes,
  index,
  style,
  items,
  onItemClick,
  onItemSelect,
  selectedItems,
  searchQuery,
}: RowComponentProps<RowExtraProps>) {
  const item = items[index]

  if (!item) return <div style={style} />

  const isSelected = selectedItems?.has(item.id) ?? false

  const highlightText = (text: string): React.ReactNode => {
    if (!searchQuery || !text) return text
    const escaped = searchQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    const regex = new RegExp(`(${escaped})`, 'gi')
    const parts = text.split(regex)
    return parts.map((part, i) =>
      regex.test(part)
        ? <mark key={i} className="bg-yellow-200 text-yellow-900">{part}</mark>
        : part
    )
  }

  return (
    <div
      style={style}
      {...ariaAttributes}
      className={`border-b border-gray-200 hover:bg-gray-50 cursor-pointer transition-colors ${
        isSelected ? 'bg-blue-50 border-blue-200' : ''
      }`}
      onClick={() => onItemClick?.(item)}
    >
      <div className="p-4">
        <div className="flex items-start justify-between mb-2">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <input
                type="checkbox"
                checked={isSelected}
                onChange={() => {/* controlled */}}
                onClick={e => { e.stopPropagation(); onItemSelect?.(item, !isSelected) }}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                item.type === 'payment_demand' ? 'bg-red-100 text-red-800' :
                item.type === 'notice'         ? 'bg-orange-100 text-orange-800' :
                item.type === 'reminder'       ? 'bg-yellow-100 text-yellow-800' :
                item.type === 'reply'          ? 'bg-green-100 text-green-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {item.type.replace('_', ' ')}
              </span>
              <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                item.status === 'sent'          ? 'bg-blue-100 text-blue-800' :
                item.status === 'pending_reply' ? 'bg-yellow-100 text-yellow-800' :
                item.status === 'replied'       ? 'bg-green-100 text-green-800' :
                item.status === 'overdue'       ? 'bg-red-100 text-red-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {item.status.replace('_', ' ')}
              </span>
            </div>

            <h3 className="text-sm font-medium text-gray-900 truncate">
              {highlightText(item.subject)}
            </h3>
            <p className="text-xs text-gray-500 mt-1">
              From: {highlightText(item.from)} → To: {highlightText(item.to)}
            </p>
            {item.referenceNumber && (
              <p className="text-xs text-gray-500">
                Ref: {highlightText(item.referenceNumber)}
              </p>
            )}
          </div>

          <div className="flex flex-col items-end ml-4 shrink-0">
            <span className="text-xs text-gray-500 whitespace-nowrap">
              {format(new Date(item.date), 'MMM dd, yyyy')}
            </span>
            {item.amount != null && (
              <span className="text-xs font-medium text-gray-900 mt-1">
                ₹{item.amount.toLocaleString('en-IN')}
              </span>
            )}
            {item.interestRate != null && (
              <span className="text-xs text-gray-500">
                @ {item.interestRate}% p.a.
              </span>
            )}
          </div>
        </div>

        {item.body && (
          <div className="text-xs text-gray-600 line-clamp-2 mt-2">
            {highlightText(item.body.substring(0, 150))}
            {item.body.length > 150 && '…'}
          </div>
        )}

        {item.tags && item.tags.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-2">
            {item.tags.map((tag: string) => (
              <span key={tag} className="inline-flex items-center px-1.5 py-0.5 rounded text-xs bg-gray-100 text-gray-700">
                {tag}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

// ── Main component ────────────────────────────────────────────────────────────

export const VirtualizedCorrespondenceList: React.FC<VirtualizedCorrespondenceListProps> = ({
  items,
  loading = false,
  hasNextPage: _hasNextPage = false,
  isNextPageLoading: _isNextPageLoading = false,
  loadNextPage: _loadNextPage,
  onItemClick,
  onItemSelect,
  selectedItems = new Set(),
  itemHeight = 200,
  height = 600,
  className = '',
  searchQuery,
}) => {
  const [containerHeight, setContainerHeight] = useState(height)

  useEffect(() => {
    const update = () => setContainerHeight(Math.min(window.innerHeight - 200, 800))
    update()
    window.addEventListener('resize', update)
    return () => window.removeEventListener('resize', update)
  }, [])

  // Stable rowProps — prevents full list re-render on unrelated prop changes
  const rowProps = useMemo<RowExtraProps>(() => ({
    items,
    onItemClick,
    onItemSelect,
    selectedItems,
    searchQuery,
  }), [items, onItemClick, onItemSelect, selectedItems, searchQuery])

  if (!loading && items.length === 0) {
    return (
      <div className={`flex flex-col items-center justify-center h-96 text-gray-500 ${className}`}>
        <svg className="w-12 h-12 mb-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
        </svg>
        <p className="text-lg font-medium mb-2">No correspondence found</p>
        <p className="text-sm">Start by adding your first correspondence item</p>
      </div>
    )
  }

  // Skip virtualisation for small lists — avoids fixed-height constraints
  if (items.length < 20) {
    return (
      <div className={`border border-gray-200 rounded-lg overflow-hidden ${className}`}>
        {items.map((item, index) => (
          <CorrespondenceRow
            key={item.id}
            ariaAttributes={{ 'aria-posinset': index + 1, 'aria-setsize': items.length, role: 'listitem' }}
            index={index}
            style={{}}
            {...rowProps}
          />
        ))}
        {loading && (
          <div className="p-4 text-center text-gray-500">
            <div className="inline-block animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600" />
            <span className="ml-2">Loading…</span>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className={className}>
      <List<RowExtraProps>
        rowCount={items.length}
        rowHeight={itemHeight}
        rowComponent={CorrespondenceRow}
        rowProps={rowProps}
        style={{ height: containerHeight }}
        className="border border-gray-200 rounded-lg overflow-hidden"
      />
    </div>
  )
}

// ── Hook for paged loading ────────────────────────────────────────────────────

export function useVirtualizedList<T extends { id: string }>(
  fetchItems: (page: number, limit: number) => Promise<{ items: T[]; hasMore: boolean }>,
  initialLimit = 50,
) {
  const [items, setItems] = useState<T[]>([])
  const [loading, setLoading] = useState(false)
  const [hasMore, setHasMore] = useState(true)
  const [page, setPage] = useState(0)
  const [error, setError] = useState<string | null>(null)

  const loadMoreItems = useCallback(async () => {
    if (loading || !hasMore) return
    setLoading(true)
    setError(null)
    try {
      const result = await fetchItems(page + 1, initialLimit)
      setItems(prev => [...prev, ...result.items])
      setHasMore(result.hasMore)
      setPage(prev => prev + 1)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load items')
    } finally {
      setLoading(false)
    }
  }, [fetchItems, page, initialLimit, loading, hasMore])

  const refresh = useCallback(async () => {
    setItems([])
    setPage(0)
    setHasMore(true)
    setError(null)
    setLoading(true)
    try {
      const result = await fetchItems(0, initialLimit)
      setItems(result.items)
      setHasMore(result.hasMore)
      setPage(1)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load items')
    } finally {
      setLoading(false)
    }
  }, [fetchItems, initialLimit])

  // Load on mount once
  useEffect(() => { void refresh() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  return { items, loading, hasMore, error, loadMoreItems, refresh }
}
