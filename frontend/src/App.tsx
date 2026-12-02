import { useCallback, useEffect, useState } from 'react'
import { Activity, Compass, Eye, HelpCircle, LayoutDashboard, PlusCircle, Users } from 'lucide-react'
import { getRuns } from './api/client'
import { navigate, useRoute, type Page } from './lib/route'
import { NAV_DESCRIPTIONS } from './lib/helpText'
import NewSubmissionPage from './pages/NewSubmissionPage'
import RunPage from './pages/RunPage'
import DashboardPage from './pages/DashboardPage'
import VendorsPage from './pages/VendorsPage'
import PageIntroBanner, {
  hasAnyDismissedBanner,
  isBannerDismissed,
  restoreAllBanners,
  setBannerDismissed,
} from './components/PageIntroBanner'
import HelpDrawer from './components/HelpDrawer'
import Tour, { type TourStep } from './ui/Tour'
import Badge from './ui/Badge'
import { ToastProvider } from './ui/Toast'
import { useToast } from './ui/useToast'

const TOUR_STORAGE_KEY = 'vod_tour_seen_v1'

function hasSeenTour(): boolean {
  try {
    return window.localStorage.getItem(TOUR_STORAGE_KEY) === '1'
  } catch {
    return false
  }
}

function markTourSeen(): void {
  try {
    window.localStorage.setItem(TOUR_STORAGE_KEY, '1')
  } catch {
    // Ignore storage failures
  }
}

const TOUR_STEPS: TourStep[] = [
  {
    id: 'welcome',
    title: 'Welcome to Vendor Onboarding Desk',
    body: 'This desk automates vendor verification. Submit a vendor’s details and documents, and 9 deterministic checks return Approved, Pending, or Rejected in seconds.',
  },
  {
    id: 'dashboard',
    title: 'Dashboard: at-a-glance health',
    body: 'Track total runs, approval rates, top reasons vendors get paused or rejected, and how long each verification stage takes.',
    targetSelector: '[data-tour="nav-dashboard"]',
  },
  {
    id: 'new',
    title: 'New submission: demos & custom forms',
    body: 'Start here! Try 24 pre-built demo scenarios (like Happy vendor or Cancelled GSTIN) with one click, or fill the form and upload PDFs or scanned images.',
    targetSelector: '[data-tour="nav-new"]',
  },
  {
    id: 'run',
    title: 'Live run: watch the 9 stages execute',
    body: 'Follow every check in real time—from document OCR to tax registry lookup and sanctions screening—plus view extracted fields and draft messages.',
    targetSelector: '[data-tour="nav-run"]',
  },
  {
    id: 'vendors',
    title: 'Vendors: searchable history & follow-ups',
    body: 'Filter every past submission by outcome (Approved, Waiting on vendor, Internal review, or Rejected) and open any run’s full audit trail.',
    targetSelector: '[data-tour="nav-vendors"]',
  },
  {
    id: 'decisions',
    title: 'How to read every decision',
    body: 'Every outcome follows clear rules—never AI guesswork. Click the "?" button anytime for the Glossary, rule thresholds, and keyboard shortcuts.',
    targetSelector: '[data-tour="help-button"]',
    extra: (
      <div className="flex flex-wrap gap-2">
        <Badge tone="success">Approved — Ready to pay</Badge>
        <Badge tone="warn">Pending — Fix or review</Badge>
        <Badge tone="danger">Rejected — Do not pay</Badge>
      </div>
    ),
  },
]

