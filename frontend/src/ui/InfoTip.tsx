import { useCallback, useEffect, useId, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { Info } from 'lucide-react'
import { cx } from './cx'

type InfoTipProps = {
  title?: string
  body: ReactNode
  extra?: ReactNode
  label?: string
  className?: string
}

export default function InfoTip({ title, body, extra, label, className }: InfoTipProps) {
  const tipId = useId()
  const triggerRef = useRef<HTMLButtonElement>(null)
  const panelRef = useRef<HTMLSpanElement>(null)
  const closeTimer = useRef<number | null>(null)
  const [open, setOpen] = useState(false)
  const [coords, setCoords] = useState<{ top: number; left: number; placeAbove: boolean }>({
    top: 0,
    left: 0,
    placeAbove: false,
  })

  const clearTimer = () => {
    if (closeTimer.current !== null) {
      window.clearTimeout(closeTimer.current)
      closeTimer.current = null
    }
  }

  const updatePosition = useCallback(() => {
    const el = triggerRef.current
    if (!el) return
    const rect = el.getBoundingClientRect()
    const tipWidth = 288
    const margin = 12
    const spaceBelow = window.innerHeight - rect.bottom
    const placeAbove = spaceBelow < 160 && rect.top > 160
    const rawLeft = rect.left + rect.width / 2 - tipWidth / 2
    const left = Math.max(margin, Math.min(rawLeft, window.innerWidth - tipWidth - margin))
    const top = placeAbove ? rect.top - 8 : rect.bottom + 8
    setCoords({ top, left, placeAbove })
  }, [])

  const openTip = useCallback(() => {
    clearTimer()
    updatePosition()
    setOpen(true)
  }, [updatePosition])

  const scheduleClose = useCallback(() => {
    clearTimer()
    closeTimer.current = window.setTimeout(() => setOpen(false), 120)
  }, [])

  useEffect(() => {
    if (!open) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false)
        triggerRef.current?.focus()
      }
    }
    const onPointerDown = (event: PointerEvent) => {
      const target = event.target as Node
      if (!triggerRef.current?.contains(target) && !panelRef.current?.contains(target)) {
        setOpen(false)
      }
    }
    const onScrollOrResize = () => updatePosition()
    window.addEventListener('keydown', onKey)
    window.addEventListener('pointerdown', onPointerDown)
    window.addEventListener('scroll', onScrollOrResize, true)
    window.addEventListener('resize', onScrollOrResize)
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('pointerdown', onPointerDown)
      window.removeEventListener('scroll', onScrollOrResize, true)
      window.removeEventListener('resize', onScrollOrResize)
    }
  }, [open, updatePosition])

  useEffect(() => () => clearTimer(), [])

  const accessibleLabel = label ?? (title ? `More info about ${title}` : 'More info')

  return (
    <span className={cx('inline-flex items-center align-middle', className)}>
      <button
        ref={triggerRef}
        type="button"
        aria-label={accessibleLabel}
        aria-expanded={open}
        aria-describedby={open ? tipId : undefined}
        onClick={(event) => {
          event.stopPropagation()
          if (open) {
            setOpen(false)
          } else {
            openTip()
          }
        }}
        onMouseEnter={openTip}
        onMouseLeave={scheduleClose}
        onFocus={openTip}
        onBlur={(event) => {
          const next = event.relatedTarget as Node | null
          if (!panelRef.current?.contains(next)) {
            scheduleClose()
          }
        }}
        className="inline-flex size-5 items-center justify-center rounded-full text-ink-600 transition-colors hover:bg-brand-50 hover:text-brand-700 focus-visible:bg-brand-50 focus-visible:text-brand-700"
      >
        <Info size={14} aria-hidden="true" />
      </button>
      {open &&
        createPortal(
          <span
            ref={panelRef}
            id={tipId}
            role="tooltip"
            onMouseEnter={clearTimer}
            onMouseLeave={scheduleClose}
            style={{
              position: 'fixed',
              top: coords.top,
              left: coords.left,
              width: 288,
              transform: coords.placeAbove ? 'translateY(-100%)' : undefined,
            }}
            className="z-[80] block rounded-control border border-ink-200 bg-ink-900 p-3 text-left text-caption leading-relaxed text-white shadow-e3"
          >
            {title && <span className="mb-1 block font-bold text-white">{title}</span>}
            <span className="block text-ink-100">{body}</span>
            {extra && <span className="mt-1.5 block border-t border-ink-700 pt-1.5 text-brand-200">{extra}</span>}
          </span>,
          document.body,
        )}
    </span>
  )
}
