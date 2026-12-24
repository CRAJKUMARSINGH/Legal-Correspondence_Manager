import type { Lang } from '../types'
import { t } from '../i18n'

interface Props {
  lang: Lang
}

/**
 * Drafting Studio · प्रारूपण कक्ष
 *
 * A thin, full-bleed host for the no-build engine at /drafting-studio.html.
 * The engine is the SINGLE SOURCE OF TRUTH: this tab embeds the very same
 * file that works standalone (offline, double-click), so the composer never
 * forks. All state (the matter, its documents and every edit) lives inside
 * the engine and is persisted to localStorage (key: lcm.draftingStudio.v2).
 */
export default function DraftingStudio({ lang }: Props) {
  const title = `${t('drafting', lang)} · Drafting Studio`
  return (
    <div className="w-full bg-paper">
      <iframe
        title={title}
        src="/drafting-studio.html"
        className="block w-full border-0"
        style={{ height: 'calc(100vh - 6.5rem)', minHeight: 520 }}
      />
    </div>
  )
}
