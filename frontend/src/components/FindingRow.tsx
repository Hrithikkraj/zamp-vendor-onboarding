import type { Finding } from '../api/types'
import { SEVERITY_LABELS } from '../lib/labels'
import { SEVERITY_HELP } from '../lib/helpText'
import Badge from '../ui/Badge'
import InfoTip from '../ui/InfoTip'

export default function FindingRow({ finding }: { finding: Finding }) {
  const look = SEVERITY_LABELS[finding.severity]
  const help = SEVERITY_HELP[finding.severity]
  return (
    <div className="mt-3 rounded-control border border-ink-200 bg-ink-50/70 p-3.5">
      <div className="flex flex-wrap items-center gap-1.5">
        <Badge tone={look.tone}>{look.label}</Badge>
        <InfoTip
          title={help.label}
          body={help.summary}
          extra={`For vendor: ${help.forVendor} · For buyer: ${help.forBuyer}`}
        />
        {finding.field && (
          <span className="rounded bg-white px-2 py-0.5 text-caption font-semibold text-ink-700 border border-ink-200">
            Field: {finding.field}
          </span>
        )}
      </div>
      <p className="mt-2 text-small text-ink-900">{finding.message}</p>
      {finding.vendor_action && (
        <p className="mt-2 text-small font-semibold text-warn-700">
          We will ask the vendor: {finding.vendor_action}
        </p>
      )}
    </div>
  )
}
