import { CheckCircle2, CircleAlert, LoaderCircle, MinusCircle } from 'lucide-react'
import type { DecisionStatus, RunStatus } from '../api/types'
import { STATUS_LABELS } from '../lib/labels'
import { STATUS_HELP } from '../lib/helpText'
import Badge from '../ui/Badge'
import InfoTip from '../ui/InfoTip'

export default function StatusPill({
  runStatus,
  decisionStatus,
  pendingOn,
}: {
  runStatus: RunStatus
  decisionStatus?: DecisionStatus | null
  pendingOn?: 'vendor' | 'internal' | null
}) {
  if (runStatus === 'queued' || runStatus === 'running') {
    const help = STATUS_HELP.processing
    return (
      <span className="inline-flex items-center gap-1.5">
        <Badge tone="brand" icon={<LoaderCircle className="animate-spin" size={14} />}>
          {help.label}
        </Badge>
        <InfoTip title={help.label} body={help.description} />
      </span>
    )
  }
  if (runStatus === 'errored') {
    const help = STATUS_HELP.errored
    return (
      <span className="inline-flex items-center gap-1.5">
        <Badge tone="danger" icon={<CircleAlert size={14} />}>
          {help.label}
        </Badge>
        <InfoTip title={help.label} body={help.description} />
      </span>
    )
  }
  if (!decisionStatus) {
    return (
      <Badge tone="neutral" icon={<MinusCircle size={14} />}>
        No decision
      </Badge>
    )
  }
  if (decisionStatus === 'pending') {
    const help = pendingOn === 'vendor' ? STATUS_HELP.pending_vendor : STATUS_HELP.pending_internal
    return (
      <span className="inline-flex items-center gap-1.5">
        <Badge tone="warn" icon={<CircleAlert size={14} />}>
          {help.label}
        </Badge>
        <InfoTip title={help.label} body={help.description} />
      </span>
    )
  }
  const look = STATUS_LABELS[decisionStatus]
  const help = STATUS_HELP[decisionStatus]
  return (
    <span className="inline-flex items-center gap-1.5">
      <Badge tone={look.tone} icon={decisionStatus === 'approved' ? <CheckCircle2 size={14} /> : undefined}>
        {look.label}
      </Badge>
      <InfoTip title={help.label} body={help.description} />
    </span>
  )
}
