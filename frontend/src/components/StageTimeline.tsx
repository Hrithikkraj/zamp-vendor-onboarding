import { AlertTriangle, CheckCircle2, Circle, MinusCircle, XCircle } from 'lucide-react'
import type { Stage } from '../api/types'
import { STAGE_STATUS_HELP } from '../lib/helpText'
import Card from '../ui/Card'
import InfoTip from '../ui/InfoTip'
import Spinner from '../ui/Spinner'
import StageRow from './StageRow'

const LEGEND_ITEMS = [
  { key: 'passed' as const, label: 'Passed', icon: CheckCircle2, cls: 'text-success-700' },
  { key: 'flagged' as const, label: 'Needs attention', icon: AlertTriangle, cls: 'text-warn-700' },
  { key: 'failed' as const, label: 'Failed', icon: XCircle, cls: 'text-danger-700' },
  { key: 'running' as const, label: 'Running', icon: Spinner, cls: 'text-brand-600 animate-spin' },
  { key: 'skipped' as const, label: 'Skipped', icon: MinusCircle, cls: 'text-ink-500' },
  { key: 'pending' as const, label: 'Pending', icon: Circle, cls: 'text-ink-500' },
]

export default function StageTimeline({ stages }: { stages: Stage[] }) {
  return (
    <Card>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-title-2 font-bold text-ink-900">Process stages</h2>
          <p className="mt-0.5 text-caption text-ink-600">
            Click any stage to inspect individual rule checks and findings.
          </p>
        </div>
      </div>

      <div
        aria-label="Timeline status legend"
        className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2 rounded-control border border-ink-200 bg-ink-50 px-3 py-2 text-caption text-ink-700"
      >
        <span className="font-bold text-ink-800">Legend:</span>
        {LEGEND_ITEMS.map(({ key, label, icon: Icon, cls }) => {
          const help = STAGE_STATUS_HELP[key]
          return (
            <span key={key} className="inline-flex items-center gap-1">
              <Icon size={14} aria-hidden="true" className={cls} />
              <span>{label}</span>
              <InfoTip title={help.label} body={help.description} />
            </span>
          )
        })}
      </div>

      <ul className="mt-3">
        {stages.map((stage, index) => (
          <StageRow
            key={stage.key}
            stage={stage}
            stepNumber={index + 1}
            forceOpen={stage.status === 'running' || stage.findings.length > 0}
          />
        ))}
      </ul>
    </Card>
  )
}
