import type { Decision } from '../api/types'
import { formatDuration } from '../lib/labels'
import Card from '../ui/Card'
import { Skeleton } from '../ui/Skeleton'
import StatusPill from './StatusPill'

export default function DecisionCard({ decision, durationMs, runStatus }: { decision: Decision | null; durationMs: number; runStatus: 'queued' | 'running' | 'finished' | 'errored' }) {
  if (!decision) return <Card><h3 className="text-title-2 font-bold">Decision</h3><div className="mt-4 space-y-3"><p className="text-small text-ink-500">The decision appears when all checks finish.</p><Skeleton className="h-8 w-2/3" /><Skeleton className="h-16 w-full" /></div></Card>
  const next = decision.status === 'approved' ? 'Vendor can be paid.' : decision.status === 'pending' && decision.pending_on === 'vendor' ? 'Waiting for the vendor to fix the items below.' : decision.status === 'pending' ? 'Our team needs to review before approval.' : 'Onboarding stopped.'
  return (
    <Card>
      <StatusPill runStatus={runStatus} decisionStatus={decision.status} pendingOn={decision.pending_on} />
      <h3 className="mt-3 text-title-1 font-bold">{decision.headline}</h3>
      {decision.reasons.length > 0 && <div className="mt-4"><p className="font-bold">Why</p><ul className="mt-2 list-disc space-y-1 pl-5 text-small">{decision.reasons.map((reason, index) => <li key={index}>{reason}</li>)}</ul></div>}
      <p className="mt-4 text-small font-semibold">{next}</p>
      <p className="mt-2 text-caption text-ink-500">Total duration: {formatDuration(durationMs)}</p>
    </Card>
  )
}
