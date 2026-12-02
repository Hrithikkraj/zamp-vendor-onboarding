import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { CircleCheck, CircleExclamationPoint, Info, X } from 'lucide-react'
import { ToastContext, type ToastInput, type ToastItem } from './toastContext'
import { cx } from './cx'

const LOOK = {
  success: { icon: CircleCheck, iconClass: 'text-success-500' },
  error: { icon: CircleExclamationPoint, iconClass: 'text-danger-400' },
  info: { icon: Info, iconClass: 'text-info-300' },
}

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([])
  const nextId = useRef(1)
  const dismiss = useCallback((id: number) => setToasts((current) => current.filter((toast) => toast.id !== id)), [])
  const show = useCallback((input: ToastInput) => {
    const toast = { id: nextId.current++, tone: input.tone ?? 'info', message: input.message }
    setToasts((current) => [...current, toast].slice(-3))
  }, [])

  return (
    <ToastContext.Provider value={show}>
      {children}
      {createPortal(
        <div className="pointer-events-none fixed inset-x-0 bottom-6 z-[60] flex flex-col items-center gap-2 px-4">
          {toasts.map((toast) => <ToastCard key={toast.id} toast={toast} onDismiss={dismiss} />)}
        </div>,
        document.body,
      )}
    </ToastContext.Provider>
  )
}

function ToastCard({ toast, onDismiss }: { toast: ToastItem; onDismiss: (id: number) => void }) {
  const { icon: Icon, iconClass } = LOOK[toast.tone]
  useEffect(() => {
    const timer = window.setTimeout(() => onDismiss(toast.id), 4500)
    return () => window.clearTimeout(timer)
  }, [onDismiss, toast.id])

  return (
    <div role={toast.tone === 'error' ? 'alert' : 'status'} className={cx('pointer-events-auto flex w-full max-w-sm items-start gap-3 rounded-card bg-ink-900 py-2 pr-2 pl-4 text-white shadow-e3')}>
      <Icon aria-hidden="true" size={20} className={cx('mt-3 shrink-0', iconClass)} />
      <p className="min-w-0 flex-1 py-2.5 text-small font-medium break-words">{toast.message}</p>
      <button type="button" aria-label="Dismiss" className="flex size-11 shrink-0 items-center justify-center rounded-full text-ink-300" onClick={() => onDismiss(toast.id)}>
        <X size={18} aria-hidden="true" />
      </button>
    </div>
  )
}
