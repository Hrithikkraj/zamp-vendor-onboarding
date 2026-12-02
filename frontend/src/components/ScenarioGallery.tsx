import { useEffect, useState } from 'react'
import { Play, Sparkles } from 'lucide-react'
import { getScenarios, runScenario } from '../api/client'
import type { Scenario } from '../api/types'
import { navigate } from '../lib/route'
import { STATUS_LABELS } from '../lib/labels'
import { RECOMMENDED_DEMO_KEYS, SCENARIO_INSIGHTS, STATUS_HELP } from '../lib/helpText'
import Badge from '../ui/Badge'
import Button from '../ui/Button'
import Card from '../ui/Card'
import Chip from '../ui/Chip'
import EmptyState from '../ui/EmptyState'
import InfoTip from '../ui/InfoTip'
import { Skeleton } from '../ui/Skeleton'

export default function ScenarioGallery() {
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [filter, setFilter] = useState<'All' | 'Approved' | 'Pending' | 'Rejected'>('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [running, setRunning] = useState<string | null>(null)
  const [highlighted, setHighlighted] = useState<string | null>(null)

  async function load() {
    setLoading(true)
    setError('')
    try {
      setScenarios(await getScenarios())
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not load scenarios')
    } finally {
      setLoading(false)
    }
  }
  useEffect(() => {
    void load()
  }, [])

  async function run(key: string) {
    setRunning(key)
    setError('')
    try {
      const response = await runScenario(key)
      navigate(`#/run/${response.run_id}`)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not start scenario')
    } finally {
      setRunning(null)
    }
  }

  function jumpToScenario(key: string) {
    setFilter('All')
    setHighlighted(key)
    window.setTimeout(() => {
      document.getElementById(`scenario-${key}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }, 50)
  }

  if (loading) {
    return (
      <div className="space-y-4">
        <p role="status" className="text-small font-semibold text-ink-700">
          Loading pre-built demo scenarios…
        </p>
        <div className="grid gap-4 md:grid-cols-2">
          {Array.from({ length: 6 }, (_, i) => (
            <Card key={i}>
              <Skeleton className="h-28 w-full" />
            </Card>
          ))}
        </div>
      </div>
    )
  }

  if (error && scenarios.length === 0) {
    return (
      <EmptyState
        picture="offline"
        title="Backend not reachable"
        text={`Could not load demo scenarios (${error}). Start the backend with start.bat, then click Retry.`}
        role="alert"
        action={<Button onClick={() => void load()}>Retry</Button>}
      />
    )
  }

  const recommended = RECOMMENDED_DEMO_KEYS.map((key) => scenarios.find((s) => s.key === key)).filter(
    (s): s is Scenario => Boolean(s),
  )

  const filtered = scenarios.filter((item) => filter === 'All' || item.expected_status === filter.toLowerCase())

  return (
    <div className="space-y-6">
      <div className="rounded-card border border-ink-200 bg-white p-5 shadow-e1">
        <h3 className="text-title-1 font-bold text-ink-900">Try a demo scenario</h3>
        <p className="mt-1 text-small text-ink-700">
          Each one is a pre-built vendor submission designed to show a specific case. Click <strong>Run</strong> to watch all 9 verification stages live.
        </p>

        {recommended.length > 0 && (
          <div className="mt-4 rounded-control border border-brand-200 bg-brand-50/70 p-3.5">
            <p className="flex items-center gap-1.5 text-caption font-bold uppercase tracking-wide text-brand-800">
              <Sparkles size={14} aria-hidden="true" />
              Recommended demo order (happy path first, then edge cases)
            </p>
            <div className="mt-2.5 flex flex-wrap items-center gap-2">
              {recommended.map((item, idx) => (
                <button
                  key={item.key}
                  type="button"
                  onClick={() => jumpToScenario(item.key)}
                  className="inline-flex items-center gap-1.5 rounded-full border border-brand-200 bg-white px-3 py-1.5 text-caption font-semibold text-ink-900 shadow-e1 hover:border-brand-400 hover:bg-brand-50"
                >
                  <span className="inline-flex size-5 items-center justify-center rounded-full bg-brand-600 text-[11px] font-bold text-white">
                    {idx + 1}
                  </span>
                  <span>{item.title}</span>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="notice-error" role="alert">
          Could not start scenario: {error}. Make sure the backend is running (`start.bat`) and try again.
        </div>
      )}

      <div className="flex flex-wrap items-center gap-2">
        <span className="mr-1 text-small font-semibold text-ink-700">Filter by outcome:</span>
        {(['All', 'Approved', 'Pending', 'Rejected'] as const).map((item) => (
          <Chip key={item} selected={filter === item} onClick={() => setFilter(item)}>
            {item}
          </Chip>
        ))}
      </div>

      {(['Rule checks', 'Document reading'] as const).map((group) => {
        const items = filtered.filter((item) => (group === 'Document reading' ? item.uses_files : !item.uses_files))
        if (items.length === 0) return null
        return (
          <section key={group} className="space-y-3">
            <div>
              <h3 className="text-title-2 font-bold text-ink-900">{group}</h3>
              <p className="text-small text-ink-600">
                {group === 'Rule checks'
                  ? 'Instant JSON submissions testing tax formats, registries, cross-checks, and sanctions rules.'
                  : 'Real synthetic PDFs and scanned images testing text extraction, OCR rotation recovery, and mismatch detection.'}
              </p>
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              {items.map((item) => {
                const statusMeta = STATUS_LABELS[item.expected_status]
                const statusHelp = STATUS_HELP[item.expected_status]
                const insight = SCENARIO_INSIGHTS[item.key]
                const isStartHere = item.key === 'happy'
                const isHighlighted = highlighted === item.key

                return (
                  <Card
                    key={item.key}
                    id={`scenario-${item.key}`}
                    variant="flat"
                    interactive
                    className={`flex min-h-48 flex-col ${
                      isStartHere
                        ? 'border-brand-400 ring-2 ring-brand-100'
                        : isHighlighted
                          ? 'border-brand-500 ring-2 ring-brand-200'
                          : ''
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="inline-flex items-center gap-1.5">
                        <Badge tone={statusMeta.tone}>Expected: {statusMeta.label}</Badge>
                        <InfoTip title={statusHelp.label} body={statusHelp.description} />
                      </span>
                      {isStartHere && (
                        <Badge tone="brand" icon={<Sparkles size={13} aria-hidden="true" />}>
                          Start here
                        </Badge>
                      )}
                    </div>

                    <h4 className="mt-3 text-title-2 font-bold text-ink-900">{item.title}</h4>
                    <p className="mt-1.5 text-small text-ink-800">
                      {insight?.special ?? item.what}
                    </p>
                    <p className="mt-2 flex-1 rounded-control border border-ink-200 bg-ink-50 px-3 py-2 text-caption font-semibold text-ink-700">
                      <span className="text-ink-900">Where it triggers:</span>{' '}
                      {insight?.caughtAt ?? item.what}
                    </p>

                    <Button
                      className="mt-4"
                      variant={isStartHere ? 'primary' : 'secondary'}
                      icon={<Play size={15} aria-hidden="true" />}
                      isLoading={running === item.key}
                      loadingText="Starting run…"
                      onClick={() => run(item.key)}
                    >
                      Run scenario
                    </Button>
                  </Card>
                )
              })}
            </div>
          </section>
        )
      })}
    </div>
  )
}
