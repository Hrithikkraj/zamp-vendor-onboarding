import { useCallback, useEffect, useState } from 'react'
import { getRuns, getStats, getTimeline, getStageAverages, getRegistrySummary } from '../api/client'
import type { StatsResponse, TimelineEntry, StageAverage, RunListRow, RegistrySummary } from '../api/types'
import { navigate } from '../lib/route'
import { formatDuration, SEVERITY_LABELS, STATUS_LABELS } from '../lib/labels'
import { barPercent, relativeTime } from '../lib/dashboard'
import { DASHBOARD_HELP, SEVERITY_HELP } from '../lib/helpText'
import Card from '../ui/Card'
import Button from '../ui/Button'
import Badge from '../ui/Badge'
import EmptyState from '../ui/EmptyState'
import InfoTip from '../ui/InfoTip'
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
        getStats(),
        getTimeline(14),
        getStageAverages(),
        getRuns(100),
        getRegistrySummary(),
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

  useEffect(() => {
    void load()
  }, [load])
  useEffect(() => {
    if (!hasProcessing) return
    const timer = window.setInterval(() => {
      void load()
    }, 5000)
    return () => window.clearInterval(timer)
  }, [hasProcessing, load])
  useEffect(() => {
    const onFocus = () => {
      void load()
    }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [load])

  if (error) {
    return (
      <EmptyState
        picture="offline"
        title="Backend not reachable"
        text={`Could not load dashboard metrics (${error}). Start the backend with start.bat, then click Retry.`}
        role="alert"
        action={<Button onClick={() => void load()}>Retry</Button>}
      />
    )
  }

  if (!stats) {
    return (
      <div className="space-y-4">
        <p role="status" className="text-small font-semibold text-ink-700">
          Loading dashboard metrics and recent vendor runs…
        </p>
        <div className="grid gap-4 md:grid-cols-3" aria-label="Loading dashboard">
          {Array.from({ length: 6 }, (_, i) => (
            <Card key={i}>
              <Skeleton className="h-20 w-full" />
            </Card>
          ))}
        </div>
      </div>
    )
  }

  if (stats.total === 0) {
    return (
      <EmptyState
        picture="box"
        title="No onboarding runs yet"
        text="Run a pre-built demo scenario (start with Happy vendor) or submit a vendor to populate dashboard metrics."
        action={
          <>
            <Button onClick={() => navigate('#/new')}>Run a demo scenario</Button>
          </>
        }
      />
    )
  }

  const maxTimeline = Math.max(1, ...timeline.map((entry) => entry.approved + entry.pending + entry.rejected))
  const maxFinding = Math.max(1, ...stats.top_finding_codes.map((item) => item.count))
  const maxStage = Math.max(1, ...stages.map((item) => item.avg_ms))

  const kpiCards = [
    { ...DASHBOARD_HELP.kpis.total, value: stats.total },
    { ...DASHBOARD_HELP.kpis.approvalRate, value: `${Math.round(stats.approval_rate * 100)}%` },
    { ...DASHBOARD_HELP.kpis.waitingVendor, value: stats.pending_vendor },
    { ...DASHBOARD_HELP.kpis.internalReview, value: stats.pending_internal },
    { ...DASHBOARD_HELP.kpis.rejected, value: stats.rejected },
    { ...DASHBOARD_HELP.kpis.avgDuration, value: formatDuration(stats.avg_duration_ms) },
  ]

  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {kpiCards.map((kpi) => (
          <Card key={kpi.title}>
            <div className="flex items-center justify-between gap-2">
              <p className="text-small font-semibold text-ink-600">{kpi.title}</p>
              <InfoTip title={kpi.title} body={kpi.description} />
            </div>
            <p className="mt-2 text-title-1 font-bold text-ink-900">{kpi.value}</p>
          </Card>
        ))}
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-title-2 font-bold text-ink-900">{DASHBOARD_HELP.charts.outcomes.title}</h3>
            <InfoTip title={DASHBOARD_HELP.charts.outcomes.title} body={DASHBOARD_HELP.charts.outcomes.description} />
          </div>
          <div className="mt-2 flex flex-wrap gap-3 text-caption text-ink-700">
            <span className="inline-flex items-center gap-1.5">
              <span className="size-2.5 rounded-full bg-success-500" /> Approved
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="size-2.5 rounded-full bg-warn-500" /> Pending
            </span>
            <span className="inline-flex items-center gap-1.5">
              <span className="size-2.5 rounded-full bg-danger-500" /> Rejected
            </span>
          </div>
          <div className="mt-4 flex h-48 items-end gap-1" role="img" aria-label="Daily approved, pending, and rejected runs for the last 14 days">
            {timeline.map((entry) => (
              <div
                key={entry.date}
                className="flex h-full min-w-0 flex-1 flex-col items-center justify-end"
                title={`${entry.date}: ${entry.approved} approved, ${entry.pending} pending, ${entry.rejected} rejected`}
              >
                <div className="flex h-full w-full flex-col justify-end overflow-hidden rounded-t bg-ink-100">
                  <span style={{ height: `${barPercent(entry.rejected, maxTimeline)}%` }} className="block bg-danger-500" />
                  <span style={{ height: `${barPercent(entry.pending, maxTimeline)}%` }} className="block bg-warn-500" />
                  <span style={{ height: `${barPercent(entry.approved, maxTimeline)}%` }} className="block bg-success-500" />
                </div>
                <span className="mt-1 text-[10px] font-medium text-ink-600">{entry.date.slice(5)}</span>
              </div>
            ))}
          </div>
          <table className="sr-only">
            <caption>Daily outcomes for the last 14 days</caption>
            <thead>
              <tr>
                <th>Date</th>
                <th>Approved</th>
                <th>Pending</th>
                <th>Rejected</th>
              </tr>
            </thead>
            <tbody>
              {timeline.map((entry) => (
                <tr key={entry.date}>
                  <td>{entry.date}</td>
                  <td>{entry.approved}</td>
                  <td>{entry.pending}</td>
                  <td>{entry.rejected}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        <Card>
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-title-2 font-bold text-ink-900">{DASHBOARD_HELP.charts.topReasons.title}</h3>
            <InfoTip title={DASHBOARD_HELP.charts.topReasons.title} body={DASHBOARD_HELP.charts.topReasons.description} />
          </div>
          {stats.top_finding_codes.length === 0 ? (
            <p className="mt-4 text-small text-ink-600">No findings yet — all completed runs passed cleanly.</p>
          ) : (
            <div className="mt-4 space-y-3">
              {stats.top_finding_codes.map((item) => {
                const sevLook = SEVERITY_LABELS[item.severity]
                const sevHelp = SEVERITY_HELP[item.severity]
                return (
                  <div key={item.code}>
                    <div className="mb-1 flex items-center justify-between gap-3 text-small">
                      <span className="font-medium text-ink-900">{item.title}</span>
                      <span className="flex shrink-0 items-center gap-1.5">
                        <Badge tone={sevLook.tone} icon={false}>
                          {sevLook.label}
                        </Badge>
                        <InfoTip title={sevHelp.label} body={sevHelp.summary} />
                        <Badge tone="neutral" icon={false}>
                          {item.count}
                        </Badge>
                      </span>
                    </div>
                    <div className="h-3 rounded-full bg-ink-100">
                      <div className="h-3 rounded-full bg-brand-600" style={{ width: `${barPercent(item.count, maxFinding)}%` }} />
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </Card>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-title-2 font-bold text-ink-900">{DASHBOARD_HELP.charts.stageTiming.title}</h3>
            <InfoTip title={DASHBOARD_HELP.charts.stageTiming.title} body={DASHBOARD_HELP.charts.stageTiming.description} />
          </div>
          <div className="mt-4 space-y-3">
            {stages.map((item) => (
              <div key={item.stage_key}>
                <div className="mb-1 flex justify-between gap-3 text-small">
                  <span className="font-medium text-ink-900">{item.label}</span>
                  <span className="font-semibold text-ink-800">
                    {formatDuration(item.avg_ms)}{' '}
                    <span className="text-caption font-normal text-ink-600">({item.runs} runs)</span>
                  </span>
                </div>
                <div className="h-3 rounded-full bg-ink-100">
                  <div className="h-3 rounded-full bg-brand-500" style={{ width: `${barPercent(item.avg_ms, maxStage)}%` }} />
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between">
            <h3 className="text-title-2 font-bold text-ink-900">Recent runs</h3>
            <button type="button" className="link" onClick={() => navigate('#/vendors')}>
              View all
            </button>
          </div>
          <div className="mt-3 divide-y divide-ink-200">
            {runs.map((run) => {
              const statusLabel =
                run.status === 'pending' && run.pending_on === 'vendor'
                  ? 'Pending: vendor'
                  : run.status === 'pending' && run.pending_on === 'internal'
                    ? 'Pending: review'
                    : STATUS_LABELS[run.status]?.label ?? run.status
              return (
                <button
                  key={run.run_id}
                  type="button"
                  onClick={() => navigate(`#/run/${run.run_id}`)}
                  className="flex w-full items-center justify-between gap-3 rounded px-2 py-3 text-left hover:bg-ink-50"
                >
                  <span>
                    <strong className="text-ink-900">{run.legal_name || 'Unnamed vendor'}</strong>
                    <span className="block text-caption text-ink-600">
                      {relativeTime(run.submitted_at)} · {formatDuration(run.duration_ms)}
                    </span>
                  </span>
                  <Badge tone={outcomeTone(run.status)}>{statusLabel}</Badge>
                </button>
              )
            })}
          </div>
        </Card>
      </div>

      {registry && (
        <Card>
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-title-2 font-bold text-ink-900">{DASHBOARD_HELP.charts.referenceData.title}</h3>
            <InfoTip title={DASHBOARD_HELP.charts.referenceData.title} body={DASHBOARD_HELP.charts.referenceData.description} />
          </div>
          <dl className="mt-3 grid grid-cols-2 gap-3 text-small sm:grid-cols-4">
            <div className="rounded-control border border-ink-200 bg-ink-50 p-3">
              <dt className="text-ink-600">Tax registry</dt>
              <dd className="mt-1 text-title-2 font-bold text-ink-900">{registry.tax_registry}</dd>
            </div>
            <div className="rounded-control border border-ink-200 bg-ink-50 p-3">
              <dt className="text-ink-600">Existing vendors</dt>
              <dd className="mt-1 text-title-2 font-bold text-ink-900">{registry.existing_vendors}</dd>
            </div>
            <div className="rounded-control border border-ink-200 bg-ink-50 p-3">
              <dt className="text-ink-600">Sanctions list</dt>
              <dd className="mt-1 text-title-2 font-bold text-ink-900">{registry.sanctions_list}</dd>
            </div>
            <div className="rounded-control border border-ink-200 bg-ink-50 p-3">
              <dt className="text-ink-600">Bank directory</dt>
              <dd className="mt-1 text-title-2 font-bold text-ink-900">{registry.bank_directory}</dd>
            </div>
          </dl>
        </Card>
      )}
    </div>
  )
}
