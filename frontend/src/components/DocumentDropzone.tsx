import { useRef, useState, type ReactNode } from 'react'
import { Upload, X } from 'lucide-react'

export function validateFile(file: File) {
  const valid = ['application/pdf', 'image/png', 'image/jpeg'].includes(file.type) || /\.(pdf|png|jpe?g)$/i.test(file.name)
  return valid && file.size <= 10 * 1024 * 1024 ? null : 'Upload a PDF, PNG or JPEG file no larger than 10 MB.'
}

export default function DocumentDropzone({
  label,
  value,
  onChange,
}: {
  label: ReactNode
  value: File | null
  onChange: (file: File | null) => void
}) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [error, setError] = useState('')
  function choose(file?: File) {
    if (!file) return
    const problem = validateFile(file)
    setError(problem ?? '')
    onChange(problem ? null : file)
  }
  return (
    <div>
      <span className="field-label">{label}</span>
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault()
          choose(event.dataTransfer.files[0])
        }}
        className="flex min-h-28 w-full items-center justify-center rounded-card border border-dashed border-ink-300 bg-white px-4 text-center hover:border-brand-400 hover:bg-brand-50/30"
      >
        {value ? (
          <span className="flex items-center gap-3 text-small font-semibold text-ink-900">
            <Upload size={18} />
            {value.name} ({Math.round(value.size / 1024)} KB)
          </span>
        ) : (
          <span className="text-small text-ink-700">Choose or drop PDF, PNG or JPEG</span>
        )}
      </button>
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.png,.jpg,.jpeg"
        className="sr-only"
        onChange={(event) => choose(event.target.files?.[0])}
      />
      {value && (
        <button
          type="button"
          className="mt-2 flex items-center gap-1 text-small font-semibold text-ink-700 hover:text-danger-700"
          onClick={() => onChange(null)}
        >
          <X size={16} />
          Remove
        </button>
      )}
      {error && <p className="field-error">{error}</p>}
    </div>
  )
}
