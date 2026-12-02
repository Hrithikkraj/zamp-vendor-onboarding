import { Info, X } from 'lucide-react'
import { PAGE_INTRO } from '../lib/helpText'
import type { Page } from '../lib/route'

export const BANNER_STORAGE_PREFIX = 'vod_banner_dismissed_'
const ALL_PAGES: Page[] = ['dashboard', 'new', 'run', 'vendors']

export function isBannerDismissed(page: Page): boolean {
  try {
    return window.localStorage.getItem(`${BANNER_STORAGE_PREFIX}${page}`) === '1'
  } catch {
    return false
  }
}

export function setBannerDismissed(page: Page, dismissed: boolean): void {
  try {
    if (dismissed) {
      window.localStorage.setItem(`${BANNER_STORAGE_PREFIX}${page}`, '1')
    } else {
      window.localStorage.removeItem(`${BANNER_STORAGE_PREFIX}${page}`)
    }
  } catch {
    // Ignore storage errors in restricted contexts
  }
}

export function hasAnyDismissedBanner(): boolean {
  return ALL_PAGES.some((page) => isBannerDismissed(page))
}

export function restoreAllBanners(): void {
  ALL_PAGES.forEach((page) => setBannerDismissed(page, false))
}

export default function PageIntroBanner({
  page,
  dismissed,
  onDismiss,
}: {
  page: Page
  dismissed: boolean
  onDismiss: () => void
}) {
  if (dismissed) return null
  const info = PAGE_INTRO[page]

  return (
    <div
      role="region"
      aria-label={`${info.title} page guide`}
      className="mb-5 flex items-start justify-between gap-4 rounded-card border border-brand-200 bg-brand-50/75 px-4 py-3.5 text-ink-900"
    >
      <div className="flex items-start gap-3">
        <Info size={18} aria-hidden="true" className="mt-0.5 shrink-0 text-brand-700" />
        <div className="space-y-1 text-small">
          <p className="font-semibold text-ink-900">
            <span className="text-brand-800">What is this page?</span> {info.whatIsThis}
          </p>
          <p className="text-ink-700">
            <span className="font-semibold text-ink-900">What can I do here?</span> {info.whatCanIDo}
          </p>
        </div>
      </div>
      <button
        type="button"
        aria-label={`Dismiss ${info.title} intro`}
        onClick={onDismiss}
        className="flex size-8 shrink-0 items-center justify-center rounded-full text-ink-600 hover:bg-brand-100 hover:text-ink-900"
      >
        <X size={16} aria-hidden="true" />
      </button>
    </div>
  )
}
