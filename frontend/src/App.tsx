import { Activity, LayoutDashboard, PlusCircle, Users } from 'lucide-react'
import { getRuns } from './api/client'
import { navigate, useRoute } from './lib/route'
import NewSubmissionPage from './pages/NewSubmissionPage'
import RunPage from './pages/RunPage'
import DashboardPage from './pages/DashboardPage'
import VendorsPage from './pages/VendorsPage'
export default function App() {
  const route = useRoute()

  async function openLatestRun() {
    try {
      const runs = await getRuns(1)
      navigate(runs[0] ? `#/run/${runs[0].run_id}` : '#/new')
    } catch {
      navigate('#/new')
    }
  }

  const nav = [
    { page: 'dashboard' as const, label: 'Dashboard', icon: LayoutDashboard, action: () => navigate('#/') },
    { page: 'new' as const, label: 'New submission', icon: PlusCircle, action: () => navigate('#/new') },
    { page: 'run' as const, label: 'Live run', icon: Activity, action: openLatestRun },
    { page: 'vendors' as const, label: 'Vendors', icon: Users, action: () => navigate('#/vendors') },
  ]
  const active = nav.find((item) => item.page === route.page) ?? nav[0]

  return (
    <div className="min-h-screen bg-ink-50 text-ink-900">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-ink-200 bg-white p-5 lg:flex lg:flex-col">
        <div className="mb-8 flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-control bg-brand-600 text-lg font-bold text-white">V</div>
          <div>
            <p className="text-caption font-bold uppercase tracking-wide text-brand-700">Zamp</p>
            <p className="font-bold">Vendor Onboarding Desk</p>
          </div>
        </div>
        <nav className="space-y-1" aria-label="Main navigation">
          {nav.map((item) => {
            const Icon = item.icon
            return (
              <button
                key={item.page}
                type="button"
                onClick={item.action}
                className={item.page === route.page ? 'sidebar-link sidebar-link-active' : 'sidebar-link'}
              >
                <Icon size={18} aria-hidden="true" />
                {item.label}
              </button>
            )
          })}
        </nav>
      </aside>

      <main className="lg:ml-64">
        <header className="flex h-16 items-center justify-between border-b border-ink-200 bg-white px-5 lg:px-8">
          <h1 className="text-title-2 font-bold">Vendor Onboarding Desk</h1>
          <span className="text-caption text-ink-500">{active.label}</span>
        </header>
        <nav className="flex gap-2 overflow-x-auto border-b border-ink-200 bg-white px-4 py-3 lg:hidden" aria-label="Mobile navigation">
          {nav.map((item) => (
            <button key={item.page} type="button" className={item.page === route.page ? 'chip chip-active' : 'chip'} onClick={item.action}>
              {item.label}
            </button>
          ))}
        </nav>
        <section className="mx-auto max-w-6xl p-5 lg:p-8">
          <h2 className="mb-5 text-display font-bold">{active.label}</h2>
          {route.page === 'dashboard' && <DashboardPage />}
          {route.page === 'new' && <NewSubmissionPage />}
          {route.page === 'run' && <RunPage runId={route.runId} />}
          {route.page === 'vendors' && <VendorsPage />}
        </section>
      </main>
    </div>
  )
}
