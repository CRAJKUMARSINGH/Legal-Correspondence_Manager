import { useEffect, useState } from 'react'
import type { Lang } from './types'
import { useCases, useCorrespondence, useSettings, useLuminaireSync } from './store'
import Header from './components/Header'
import LandingHub from './components/LandingHub'
import Dashboard from './components/Dashboard'
import CaseManager from './components/CaseManager'
import CorrespondenceList from './components/CorrList'
import Timeline from './components/Timeline'
import DraftingStudio from './components/DraftingStudio'
import SettingsModal from './components/SettingsModal'
import OutputToast from './components/OutputToast'
import { useOutputNotification } from './hooks/useOutputNotification'
import { readTab, type AppTab } from './navigation'

export default function App() {
  const { settings, loading: settingsLoading, saveSettings } = useSettings()
  const [lang, setLang] = useState<Lang>(settings.defaultLang)
  const [activeTab, setActiveTab] = useState(readTab)
  const [showSettings, setShowSettings] = useState(false)

  // Re-sync lang once IndexedDB settings have loaded
  useEffect(() => {
    if (!settingsLoading) {
      setLang(settings.defaultLang)
    }
  }, [settingsLoading, settings.defaultLang])

  useEffect(() => {
    const updateTab = () => setActiveTab(readTab())
    window.addEventListener('hashchange', updateTab)
    return () => window.removeEventListener('hashchange', updateTab)
  }, [])

  const navigateTo = (tab: AppTab) => {
    window.location.hash = tab
    setActiveTab(tab)
  }

  const { cases, addCase, updateCase, deleteCase } = useCases()
  const { items, addItem, updateItem, deleteItem } = useCorrespondence()
  const { sync, syncing, lastSync, syncError } = useLuminaireSync(cases, addCase, updateCase, items, addItem, updateItem)

  // ── Output notification (shown after any document is generated) ──────────
  const { notifications, notify, dismiss } = useOutputNotification()

  const toggleLang = () => setLang(l => l === 'en' ? 'hi' : 'en')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hide header on landing tab — LandingHub has its own header */}
      {activeTab !== 'landing' && (
        <Header
          lang={lang}
          onToggleLang={toggleLang}
          onOpenSettings={() => setShowSettings(true)}
          activeTab={activeTab}
          onSync={sync}
          syncing={syncing}
          lastSync={lastSync}
          syncError={syncError}
        />
      )}

      {activeTab === 'landing' && (
        <LandingHub
          cases={cases}
          items={items}
          lang={lang}
          onToggleLang={toggleLang}
          onOpenSettings={() => setShowSettings(true)}
          onTabChange={navigateTo}
          onSync={sync}
          syncing={syncing}
          lastSync={lastSync}
          syncError={syncError}
          onAdd={addItem}
          onAddCase={addCase}
          onNotify={notify}
        />
      )}

      {activeTab !== 'landing' && activeTab !== 'drafting' && (
        <main className="max-w-7xl mx-auto px-4 py-6">
          {syncError && (
            <p role="alert" className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-800">
              {lang === 'hi' ? 'लुमिनेयर सिंक विफल' : 'Luminaire sync failed'} · {syncError}
            </p>
          )}
          {activeTab === 'dashboard' && (
            <Dashboard cases={cases} items={items} lang={lang} onSync={sync} syncing={syncing} onTabChange={navigateTo} />
          )}
          {activeTab === 'cases' && (
            <CaseManager cases={cases} onAdd={addCase} onUpdate={updateCase} onDelete={deleteCase} lang={lang} />
          )}
          {activeTab === 'correspondence' && (
            <CorrespondenceList
              items={items}
              cases={cases}
              lang={lang}
              apiKey={settings.apiKey}
              onAdd={addItem}
              onUpdate={updateItem}
              onDelete={deleteItem}
              onNotify={notify}
            />
          )}
          {activeTab === 'timeline' && (
            <Timeline items={items} cases={cases} lang={lang} />
          )}
        </main>
      )}

      {/* Drafting Studio — full-bleed host for the no-build engine */}
      {activeTab === 'drafting' && <DraftingStudio lang={lang} />}

      {showSettings && (
        <SettingsModal
          settings={settings}
          lang={lang}
          onSave={saveSettings}
          onClose={() => setShowSettings(false)}
        />
      )}

      {/* Output notification toast */}
      <OutputToast notifications={notifications} onDismiss={dismiss} />
    </div>
  )
}
