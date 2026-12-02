import { useCallback, useEffect, useState } from 'react'
import { getRunsPage } from '../api/client'
import type { RunListRow, Severity } from '../api/types'
import { relativeTime, statusFilterFor } from '../lib/dashboard'
import { formatDuration, SEVERITY_LABELS, STATUS_LABELS } from '../lib/labels'
import { navigate } from '../lib/route'
import { SEVERITY_HELP } from '../lib/helpText'
import Badge from '../ui/Badge'
import Card from '../ui/Card'
import Button from '../ui/Button'
import EmptyState from '../ui/EmptyState'
import InfoTip from '../ui/InfoTip'

const filters = [
  ['all', 'All'],
  ['approved', 'Approved'],
  ['waiting-vendor', 'Waiting on vendor'],
  ['internal-review', 'Internal review'],
  ['rejected', 'Rejected'],
  ['processing', 'Processing'],
] as const
type FilterKey = (typeof filters)[number][0]

function tone(status: RunListRow['status']) {
  if (status === 'approved') return 'success'
  if (status === 'rejected') return 'danger'
  if (status === 'processing') return 'brand'
  return 'warn'
}

function formatOutcome(row: RunListRow) {
  if (row.status === 'pending' && row.pending_on === 'vendor') return 'Pending: waiting on vendor'
  if (row.status === 'pending' && row.pending_on === 'internal') return 'Pending: internal review'
  return STATUS_LABELS[row.status]?.label ?? row.status
}

function FindingCounts({ row }: { row: RunListRow }) {
  const counts = row.findings_by_severity || row.finding_counts || {}
  const entries = Object.entries(counts).filter(([, count]) => Number(count) > 0) as [Severity, number][]
  if (!entries.length) return <span className="text-ink-600">None</span>
  return (
    <span className="flex flex-wrap items-center gap-1.5">
      {entries.map(([key, count]) => {
        const meta = SEVERITY_LABELS[key]
        const help = SEVERITY_HELP[key]
        return (
          <span key={key} className="inline-flex items-center gap-1">
            <Badge tone={meta?.tone ?? 'neutral'} icon={false}>
              {meta?.label ?? key}: {count}
            </Badge>
            {help && <InfoTip title={help.label} body={help.summary} />}
          </span>
        )
      })}
    </span>
  )
}

function Submitted({ row }: { row: RunListRow }) {
  return (
    <time dateTime={row.submitted_at || undefined} title={row.submitted_at || 'Submission time unavailable'}>
      {relativeTime(row.submitted_at)}
    </time>
  )
}

