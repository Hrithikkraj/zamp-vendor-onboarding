import { CheckCircle2, XCircle } from 'lucide-react'
import type { Check } from '../api/types'

export default function CheckList({ checks }: { checks: Check[] }) {
  if (!checks.length) return <p className="py-2 text-small text-ink-500">No checks recorded.</p>
  return <ul className="space-y-2">{checks.map((check, index) => (
    <li key={`${check.name}-${index}`} className="flex items-start gap-2 text-small">
      {check.passed ? <CheckCircle2 size={16} className="mt-0.5 text-success-700" /> : <XCircle size={16} className="mt-0.5 text-danger-700" />}
      <span className={check.passed ? 'text-ink-700' : 'font-semibold text-danger-700'}>{check.detail}</span>
    </li>
  ))}</ul>
}
