import { CheckCircle2, CircleAlert, LoaderCircle, MinusCircle } from 'lucide-react'
import type { DecisionStatus, RunStatus } from '../api/types'
import { STATUS_LABELS } from '../lib/labels'
import Badge from '../ui/Badge'

export default function StatusPill({ runStatus, decisionStatus, pendingOn }: { runStatus: RunStatus; decisionStatus?: DecisionStatus | null; pendingOn?: 'vendor' | 'internal' | null }) {
  if (runStatus === 'queued' || runStatus === 'running') {
    return <Badge tone="brand" icon={<LoaderCircle className="animate-spin" size={14} />}>Processing</Badge>
  }
  if (runStatus === 'errored') return <Badge tone="danger" icon={<CircleAlert size={14} />}>Error</Badge>
  if (!decisionStatus) return <Badge tone="neutral" icon={<MinusCircle size={14} />}>No decision</Badge>
  if (decisionStatus === 'pending') {
    return <Badge tone="warn" icon={<CircleAlert size={14} />}>{pendingOn === 'vendor' ? 'Pending: waiting on vendor' : 'Pending: internal review'}</Badge>
  }
  const look = STATUS_LABELS[decisionStatus]
  return <Badge tone={look.tone} icon={decisionStatus === 'approved' ? <CheckCircle2 size={14} /> : undefined}>{look.label}</Badge>
}