function AppShell() {
  const route = useRoute()
  const toast = useToast()
  const [helpOpen, setHelpOpen] = useState(false)
  const [tourOpen, setTourOpen] = useState(() => !hasSeenTour())
  const [bannerDismissed, setBannerState] = useState<boolean>(() => isBannerDismissed(route.page))
  const [anyDismissed, setAnyDismissed] = useState<boolean>(() => hasAnyDismissedBanner())

  useEffect(() => {
    setBannerState(isBannerDismissed(route.page))
    setAnyDismissed(hasAnyDismissedBanner())
  }, [route.page])

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null
      const tag = target?.tagName
      const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target?.isContentEditable
      if (typing || tourOpen) return
      if (event.key === '?') {
        event.preventDefault()
        setHelpOpen((open) => !open)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [tourOpen])

  const closeTour = useCallback(() => {
    markTourSeen()
    setTourOpen(false)
  }, [])

  const dismissCurrentBanner = useCallback(() => {
    setBannerDismissed(route.page, true)
    setBannerState(true)
    setAnyDismissed(true)
  }, [route.page])

  const showAllHelp = useCallback(() => {
    const hadDismissed = hasAnyDismissedBanner()
    restoreAllBanners()
    setBannerState(false)
    setAnyDismissed(false)
    toast({
      tone: 'info',
      message: hadDismissed ? 'Page intro tips restored across all pages.' : 'All page intro tips are already visible.',
    })
  }, [toast])

  async function openLatestRun() {
    try {
      const runs = await getRuns(1)
      navigate(runs[0] ? `#/run/${runs[0].run_id}` : '#/new')
    } catch {
      navigate('#/new')
    }
  }

  const nav: { page: Page; label: string; description: string; icon: typeof LayoutDashboard; action: () => void }[] = [
    { page: 'dashboard', label: 'Dashboard', description: NAV_DESCRIPTIONS.dashboard, icon: LayoutDashboard, action: () => navigate('#/') },
    { page: 'new', label: 'New submission', description: NAV_DESCRIPTIONS.new, icon: PlusCircle, action: () => navigate('#/new') },
    { page: 'run', label: 'Live run', description: NAV_DESCRIPTIONS.run, icon: Activity, action: openLatestRun },
    { page: 'vendors', label: 'Vendors', description: NAV_DESCRIPTIONS.vendors, icon: Users, action: () => navigate('#/vendors') },
  ]
  const active = nav.find((item) => item.page === route.page) ?? nav[0]

  return (
    <div className="min-h-screen bg-ink-50 text-ink-900">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-ink-200 bg-white p-5 lg:flex lg:flex-col">
        <div className="mb-7 flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-control bg-brand-600 text-lg font-bold text-white shadow-e1">V</div>
          <div>
            <p className="text-caption font-bold uppercase tracking-wide text-brand-700">Zamp</p>
            <p className="font-bold text-ink-900">Vendor Onboarding Desk</p>
          </div>
        </div>
        <nav className="space-y-1.5" aria-label="Main navigation">
          {nav.map((item) => {
            const Icon = item.icon
            const isActive = item.page === route.page
            return (
              <button
                key={item.page}
                type="button"
                data-tour={`nav-${item.page}`}
                aria-current={isActive ? 'page' : undefined}
                onClick={item.action}
                className={isActive ? 'sidebar-link sidebar-link-active' : 'sidebar-link'}
              >
                <Icon size={18} aria-hidden="true" className="mt-0.5 shrink-0" />
                <span className="min-w-0">
                  <span className="block leading-snug">{item.label}</span>
                  <span className={`mt-0.5 block text-[12px] font-normal leading-snug ${isActive ? 'text-brand-700' : 'text-ink-600'}`}>
                    {item.description}
                  </span>
                </span>
              </button>
            )
          })}
        </nav>
        <div className="mt-auto rounded-control border border-ink-200 bg-ink-50 p-3.5 text-caption text-ink-700">
          <p className="font-bold text-ink-900">New here?</p>
          <p className="mt-1 leading-relaxed">
            Try <button type="button" className="link text-caption" onClick={() => navigate('#/new')}>New submission</button> and run <strong>Happy vendor</strong> first.
          </p>
        </div>
      </aside>

      <main className="lg:ml-64">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-ink-200 bg-white px-5 py-3 lg:px-8">
          <div className="flex items-center gap-3">
            <h1 className="text-title-2 font-bold text-ink-900">Vendor Onboarding Desk</h1>
            <span className="hidden rounded-full bg-ink-100 px-2.5 py-0.5 text-caption font-semibold text-ink-700 sm:inline-block">
              {active.label}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-2 print:hidden">
            <button
              type="button"
              onClick={showAllHelp}
              title={anyDismissed ? 'Restore dismissed page intro banners' : 'All page intro banners are currently shown'}
              className={`btn btn-sm ${anyDismissed ? 'btn-secondary' : 'btn-quiet'}`}
            >
              <Eye size={15} aria-hidden="true" />
              <span>Show help</span>
            </button>
            <button
              type="button"
              data-tour="tour-trigger"
              onClick={() => setTourOpen(true)}
              className="btn btn-secondary btn-sm"
            >
              <Compass size={15} aria-hidden="true" />
              <span>Take the tour</span>
            </button>
            <button
              type="button"
              data-tour="help-button"
              aria-label="Open help, glossary, and decision rules"
              title="Help & Glossary (?)"
              onClick={() => setHelpOpen(true)}
              className="btn btn-secondary btn-sm"
            >
              <HelpCircle size={16} aria-hidden="true" />
              <span>?</span>
            </button>
          </div>
        </header>
        <nav className="flex gap-2 overflow-x-auto border-b border-ink-200 bg-white px-4 py-3 lg:hidden" aria-label="Mobile navigation">
          {nav.map((item) => (
            <button
              key={item.page}
              type="button"
              data-tour={`nav-${item.page}`}
              title={item.description}
              aria-current={item.page === route.page ? 'page' : undefined}
              className={item.page === route.page ? 'chip chip-active shrink-0' : 'chip shrink-0'}
              onClick={item.action}
            >
              {item.label}
            </button>
          ))}
        </nav>
        <section className="mx-auto max-w-6xl p-5 lg:p-8">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-display font-bold text-ink-900">{active.label}</h2>
            {route.page === 'dashboard' && (
              <button type="button" className="btn btn-primary print:hidden" onClick={() => navigate('#/new')}>
                <PlusCircle size={17} aria-hidden="true" />
                <span>New submission</span>
              </button>
            )}
            {route.page === 'vendors' && (
              <button type="button" className="btn btn-primary print:hidden" onClick={() => navigate('#/new')}>
                <PlusCircle size={17} aria-hidden="true" />
                <span>New submission</span>
              </button>
            )}
          </div>
          <PageIntroBanner page={route.page} dismissed={bannerDismissed} onDismiss={dismissCurrentBanner} />
          {route.page === 'dashboard' && <DashboardPage />}
          {route.page === 'new' && <NewSubmissionPage />}
          {route.page === 'run' && <RunPage runId={route.runId} />}
          {route.page === 'vendors' && <VendorsPage />}
        </section>
      </main>

      <Tour open={tourOpen} steps={TOUR_STEPS} onClose={closeTour} />
      <HelpDrawer open={helpOpen} onClose={() => setHelpOpen(false)} />
    </div>
  )
}

export default function App() {
  return (
    <ToastProvider>
      <AppShell />
    </ToastProvider>
  )
}
