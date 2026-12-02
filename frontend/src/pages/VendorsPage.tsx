import { useCallback, useEffect, useState } from 'react'
import { getRunsPage } from '../api/client'
import type { RunListRow } from '../api/types'
import { relativeTime, statusFilterFor } from '../lib/dashboard'
import { formatDuration } from '../lib/labels'
import Badge from '../ui/Badge'
import Card from '../ui/Card'
import Button from '../ui/Button'
import EmptyState from '../ui/EmptyState'

const filters = [
  ['all', 'All'], ['approved', 'Approved'], ['waiting-vendor', 'Waiting on vendor'],
  ['internal-review', 'Internal review'], ['rejected', 'Rejected'], ['processing', 'Processing'],
] as const
type FilterKey = typeof filters[number][0]

function tone(status: RunListRow['status']) {
  if (status === 'approved') return 'success'
  if (status === 'rejected') return 'danger'
  if (status === 'processing') return 'brand'
  return 'warn'
}

function FindingCounts({ row }: { row: RunListRow }) {
  const counts = row.findings_by_severity || row.finding_counts || {}
  const entries = Object.entries(counts).filter(([, count]) => Number(count) > 0)
  return entries.length ? <span className="flex flex-wrap gap-1">{entries.map(([key, count]) => <span key={key} className="badge badge-neutral">{key}: {count}</span>)}</span> : <span className="text-ink-500">None</span>
}

function Submitted({ row }: { row: RunListRow }) {
  return <time dateTime={row.submitted_at || undefined} title={row.submitted_at || 'Submission time unavailable'}>{relativeTime(row.submitted_at)}</time>
}

export default function VendorsPage() {
  const [rows, setRows] = useState<RunListRow[]>([])
  const [total, setTotal] = useState(0)
  const [q, setQ] = useState('')
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState<FilterKey>('all')
  const [offset, setOffset] = useState(0)
  const [error, setError] = useState('')

  const load = useCallback(async (pageOffset: number) => {
    setError('')
    try {
      const value = await getRunsPage({ q: query, status: statusFilterFor(filter), offset: pageOffset, limit: 25 })
      setRows(value.rows)
      setTotal(value.total)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not load runs')
    }
  }, [filter, query])

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(offset) }, 300)
    return () => window.clearTimeout(timer)
  }, [filter, load, offset, query])

  if (error) return <EmptyState picture="error" title="History unavailable" text={error} role="alert" action={<Button onClick={() => void load(offset)}>Retry</Button>} />
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-3">
        <input aria-label="Search vendors by legal name" className="input max-w-sm" placeholder="Search vendor" value={q} onChange={(event) => { setQ(event.target.value); setQuery(event.target.value); setOffset(0) }} />
        {filters.map(([value, label]) => <button key={value} type="button" aria-pressed={filter === value} className={`chip ${filter === value ? 'chip-active' : ''}`} onClick={() => { setFilter(value); setOffset(0) }}>{label}</button>)}
      </div>
      {rows.length === 0 ? <EmptyState picture="search" title="No runs found" text="Change the filters or submit a vendor." /> : <>
        <div className="hidden overflow-x-auto rounded-card bg-white p-5 shadow-e2 md:block">
          <table className="w-full text-left text-small">
            <thead><tr className="border-b border-ink-200"><th scope="col" className="py-3">Vendor</th><th scope="col">Country</th><th scope="col">Outcome</th><th scope="col">Waiting on</th><th scope="col">Findings</th><th scope="col">Duration</th><th scope="col">Submitted</th></tr></thead>
            <tbody>{rows.map((row) => <tr key={row.run_id} className="border-b border-ink-100">
              <td className="py-3"><a className="link" href={`#/run/${row.run_id}`}>{row.legal_name || 'Unnamed vendor'}</a></td>
              <td>{row.country || '-'}</td><td><Badge tone={tone(row.status)}>{row.status}</Badge></td>
              <td>{row.pending_on || '-'}</td><td><FindingCounts row={row} /></td><td>{formatDuration(row.duration_ms)}</td><td><Submitted row={row} /></td>
            </tr>)}</tbody>
          </table>
        </div>
        <div className="space-y-3 md:hidden">{rows.map((row) => <Card key={row.run_id}>
          <div className="flex items-start justify-between gap-3"><a className="link font-bold" href={`#/run/${row.run_id}`}>{row.legal_name || 'Unnamed vendor'}</a><Badge tone={tone(row.status)}>{row.status}</Badge></div>
          <dl className="mt-3 grid grid-cols-2 gap-3 text-small"><div><dt className="text-ink-500">Country</dt><dd>{row.country || '-'}</dd></div><div><dt className="text-ink-500">Waiting on</dt><dd>{row.pending_on || '-'}</dd></div><div><dt className="text-ink-500">Duration</dt><dd>{formatDuration(row.duration_ms)}</dd></div><div><dt className="text-ink-500">Submitted</dt><dd><Submitted row={row} /></dd></div><div className="col-span-2"><dt className="text-ink-500">Findings</dt><dd className="mt-1"><FindingCounts row={row} /></dd></div></dl>
        </Card>)}</div>
      </>}
      <div className="flex items-center justify-between"><span className="text-small text-ink-500">{total} runs</span><div className="flex gap-2"><Button size="sm" variant="secondary" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - 25))}>Previous</Button><Button size="sm" variant="secondary" disabled={offset + 25 >= total} onClick={() => setOffset(offset + 25)}>Next</Button></div></div>
    </div>
  )
}
