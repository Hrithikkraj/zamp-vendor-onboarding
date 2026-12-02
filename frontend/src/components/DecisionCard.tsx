import type { Decision, Stage } from '../api/types'
import { formatDuration, SEVERITY_LABELS } from '../lib/labels'
import { decisionNextStep, SEVERITY_HELP } from '../lib/helpText'
import { groupFindingsBySeverity } from '../lib/stageSummary'
import Badge from '../ui/Badge'
import Card from '../ui/Card'
import InfoTip from '../ui/InfoTip'
import { Skeleton } from '../ui/Skeleton'
import StatusPill from './StatusPill'

export default function DecisionCard({
  decision,
  durationMs,
  runStatus,
  stages = [],
}: {
  decision: Decision | null
  durationMs: number
  runStatus: 'queued' | 'running' | 'finished' | 'errored'
  stages?: Stage[]
}) {
  if (!decision) {
    return (
      <Card>
        <h3 className="text-title-2 font-bold text-ink-900">Decision</h3>
        <div className="mt-4 space-y-3">
          <p className="text-small text-ink-600">
            The final decision (Approved, Pending, or Rejected) appears as soon as all 9 verification stages finish.
          </p>
          <Skeleton className="h-8 w-2/3" />
          <Skeleton className="h-16 w-full" />
        </div>
      </Card>
    )
  }

  const nextStep = decisionNextStep(decision.status, decision.pending_on, decision.vendor_actions)
  const grouped = groupFindingsBySeverity(stages)
  const topReasons = decision.reasons.slice(0, 3)

  const nextBoxClass =
    decision.status === 'approved'
      ? 'border-success-100 bg-success-50 text-success-700'
      : decision.status === 'rejected'
        ? 'border-danger-100 bg-danger-50 text-danger-800'
        : 'border-warn-100 bg-warn-50 text-warn-700'

  return (
    <Card>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <StatusPill runStatus={runStatus} decisionStatus={decision.status} pendingOn={decision.pending_on} />
        <span className="text-caption font-semibold text-ink-600">Duration: {formatDuration(durationMs)}</span>
      </div>

      <h3 className="mt-3 text-title-1 font-bold text-ink-900">{decision.headline}</h3>

      <div className={`mt-4 rounded-control border p-3 text-small font-semibold ${nextBoxClass}`}>
        {nextStep}
      </div>

      <div className="mt-4 rounded-control border border-ink-200 bg-ink-50 p-3.5">
        <p className="font-bold text-ink-900">Why this decision?</p>
        {topReasons.length > 0 ? (
          <ul className="mt-2 list-disc space-y-1 pl-5 text-small text-ink-800">
            {topReasons.map((reason, index) => (
              <li key={index}>{reason}</li>
            ))}
          </ul>
        ) : (
          <p className="mt-1.5 text-small text-ink-700">
            All 9 stages passed with no blocking, vendor-fix, or internal-review issues.
          </p>
        )}
      </div>

      {grouped.length > 0 && (
        <div className="mt-4 space-y-3">
          <p className="text-small font-bold text-ink-900">Findings by severity</p>
          {grouped.map((group) => {
            const look = SEVERITY_LABELS[group.severity]
            const help = SEVERITY_HELP[group.severity]
            return (
              <div key={group.severity} className="rounded-control border border-ink-200 bg-white p-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5">
                    <Badge tone={look.tone}>{look.label}</Badge>
                    <InfoTip title={help.label} body={help.summary} />
                  </span>
                  <span className="text-caption font-semibold text-ink-600">
                    {group.findings.length} item{group.findings.length === 1 ? '' : 's'}
                  </span>
                </div>
                <p className="mt-2 text-caption text-ink-700">
                  <strong>For vendor:</strong> {help.forVendor} <strong>For buyer:</strong> {help.forBuyer}
                </p>
                <ul className="mt-2 space-y-1.5 border-t border-ink-100 pt-2 text-small text-ink-800">
                  {group.findings.map((entry, idx) => (
                    <li key={`${entry.finding.code}-${idx}`} className="flex flex-col">
                      <span className="text-caption font-semibold text-ink-600">{entry.stageLabel}</span>
                      <span>{entry.finding.message}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )
          })}
        </div>
      )}
    </Card>
  )
}
