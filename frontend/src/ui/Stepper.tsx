import { Check } from 'lucide-react'
import { cx } from './cx'

type Step = { key: string; label: string }

type Props = {
  label: string
  steps: Step[]
  current: number
  canOpen?: (index: number) => boolean
  onOpen?: (index: number) => void
  className?: string
}

export default function Stepper({ label, steps, current, canOpen, onOpen, className }: Props) {
  const count = steps.length
  const progress = count > 1 ? Math.min(1, Math.max(0, current / (count - 1))) : 1
  const inset = `${50 / count}%`

  return (
    <nav aria-label={label} className={className}>
      <ol className="relative grid" style={{ gridTemplateColumns: `repeat(${count}, minmax(0, 1fr))` }}>
        <span aria-hidden="true" className="absolute top-4 h-0.5 -translate-y-1/2 rounded-full bg-ink-200" style={{ left: inset, right: inset }} />
        <span aria-hidden="true" className="absolute top-4 h-0.5 origin-left -translate-y-1/2 rounded-full bg-brand-600" style={{ left: inset, right: inset, transform: `scaleX(${progress})` }} />
        {steps.map((step, index) => {
          const isDone = index < current
          const isCurrent = index === current
          const isOpenable = !isCurrent && Boolean(onOpen) && (canOpen?.(index) ?? true)
          const circle = (
            <span className="relative flex size-8 items-center justify-center">
              {isCurrent && <span aria-hidden="true" className="absolute inset-0 animate-pulse-ring rounded-full bg-brand-600" />}
              <span className={cx(
                'relative flex size-8 items-center justify-center rounded-full text-caption font-bold',
                isDone && 'bg-brand-600 text-white',
                isCurrent && 'bg-brand-600 text-white ring-4 ring-brand-100',
                !isDone && !isCurrent && 'bg-white text-ink-500 ring-[1.5px] ring-ink-300',
              )}>
                {isDone ? <Check aria-hidden="true" size={16} strokeWidth={3} /> : index + 1}
              </span>
            </span>
          )
          const text = (
            <span className={cx('mt-1.5 block px-1 text-center text-caption leading-tight break-words', isCurrent ? 'font-bold text-ink-900' : isDone ? 'font-semibold text-ink-700' : 'text-ink-500')}>
              {step.label}
            </span>
          )
          return (
            <li key={step.key} className="relative flex justify-center" aria-current={isCurrent ? 'step' : undefined}>
              {isOpenable ? (
                <button type="button" className="flex min-h-11 w-full flex-col items-center rounded-control pb-1" onClick={() => onOpen?.(index)}>
                  {circle}{text}
                </button>
              ) : (
                <span className="flex w-full flex-col items-center pb-1">{circle}{text}</span>
              )}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
