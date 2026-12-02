import { useId } from 'react'
import { cx } from './cx'

export type SegmentOption<T extends string> = { value: T; label: string }
export default function SegmentedControl<T extends string>({ label, options, value, onChange }: { label: string; options: SegmentOption<T>[]; value: T; onChange: (value: T) => void }) {
  const id = useId()
  return (
    <div role="radiogroup" aria-label={label} className="inline-grid grid-cols-2 rounded-full bg-ink-100 p-1">
      {options.map((option, index) => (
        <button
          id={`${id}-${option.value}`}
          key={option.value}
          type="button"
          role="radio"
          aria-checked={value === option.value}
          tabIndex={value === option.value ? 0 : -1}
          onKeyDown={(event) => {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return
            event.preventDefault()
            const next = (index + (event.key === 'ArrowRight' ? 1 : -1) + options.length) % options.length
            onChange(options[next].value)
            document.getElementById(`${id}-${options[next].value}`)?.focus()
          }}
          onClick={() => onChange(option.value)}
          className={cx('min-h-11 rounded-full px-4 font-semibold', value === option.value ? 'bg-white text-ink-900 shadow-e1' : 'text-ink-600')}
        >
          {option.label}
        </button>
      ))}
    </div>
  )
}