export default function VendorsPage() {
  const [rows, setRows] = useState<RunListRow[]>([])
  const [total, setTotal] = useState(0)
  const [q, setQ] = useState('')
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState<FilterKey>('all')
  const [offset, setOffset] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(
    async (pageOffset: number) => {
      setLoading(true)
      setError('')
      try {
        const value = await getRunsPage({ q: query, status: statusFilterFor(filter), offset: pageOffset, limit: 25 })
        setRows(value.rows)
        setTotal(value.total)
      } catch (cause) {
        setError(cause instanceof Error ? cause.message : 'Could not load runs')
      } finally {
        setLoading(false)
      }
    },
    [filter, query],
  )

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void load(offset)
    }, 300)
    return () => window.clearTimeout(timer)
  }, [filter, load, offset, query])

  if (error) {
    return (
      <EmptyState
        picture="offline"
        title="Backend not reachable"
        text={`Could not load vendor history (${error}). Start the backend with start.bat, then click Retry.`}
        role="alert"
        action={<Button onClick={() => void load(offset)}>Retry</Button>}
      />
    )
  }

  const hasFilters = Boolean(query.trim()) || filter !== 'all'

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-3">
        <input
          aria-label="Search vendors by legal name"
          className="input max-w-sm"
          placeholder="Search vendor by legal name…"
          value={q}
          onChange={(event) => {
            setQ(event.target.value)
            setQuery(event.target.value)
            setOffset(0)
          }}
        />
        {filters.map(([value, label]) => (
          <button
            key={value}
            type="button"
            aria-pressed={filter === value}
            className={`chip ${filter === value ? 'chip-active' : ''}`}
            onClick={() => {
              setFilter(value)
              setOffset(0)
            }}
          >
            {label}
          </button>
        ))}
      </div>

      {loading && rows.length === 0 ? (
        <Card>
          <p role="status" className="text-small font-semibold text-ink-700">
            Loading vendor submission history…
          </p>
        </Card>
      ) : rows.length === 0 ? (
        hasFilters ? (
          <EmptyState
            picture="search"
            title="No matching vendors"
            text="No runs match your current search or outcome filter. Clear the filters to see all submissions."
            action={
              <Button
                variant="secondary"
                onClick={() => {
                  setQ('')
                  setQuery('')
                  setFilter('all')
                  setOffset(0)
                }}
              >
                Clear filters
              </Button>
            }
          />
        ) : (
          <EmptyState
            picture="box"
            title="No vendor submissions yet"
            text="Run a pre-built demo scenario or submit a vendor to see onboarding history and audit trails here."
            action={<Button onClick={() => navigate('#/new')}>Run a demo scenario</Button>}
          />
        )
      ) : (
        <>
          <div className="hidden overflow-x-auto rounded-card border border-ink-200 bg-white p-5 shadow-e2 md:block">
            <table className="w-full text-left text-small">
              <thead>
                <tr className="border-b border-ink-200 text-ink-800">
                  <th scope="col" className="py-3">Vendor</th>
                  <th scope="col">Country</th>
                  <th scope="col">Outcome</th>
                  <th scope="col">Waiting on</th>
                  <th scope="col">Findings</th>
                  <th scope="col">Duration</th>
                  <th scope="col">Submitted</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={row.run_id} className="border-b border-ink-100 hover:bg-ink-50/70">
                    <td className="py-3">
                      <a className="link" href={`#/run/${row.run_id}`}>
                        {row.legal_name || 'Unnamed vendor'}
                      </a>
                    </td>
                    <td className="text-ink-800">{row.country || '-'}</td>
                    <td>
                      <Badge tone={tone(row.status)}>{formatOutcome(row)}</Badge>
                    </td>
                    <td className="text-ink-700 capitalize">{row.pending_on || '-'}</td>
                    <td>
                      <FindingCounts row={row} />
                    </td>
                    <td className="text-ink-700">{formatDuration(row.duration_ms)}</td>
                    <td className="text-ink-700">
                      <Submitted row={row} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="space-y-3 md:hidden">
            {rows.map((row) => (
              <Card key={row.run_id}>
                <div className="flex items-start justify-between gap-3">
                  <a className="link font-bold" href={`#/run/${row.run_id}`}>
                    {row.legal_name || 'Unnamed vendor'}
                  </a>
                  <Badge tone={tone(row.status)}>{formatOutcome(row)}</Badge>
                </div>
                <dl className="mt-3 grid grid-cols-2 gap-3 text-small">
                  <div>
                    <dt className="text-ink-600">Country</dt>
                    <dd className="font-medium text-ink-900">{row.country || '-'}</dd>
                  </div>
                  <div>
                    <dt className="text-ink-600">Waiting on</dt>
                    <dd className="font-medium text-ink-900 capitalize">{row.pending_on || '-'}</dd>
                  </div>
                  <div>
                    <dt className="text-ink-600">Duration</dt>
                    <dd className="font-medium text-ink-900">{formatDuration(row.duration_ms)}</dd>
                  </div>
                  <div>
                    <dt className="text-ink-600">Submitted</dt>
                    <dd className="font-medium text-ink-900">
                      <Submitted row={row} />
                    </dd>
                  </div>
                  <div className="col-span-2">
                    <dt className="text-ink-600">Findings</dt>
                    <dd className="mt-1">
                      <FindingCounts row={row} />
                    </dd>
                  </div>
                </dl>
              </Card>
            ))}
          </div>
        </>
      )}

      <div className="flex items-center justify-between">
        <span className="text-small font-medium text-ink-700">{total} runs</span>
        <div className="flex gap-2">
          <Button
            size="sm"
            variant="secondary"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - 25))}
          >
            Previous
          </Button>
          <Button
            size="sm"
            variant="secondary"
            disabled={offset + 25 >= total}
            onClick={() => setOffset(offset + 25)}
          >
            Next
          </Button>
        </div>
      </div>
    </div>
  )
}
