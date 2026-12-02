import { useCallback, useEffect, useState } from 'react'
import { getRuns, getStats, getTimeline, getStageAverages, getRegistrySummary } from '../api/client'
import type { StatsResponse, TimelineEntry, StageAverage, RunListRow, RegistrySummary } from '../api/types'
import { navigate } from '../lib/route'
import { formatDuration } from '../lib/labels'
import { barPercent, relativeTime } from '../lib/dashboard'
import Card from '../ui/Card'
import Button from '../ui/Button'
import Badge from '../ui/Badge'
import EmptyState from '../ui/EmptyState'
import { Skeleton } from '../ui/Skeleton'

function outcomeTone(status: RunListRow['status']) {
  if (status === 'approved') return 'success'
  if (status === 'rejected') return 'danger'
  if (status === 'processing') return 'brand'
  return 'warn'
}

export default function DashboardPage() {
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [timeline, setTimeline] = useState<TimelineEntry[]>([])
  const [stages, setStages] = useState<StageAverage[]>([])
  const [runs, setRuns] = useState<RunListRow[]>([])
  const [registry, setRegistry] = useState<RegistrySummary | null>(null)
  const [hasProcessing, setHasProcessing] = useState(false)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setError('')
    try {
      const [statsValue, timelineValue, stagesValue, runsValue, registryValue] = await Promise.all([
        getStats(), getTimeline(14), getStageAverages(), getRuns(100), getRegistrySummary(),
      ])
      setStats(statsValue)
      setTimeline(timelineValue)
      setStages(stagesValue)
      setRuns(runsValue.slice(0, 8))
      setHasProcessing(runsValue.some((run) => run.status === 'processing'))
      setRegistry(registryValue)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not load dashboard')
    }
  }, [])

  useEffect(() => { void load() }, [load])
  useEffect(() => {
    if (!hasProcessing) return
    const timer = window.setInterval(() => { void load() }, 5000)
    return () => window.clearInterval(timer)
  }, [hasProcessing, load])
  useEffect(() => {
    const onFocus = () => { void load() }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [load])

  if (error) return <EmptyState picture="error" title="Dashboard unavailable" text={error} role="alert" action={<Button onClick={() => void load()}>Retry</Button>} />
  if (!stats) return <div className="grid gap-4 md:grid-cols-3" aria-label="Loading dashboard">{Array.from({ length: 6 }, (_, i) => <Card key={i}><Skeleton className="h-20 w-full" /></Card>)}</div>
  if (stats.total === 0) return <EmptyState picture="box" title="No runs yet" text="Start a demo or submit a vendor to see dashboard history." action={<Button onClick={() => navigate('#/new')}>Run a demo scenario</Button>} />

  const maxTimeline = Math.max(1, ...timeline.map((entry) => entry.approved + entry.pending + entry.rejected))
  const maxFinding = Math.max(1, ...stats.top_finding_codes.map((item) => item.count))
  const maxStage = Math.max(1, ...stages.map((item) => item.avg_ms))
  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <Card><p className="text-caption text-ink-500">Total runs</p><p className="mt-2 text-title-1 font-bold">{stats.total}</p></Card>
        <Card><p className="text-caption text-ink-500">Approval rate</p><p className="mt-2 text-title-1 font-bold">{Math.round(stats.approval_rate * 100)}%</p></Card>
        <Card><p className="text-caption text-ink-500">Waiting on vendor</p><p className="mt-2 text-title-1 font-bold">{stats.pending_vendor}</p></Card>
        <Card><p className="text-caption text-ink-500">Internal review</p><p className="mt-2 text-title-1 font-bold">{stats.pending_internal}</p></Card>
        <Card><p className="text-caption text-ink-500">Rejected</p><p className="mt-2 text-title-1 font-bold">{stats.rejected}</p></Card>
        <Card><p className="text-caption text-ink-500">Average processing time</p><p className="mt-2 text-title-1 font-bold">{formatDuration(stats.avg_duration_ms)}</p></Card>
      </div>
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <h3 className="text-title-2 font-bold">Outcomes, last 14 days</h3>
          <div className="mt-4 flex h-48 items-end gap-1" role="img" aria-label="Daily approved, pending, and rejected runs for the last 14 days">
            {timeline.map((entry) => <div key={entry.date} className="flex h-full min-w-0 flex-1 flex-col items-center justify-end" title={`${entry.date}: ${entry.approved} approved, ${entry.pending} pending, ${entry.rejected} rejected`}>
              <div className="flex h-full w-full flex-col justify-end overflow-hidden rounded-t bg-ink-100">
                <span style={{ height: `${barPercent(entry.rejected, maxTimeline)}%` }} className="block bg-danger-500" />
                <span style={{ height: `${barPercent(entry.pending, maxTimeline)}%` }} className="block bg-warn-500" />
                <span style={{ height: `${barPercent(entry.approved, maxTimeline)}%` }} className="block bg-success-500" />
              </div>
              <span className="mt-1 text-[10px] text-ink-500">{entry.date.slice(5)}</span>
            </div>)}
          </div>
          <table className="sr-only"><caption>Daily outcomes for the last 14 days</caption><thead><tr><th>Date</th><th>Approved</th><th>Pending</th><th>Rejected</th></tr></thead><tbody>{timeline.map((entry) => <tr key={entry.date}><td>{entry.date}</td><td>{entry.approved}</td><td>{entry.pending}</td><td>{entry.rejected}</td></tr>)}</tbody></table>
        </Card>
        <Card>
          <h3 className="text-title-2 font-bold">Top reasons not approved</h3>
          <div className="mt-4 space-y-3">{stats.top_finding_codes.map((item) => <div key={item.code}>
            <div className="mb-1 flex items-center justify-between gap-3 text-small"><span>{item.title}</span><span className="flex items-center gap-2"><Badge tone={item.severity === 'block' ? 'danger' : item.severity === 'fix' ? 'warn' : 'info'} icon={false}>{item.severity}</Badge><Badge tone="neutral" icon={false}>{item.count}</Badge></span></div>
            <div className="h-3 rounded-full bg-ink-100"><div className="h-3 rounded-full bg-brand-600" style={{ width: `${barPercent(item.count, maxFinding)}%` }} /></div>
          </div>)}</div>
        </Card>
      </div>
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <h3 className="text-title-2 font-bold">Where the time goes</h3>
          <div className="mt-4 space-y-3">{stages.map((item) => <div key={item.stage_key}>
            <div className="mb-1 flex justify-between gap-3 text-small"><span>{item.label}</span><span>{formatDuration(item.avg_ms)} <span className="text-caption text-ink-500">({item.runs} runs)</span></span></div>
            <div className="h-3 rounded-full bg-ink-100"><div className="h-3 rounded-full bg-brand-500" style={{ width: `${barPercent(item.avg_ms, maxStage)}%` }} /></div>
          </div>)}</div>
        </Card>
        <Card>
          <div className="flex items-center justify-between"><h3 className="text-title-2 font-bold">Recent runs</h3><button className="link" onClick={() => navigate('#/vendors')}>View all</button></div>
          <div className="mt-3 divide-y divide-ink-200">{runs.map((run) => <button key={run.run_id} type="button" onClick={() => navigate(`#/run/${run.run_id}`)} className="flex w-full items-center justify-between gap-3 py-3 text-left">
            <span><strong>{run.legal_name || 'Unnamed vendor'}</strong><span className="block text-caption text-ink-500">{relativeTime(run.submitted_at)} · {formatDuration(run.duration_ms)}</span></span><Badge tone={outcomeTone(run.status)}>{run.status}</Badge>
          </button>)}</div>
        </Card>
      </div>
      {registry && <Card><h3 className="font-bold">Reference data</h3><dl className="mt-3 grid grid-cols-2 gap-3 text-small sm:grid-cols-4"><div><dt className="text-ink-500">Tax registry</dt><dd className="font-semibold">{registry.tax_registry}</dd></div><div><dt className="text-ink-500">Existing vendors</dt><dd className="font-semibold">{registry.existing_vendors}</dd></div><div><dt className="text-ink-500">Sanctions list</dt><dd className="font-semibold">{registry.sanctions_list}</dd></div><div><dt className="text-ink-500">Bank directory</dt><dd className="font-semibold">{registry.bank_directory}</dd></div></dl></Card>}
    </div>
  )
}
