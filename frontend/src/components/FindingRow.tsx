import type { Finding } from '../api/types'
import { SEVERITY_LABELS } from '../lib/labels'
import Badge from '../ui/Badge'

export default function FindingRow({ finding }: { finding: Finding }) {
  const look = SEVERITY_LABELS[finding.severity]
  return (
    <div className="mt-3 rounded-control border border-ink-200 p-3">
      <Badge tone={look.tone}>{look.label}</Badge>
      <p className="mt-2 text-small text-ink-800">{finding.message}</p>
      {finding.vendor_action && <p className="mt-2 text-small font-semibold text-warn-700">We will ask the vendor: {finding.vendor_action}</p>}
    </div>
  )
}
