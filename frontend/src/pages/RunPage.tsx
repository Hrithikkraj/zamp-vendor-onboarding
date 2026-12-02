import { useState } from 'react'
import { useRunStream } from '../hooks/useRunStream'
import { navigate } from '../lib/route'
import { formatDuration } from '../lib/labels'
import Button from '../ui/Button'
import Card from '../ui/Card'
import EmptyState from '../ui/EmptyState'
import StageTimeline from '../components/StageTimeline'
import DocumentPanel from '../components/DocumentPanel'
import DecisionCard from '../components/DecisionCard'
import MessagesPanel from '../components/MessagesPanel'
import StatusPill from '../components/StatusPill'
import ConnectionDot from '../components/ConnectionDot'
import Chip from '../ui/Chip'

export default function RunPage({ runId }: { runId: number | undefined }) {
  const { run, connection, elapsedMs } = useRunStream(runId)
  const [tab, setTab] = useState<'documents' | 'messages' | 'findings' | 'audit'>('documents')

  if (!runId) return <EmptyState picture="error" title="Run not found" text="Choose a valid run or start a new submission." action={<Button onClick={() => navigate('#/new')}>New submission</Button>} role="alert" />
  if (connection === 'error' && !run) return <EmptyState picture="offline" title="Backend unavailable" text="Start the backend and retry." role="alert" action={<Button onClick={() => window.location.reload()}>Retry</Button>} />
  if (!run) return <Card><p role="status">Loading run…</p></Card>

  const processing = run.status === 'queued' || run.status === 'running'
  const findings = run.stages.flatMap((stage) => stage.findings.map((finding) => ({ finding, stage: stage.label })))
  const auditEvents = [
    ...(run.started_at ? [{ at: run.started_at, label: 'Run started', status: 'Started', summary: 'Submission received' }] : []),
    ...run.stages.flatMap((stage) => [
      ...(stage.started_at ? [{ at: stage.started_at, label: stage.label, status: 'Started', summary: 'Stage processing began' }] : []),
      ...(stage.finished_at ? [{ at: stage.finished_at, label: stage.label, status: stage.status, summary: `${stage.checks.length} checks, ${stage.findings.length} findings` }] : []),
    ]),
    ...(run.finished_at ? [{ at: run.finished_at, label: 'Run finished', status: 'Finished', summary: run.decision?.headline || 'Processing complete' }] : []),
  ].sort((a, b) => a.at.localeCompare(b.at))
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-caption text-ink-500">Run #{run.run_id}</p>
          <h1 className="mt-1 text-display font-bold">{run.vendor.legal_name || 'Unnamed vendor'} <span className="text-title-2 text-ink-500">{run.vendor.country || ''}</span></h1>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <StatusPill runStatus={run.status} decisionStatus={run.decision?.status} pendingOn={run.decision?.pending_on} />
          <ConnectionDot connection={connection} />
          <span className="text-small text-ink-500">{formatDuration(processing ? elapsedMs : run.duration_ms)}</span>
          <Button className="print:hidden" variant="secondary" onClick={() => navigate('#/new')}>New submission</Button>
          {run.status === 'finished' && <Button className="print:hidden" variant="secondary" onClick={() => { window.location.href = `/api/runs/${run.run_id}/report` }}>Download report</Button>}
          {run.status === 'finished' && <Button className="print:hidden" variant="secondary" onClick={() => window.print()}>Print</Button>}
        </div>
      </div>
      {run.status === 'errored' && <div className="notice-error" role="alert">The run failed to process. Review the failed stage below.</div>}
      <div className="grid gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(300px,2fr)]">
        <StageTimeline stages={run.stages} />
        <div className="lg:sticky lg:top-6 lg:self-start space-y-5">
          <DecisionCard decision={run.decision} durationMs={processing ? elapsedMs : run.duration_ms} runStatus={run.status} />
          <div className="flex gap-2">
            <Chip selected={tab === 'documents'} onClick={() => setTab('documents')}>Documents</Chip>
            <Chip selected={tab === 'messages'} onClick={() => setTab('messages')}>Messages</Chip>
            <Chip selected={tab === 'findings'} onClick={() => setTab('findings')}>Findings</Chip>
            <Chip selected={tab === 'audit'} onClick={() => setTab('audit')}>Audit trail</Chip>
          </div>
          {tab === 'documents' && <DocumentPanel documents={run.documents} />}
          {tab === 'messages' && <MessagesPanel messages={run.messages} />}
          {tab === 'findings' && <Card><h3 className="font-bold">Findings</h3>{findings.length ? <ul className="mt-3 space-y-3">{findings.map(({ finding, stage }, index) => <li key={index} className="rounded-control border border-ink-200 p-3"><p className="text-caption text-ink-500">{stage}</p><p className="mt-1 text-small">{finding.message}</p></li>)}</ul> : <p className="mt-2 text-small text-ink-500">No findings.</p>}</Card>}
          {tab === 'audit' && <Card><h3 className="font-bold">Audit trail</h3><ol className="mt-3 space-y-3">{auditEvents.map((event, index) => <li key={`${event.at}-${index}`} className="rounded-control border border-ink-200 p-3"><time className="text-caption text-ink-500" dateTime={event.at}>{event.at}</time><p className="mt-1 font-semibold">{event.label} · {event.status}</p><p className="mt-1 text-small">{event.summary}</p></li>)}</ol></Card>}
        </div>
      </div>
      <span className="sr-only" aria-live="polite">{run.stages.find((stage) => stage.status === 'running')?.label ?? 'Run status updated'}</span>
    </div>
  )
}
