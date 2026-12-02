import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { BookOpen, Keyboard, Scale, X } from 'lucide-react'
import {
  DECISION_RULES_HELP,
  GLOSSARY_ITEMS,
  KEYBOARD_SHORTCUTS,
  RULE_THRESHOLDS,
} from '../lib/helpText'
import Badge from '../ui/Badge'

export default function HelpDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const closeBtnRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (!open) return
    closeBtnRef.current?.focus()
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        onClose()
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [open, onClose])

  if (!open) return null

  return createPortal(
    <div className="fixed inset-0 z-[85] flex justify-end" role="dialog" aria-modal="true" aria-labelledby="help-drawer-title">
      <div aria-hidden="true" className="fixed inset-0 bg-ink-900/45" onClick={onClose} />
      <aside className="relative z-10 flex h-full w-full max-w-md flex-col border-l border-ink-200 bg-white shadow-e3">
        <div className="flex items-center justify-between border-b border-ink-200 px-5 py-4">
          <div>
            <p className="text-caption font-bold uppercase tracking-wide text-brand-700">Guide</p>
            <h2 id="help-drawer-title" className="text-title-2 font-bold text-ink-900">
              How Vendor Onboarding Works
            </h2>
          </div>
          <button
            ref={closeBtnRef}
            type="button"
            aria-label="Close help drawer"
            onClick={onClose}
            className="flex size-9 items-center justify-center rounded-full text-ink-600 hover:bg-ink-100 hover:text-ink-900"
          >
            <X size={18} aria-hidden="true" />
          </button>
        </div>

        <div className="flex-1 space-y-6 overflow-y-auto px-5 py-5">
          <section aria-labelledby="help-decisions-heading">
            <div className="flex items-center gap-2">
              <Scale size={18} className="text-brand-700" aria-hidden="true" />
              <h3 id="help-decisions-heading" className="font-bold text-ink-900">
                How decisions are made
              </h3>
            </div>
            <p className="mt-1.5 text-small text-ink-700">
              Every decision is deterministic — rules always make the final call, never AI guesswork.
            </p>
            <div className="mt-3 space-y-2.5">
              {DECISION_RULES_HELP.map((item) => {
                const tone =
                  item.status === 'approved' ? 'success' : item.status === 'rejected' ? 'danger' : 'warn'
                return (
                  <div key={item.label} className="rounded-control border border-ink-200 bg-ink-50 p-3">
                    <Badge tone={tone}>{item.label}</Badge>
                    <p className="mt-2 text-small font-semibold text-ink-900">{item.rule}</p>
                    <p className="mt-1 text-caption text-ink-700">{item.outcome}</p>
                  </div>
                )
              })}
            </div>
            <div className="mt-3 rounded-control border border-brand-200 bg-brand-50/70 p-3 text-caption text-ink-800">
              <p className="font-bold text-brand-800">Rule thresholds in use</p>
              <ul className="mt-1.5 space-y-1">
                <li>• Name exact match: ≥ {RULE_THRESHOLDS.nameMatch.toFixed(2)} ({Math.round(RULE_THRESHOLDS.nameMatch * 100)}%)</li>
                <li>• Name review range: {RULE_THRESHOLDS.nameSimilar.toFixed(2)}–{(RULE_THRESHOLDS.nameMatch - 0.01).toFixed(2)} ({Math.round(RULE_THRESHOLDS.nameSimilar * 100)}–{Math.round(RULE_THRESHOLDS.nameMatch * 100) - 1}%)</li>
                <li>• Sanctions match block: ≥ {RULE_THRESHOLDS.sanctionsMatch.toFixed(2)} ({Math.round(RULE_THRESHOLDS.sanctionsMatch * 100)}%)</li>
                <li>• Document max age: {RULE_THRESHOLDS.docMaxAgeDays} days</li>
              </ul>
            </div>
          </section>

          <section aria-labelledby="help-glossary-heading">
            <div className="flex items-center gap-2">
              <BookOpen size={18} className="text-brand-700" aria-hidden="true" />
              <h3 id="help-glossary-heading" className="font-bold text-ink-900">
                Glossary
              </h3>
            </div>
            <dl className="mt-3 space-y-3">
              {GLOSSARY_ITEMS.map((entry) => (
                <div key={entry.term} className="rounded-control border border-ink-200 p-3">
                  <dt className="text-small font-bold text-ink-900">{entry.term}</dt>
                  <dd className="mt-1 text-caption leading-relaxed text-ink-700">{entry.definition}</dd>
                </div>
              ))}
            </dl>
          </section>

          <section aria-labelledby="help-shortcuts-heading">
            <div className="flex items-center gap-2">
              <Keyboard size={18} className="text-brand-700" aria-hidden="true" />
              <h3 id="help-shortcuts-heading" className="font-bold text-ink-900">
                Keyboard shortcuts
              </h3>
            </div>
            <ul className="mt-3 space-y-2">
              {KEYBOARD_SHORTCUTS.map((item) => (
                <li key={item.keys} className="flex items-center justify-between gap-3 rounded-control border border-ink-200 px-3 py-2 text-small">
                  <span className="text-ink-700">{item.description}</span>
                  <kbd className="shrink-0 rounded bg-ink-100 px-2 py-0.5 font-mono text-caption font-bold text-ink-900 border border-ink-300">
                    {item.keys}
                  </kbd>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </aside>
    </div>,
    document.body,
  )
}
