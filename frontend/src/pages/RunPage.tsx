import { useState } from 'react'
import { ChevronDown, Info } from 'lucide-react'
import { useRunStream } from '../hooks/useRunStream'
import { navigate } from '../lib/route'
import { formatDuration } from '../lib/labels'
import { STAGE_HELP, STAGE_ORDER } from '../lib/helpText'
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
import { Skeleton } from '../ui/Skeleton'

export default function RunPage({ runId }: { runId: number | undefined }) {
  const { run, connection, elapsedMs } = useRunStream(runId)
  const [tab, setTab] = useState<'documents' | 'messages' | 'findings' | 'audit'>('documents')
  const [howOpen, setHowOpen] = useState(false)

  if (!runId) {
    return (
      <EmptyState
        picture="box"
        title="No run selected"
        text="Pick a run from Vendors, or launch a demo scenario to watch all 9 verification stages execute live."
        action={
          <>
            <Button onClick={() => navigate('#/new')}>Run a demo scenario</Button>
            <Button variant="secondary" onClick={() => navigate('#/vendors')}>Browse vendors</Button>
          </>
        }
        role="status"
      />
    )
  }

  if (connection === 'error' && !run) {
    return (
      <EmptyState
        picture="offline"
        title="Backend not reachable"
        text="Could not connect to the onboarding server. Start the backend with start.bat, then click Retry."
        role="alert"
        action={
          <>
            <Button onClick={() => window.location.reload()}>Retry</Button>
            <Button variant="secondary" onClick={() => navigate('#/new')}>Go to New submission</Button>
          </>
        }
      />
    )
  }

  if (!run) {
    return (
      <Card>
        <p role="status" className="text-small font-semibold text-ink-800">
          Connecting to live pipeline run #{runId}…
        </p>
        <div className="mt-4 space-y-3">
          <Skeleton className="h-10 w-1/2" />
          <Skeleton className="h-24 w-full" />
        </div>
      </Card>
    )
  }

  const processing = run.status === 'queued' || run.status === 'running'
  const findings = run.stages.flatMap((stage) => stage.findings.map((finding) => ({ finding, stage: stage.label })))
  const auditEvents = [
    ...(run.started_at ? [{ at: run.started_at, label: 'Run started', status: 'Started', summary: 'Submission received' }] : []),
    ...run.stages.flatMap((stage) => [
      ...(stage.started_at ? [{ at: stage.started_at, label: stage.label, status: 'Started', summary: 'Stage processing began' }] : []),
      ...(stage.finished_at
        ? [{ at: stage.finished_at, label: stage.label, status: stage.status, summary: `${stage.checks.length} checks, ${stage.findings.length} findings` }]
        : []),
    ]),
    ...(run.finished_at ? [{ at: run.finished_at, label: 'Run finished', status: 'Finished', summary: run.decision?.headline || 'Processing complete' }] : []),
  ].sort((a, b) => a.at.localeCompare(b.at))

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-card border border-ink-200 bg-white p-5 shadow-e1">
        <div>
          <p className="text-caption font-semibold text-ink-600">Run #{run.run_id}</p>
          <h1 className="mt-1 text-display font-bold text-ink-900">
            {run.vendor.legal_name || 'Unnamed vendor'}{' '}
            <span className="text-title-2 font-semibold text-ink-600">{run.vendor.country || ''}</span>
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <StatusPill runStatus={run.status} decisionStatus={run.decision?.status} pendingOn={run.decision?.pending_on} />
          <ConnectionDot connection={connection} />
          <span className="text-small font-semibold text-ink-700">
            {formatDuration(processing ? elapsedMs : run.duration_ms)}
          </span>
          <Button className="print:hidden" variant="primary" onClick={() => navigate('#/new')}>
            New submission
          </Button>
          {run.status === 'finished' && (
            <Button
              className="print:hidden"
              variant="secondary"
              onClick={() => {
                window.location.href = `/api/runs/${run.run_id}/report`
              }}
            >
              Download report
            </Button>
          )}
          {run.status === 'finished' && (
            <Button className="print:hidden" variant="secondary" onClick={() => window.print()}>
              Print
            </Button>
          )}
        </div>
      </div>

      {run.status === 'errored' && (
        <div className="notice-error" role="alert">
          The run failed to process. Review the failed stage below, or try starting a new run.
        </div>
      )}

      <Card variant="flat" className="print:hidden">
        <button
          type="button"
          aria-expanded={howOpen}
          onClick={() => setHowOpen((value) => !value)}
          className="flex w-full items-center justify-between gap-3 text-left"
        >
          <span className="flex items-center gap-2 font-bold text-ink-900">
            <Info size={18} className="text-brand-700" aria-hidden="true" />
            How this works: the 9 verification stages
          </span>
          <span className="inline-flex items-center gap-1 text-small font-semibold text-brand-700">
            {howOpen ? 'Hide' : 'Show flow'}
            <ChevronDown size={16} aria-hidden="true" className={`transition-transform ${howOpen ? 'rotate-180' : ''}`} />
          </span>
        </button>
        {howOpen && (
          <ol className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {STAGE_ORDER.map((key, idx) => {
              const info = STAGE_HELP[key]
              return (
                <li key={key} className="rounded-control border border-ink-200 bg-ink-50 p-3">
                  <p className="text-small font-bold text-ink-900">
                    <span className="mr-1.5 inline-flex size-5 items-center justify-center rounded-full bg-brand-600 text-caption font-bold text-white">
                      {idx + 1}
                    </span>
                    {info.label}
                  </p>
                  <p className="mt-1.5 text-caption leading-relaxed text-ink-700">{info.shortSummary}</p>
                </li>
              )
            })}
          </ol>
        )}
      </Card>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,3fr)_minmax(300px,2fr)]">
        <StageTimeline stages={run.stages} />
        <div className="space-y-5 lg:sticky lg:top-6 lg:self-start">
          <DecisionCard
            decision={run.decision}
            durationMs={processing ? elapsedMs : run.duration_ms}
            runStatus={run.status}
            stages={run.stages}
          />
          <div className="flex flex-wrap gap-2">
            <Chip selected={tab === 'documents'} onClick={() => setTab('documents')}>Documents</Chip>
            <Chip selected={tab === 'messages'} onClick={() => setTab('messages')}>Messages</Chip>
            <Chip selected={tab === 'findings'} onClick={() => setTab('findings')}>
              Findings ({findings.length})
            </Chip>
            <Chip selected={tab === 'audit'} onClick={() => setTab('audit')}>Audit trail</Chip>
          </div>
          {tab === 'documents' && <DocumentPanel documents={run.documents} />}
          {tab === 'messages' && <MessagesPanel messages={run.messages} />}
          {tab === 'findings' && (
            <Card>
              <h3 className="font-bold text-ink-900">Findings</h3>
              {findings.length ? (
                <ul className="mt-3 space-y-3">
                  {findings.map(({ finding, stage }, index) => (
                    <li key={index} className="rounded-control border border-ink-200 bg-ink-50 p-3">
                      <p className="text-caption font-semibold text-ink-600">{stage}</p>
                      <p className="mt-1 text-small text-ink-900">{finding.message}</p>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-2 text-small text-ink-600">
                  No findings recorded. Every rule check passed cleanly.
                </p>
              )}
            </Card>
          )}
          {tab === 'audit' && (
            <Card>
              <h3 className="font-bold text-ink-900">Audit trail</h3>
              <ol className="mt-3 space-y-3">
                {auditEvents.map((event, index) => (
                  <li key={`${event.at}-${index}`} className="rounded-control border border-ink-200 bg-ink-50 p-3">
                    <time className="text-caption text-ink-600" dateTime={event.at}>
                      {event.at}
                    </time>
                    <p className="mt-1 font-semibold text-ink-900">
                      {event.label} · {event.status}
                    </p>
                    <p className="mt-1 text-small text-ink-700">{event.summary}</p>
                  </li>
                ))}
              </ol>
            </Card>
          )}
        </div>
      </div>
      <span className="sr-only" aria-live="polite">
        {run.stages.find((stage) => stage.status === 'running')?.label ?? 'Run status updated'}
      </span>
    </div>
  )
}
