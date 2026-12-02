import { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Circle, MinusCircle, XCircle } from 'lucide-react'
import type { Stage } from '../api/types'
import { formatDuration } from '../lib/labels'
import Spinner from '../ui/Spinner'
import CheckList from './CheckList'
import FindingRow from './FindingRow'

export default function StageRow({ stage, forceOpen }: { stage: Stage; forceOpen?: boolean }) {
  const [open, setOpen] = useState(Boolean(forceOpen))
  useEffect(() => {
    const openForPrint = () => setOpen(true)
    window.addEventListener('beforeprint', openForPrint)
    return () => window.removeEventListener('beforeprint', openForPrint)
  }, [])
  const Icon = stage.status === 'running' ? Spinner : stage.status === 'passed' ? CheckCircle2 : stage.status === 'flagged' ? AlertTriangle : stage.status === 'failed' ? XCircle : stage.status === 'skipped' ? MinusCircle : Circle
  const duration = stage.started_at && stage.finished_at ? formatDuration(new Date(stage.finished_at).getTime() - new Date(stage.started_at).getTime()) : null
  return (
    <li className="border-b border-ink-200 last:border-0">
      <button type="button" aria-expanded={open} onClick={() => setOpen((value) => !value)} className="flex w-full items-center gap-3 px-4 py-4 text-left">
        <Icon size={20} className={stage.status === 'running' ? 'text-brand-600 animate-spin' : stage.status === 'passed' ? 'text-success-700' : stage.status === 'flagged' ? 'text-warn-700' : stage.status === 'failed' ? 'text-danger-700' : 'text-ink-400'} />
        <span className="min-w-0 flex-1">
          <span className="block font-bold text-ink-900">{stage.label}</span>
          <span className="block text-small text-ink-500">{stage.status === 'running' ? 'Running now' : stage.status === 'skipped' ? 'Skipped' : `${stage.checks.length} checks · ${stage.findings.length} findings${duration ? ` · ${duration}` : ''}`}</span>
        </span>
      </button>
      {open && <div className="px-4 pb-4">
        {stage.status === 'running' && stage.key === 'document_read' && <p className="mb-3 text-small text-ink-500">Reading scanned documents can take up to 20 seconds.</p>}
        <CheckList checks={stage.checks} />
        {stage.findings.map((finding, index) => <FindingRow key={`${finding.code}-${index}`} finding={finding} />)}
      </div>}
    </li>
  )
}
