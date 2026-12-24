export const APP_TABS = ['landing', 'dashboard', 'cases', 'correspondence', 'timeline', 'drafting'] as const

export type AppTab = typeof APP_TABS[number]

export function readTab(): AppTab {
  return APP_TABS.find(tab => window.location.hash === `#${tab}`) ?? 'landing'
}
