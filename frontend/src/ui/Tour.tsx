import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { ArrowLeft, ArrowRight, Sparkles, X } from 'lucide-react'
import Button from './Button'

export type TourStep = {
  id: string
  title: string
  body: string
  targetSelector?: string
  extra?: ReactNode
}

type TourProps = {
  open: boolean
  steps: TourStep[]
  onClose: () => void
  onStepChange?: (step: TourStep, index: number) => void
}

type SpotRect = { top: number; left: number; width: number; height: number }

function findVisibleTarget(selector?: string): HTMLElement | null {
  if (!selector) return null
  const matches = Array.from(document.querySelectorAll<HTMLElement>(selector))
  return matches.find((el) => {
    const r = el.getBoundingClientRect()
    return r.width > 0 && r.height > 0
  }) ?? null
}

export default function Tour({ open, steps, onClose, onStepChange }: TourProps) {
  const [index, setIndex] = useState(0)
  const [spot, setSpot] = useState<SpotRect | null>(null)
  const cardRef = useRef<HTMLDivElement>(null)

  const step = steps[index]

  useEffect(() => {
    if (open) {
      setIndex(0)
    }
  }, [open])

  useEffect(() => {
    if (open && step) {
      onStepChange?.(step, index)
    }
  }, [open, step, index, onStepChange])

  useLayoutEffect(() => {
    if (!open || !step) return

    const measure = () => {
      const target = findVisibleTarget(step.targetSelector)
      if (!target) {
        setSpot(null)
        return
      }
      target.scrollIntoView({ block: 'nearest', inline: 'nearest' })
      const rect = target.getBoundingClientRect()
      const pad = 6
      setSpot({
        top: Math.max(4, rect.top - pad),
        left: Math.max(4, rect.left - pad),
        width: rect.width + pad * 2,
        height: rect.height + pad * 2,
      })
    }

    const timer = window.setTimeout(measure, 40)
    window.addEventListener('resize', measure)
    window.addEventListener('scroll', measure, true)
    return () => {
      window.clearTimeout(timer)
      window.removeEventListener('resize', measure)
      window.removeEventListener('scroll', measure, true)
    }
  }, [open, step])

  useEffect(() => {
    if (!open) return
    cardRef.current?.focus()
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        onClose()
      } else if (event.key === 'ArrowRight') {
        event.preventDefault()
        if (index < steps.length - 1) {
          setIndex((i) => i + 1)
        } else {
          onClose()
        }
      } else if (event.key === 'ArrowLeft') {
        event.preventDefault()
        setIndex((i) => Math.max(0, i - 1))
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [open, index, steps.length, onClose])

  if (!open || !step) return null

  const cardWidth = Math.min(400, window.innerWidth - 32)
  let cardTop = Math.max(16, (window.innerHeight - 280) / 2)
  let cardLeft = Math.max(16, (window.innerWidth - cardWidth) / 2)

  if (spot) {
    const rightSpace = window.innerWidth - (spot.left + spot.width)
    if (rightSpace >= cardWidth + 24) {
      cardLeft = spot.left + spot.width + 16
      cardTop = Math.max(16, Math.min(spot.top, window.innerHeight - 310))
    } else if (window.innerHeight - (spot.top + spot.height) >= 260) {
      cardTop = spot.top + spot.height + 14
      cardLeft = Math.max(16, Math.min(spot.left, window.innerWidth - cardWidth - 16))
    } else if (spot.top >= 260) {
      cardTop = Math.max(16, spot.top - 260)
      cardLeft = Math.max(16, Math.min(spot.left, window.innerWidth - cardWidth - 16))
    }
  }

  return createPortal(
    <div className="fixed inset-0 z-[90]" role="dialog" aria-modal="true" aria-labelledby="tour-step-title">
      {/* Backdrop or spotlight ring */}
      {spot ? (
        <>
          <div
            aria-hidden="true"
            onClick={onClose}
            style={{
              position: 'fixed',
              top: spot.top,
              left: spot.left,
              width: spot.width,
              height: spot.height,
              borderRadius: '0.875rem',
              boxShadow: '0 0 0 9999px rgba(15, 23, 42, 0.58)',
              border: '3px solid var(--color-brand-500)',
              pointerEvents: 'none',
            }}
          />
          <div aria-hidden="true" className="fixed inset-0" onClick={onClose} />
        </>
      ) : (
        <div aria-hidden="true" className="fixed inset-0 bg-ink-900/60" onClick={onClose} />
      )}

      <div
        ref={cardRef}
        tabIndex={-1}
        style={{ top: cardTop, left: cardLeft, width: cardWidth }}
        className="fixed z-[91] rounded-card border border-ink-200 bg-white p-5 text-ink-900 shadow-e3 outline-none"
      >
        <div className="flex items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-brand-50 px-2.5 py-1 text-caption font-bold text-brand-700">
            <Sparkles size={13} aria-hidden="true" />
            Step {index + 1} of {steps.length}
          </span>
          <button
            type="button"
            aria-label="Close tour"
            onClick={onClose}
            className="flex size-8 items-center justify-center rounded-full text-ink-600 hover:bg-ink-100 hover:text-ink-900"
          >
            <X size={16} aria-hidden="true" />
          </button>
        </div>

        <h3 id="tour-step-title" className="mt-3 text-title-2 font-bold text-ink-900">
          {step.title}
        </h3>
        <p className="mt-2 text-small leading-relaxed text-ink-700">{step.body}</p>
        {step.extra && <div className="mt-3">{step.extra}</div>}

        <div className="mt-5 flex items-center justify-between gap-2 border-t border-ink-200 pt-3">
          <button
            type="button"
            onClick={onClose}
            className="text-small font-semibold text-ink-600 hover:text-ink-900"
          >
            Skip tour
          </button>
          <div className="flex items-center gap-2">
            {index > 0 && (
              <Button
                size="sm"
                variant="secondary"
                icon={<ArrowLeft size={15} aria-hidden="true" />}
                onClick={() => setIndex((i) => Math.max(0, i - 1))}
              >
                Back
              </Button>
            )}
            <Button
              size="sm"
              variant="primary"
              iconAfter={index < steps.length - 1 ? <ArrowRight size={15} aria-hidden="true" /> : undefined}
              onClick={() => {
                if (index < steps.length - 1) {
                  setIndex((i) => i + 1)
                } else {
                  onClose()
                }
              }}
            >
              {index < steps.length - 1 ? 'Next' : 'Finish'}
            </Button>
          </div>
        </div>
      </div>
    </div>,
    document.body,
  )
}
