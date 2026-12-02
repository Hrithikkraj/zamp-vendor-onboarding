import { useEffect, useState } from 'react'
import { getScenarios, runScenario } from '../api/client'
import type { Scenario } from '../api/types'
import { navigate } from '../lib/route'
import Badge from '../ui/Badge'
import Button from '../ui/Button'
import Card from '../ui/Card'
import Chip from '../ui/Chip'
import EmptyState from '../ui/EmptyState'
import { Skeleton } from '../ui/Skeleton'

export default function ScenarioGallery() {
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [filter, setFilter] = useState<'All' | 'Approved' | 'Pending' | 'Rejected'>('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [running, setRunning] = useState<string | null>(null)

  async function load() {
    setLoading(true)
    setError('')
    try { setScenarios(await getScenarios()) } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not load scenarios') }
    finally { setLoading(false) }
  }
  useEffect(() => { load() }, [])

  async function run(key: string) {
    setRunning(key)
    try {
      const response = await runScenario(key)
      navigate(`#/run/${response.run_id}`)
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not start scenario') }
    finally { setRunning(null) }
  }

  if (loading) return <div className="grid gap-4 md:grid-cols-2">{Array.from({ length: 6 }, (_, i) => <Card key={i}><Skeleton className="h-28 w-full" /></Card>)}</div>
  if (error) return <EmptyState picture="error" title="Scenarios unavailable" text={error} role="alert" />
  const filtered = scenarios.filter((item) => filter === 'All' || item.expected_status === filter.toLowerCase())
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        {(['All', 'Approved', 'Pending', 'Rejected'] as const).map((item) => <Chip key={item} selected={filter === item} onClick={() => setFilter(item)}>{item}</Chip>)}
      </div>
      {(['Rule checks', 'Document reading'] as const).map((group) => {
        const items = filtered.filter((item) => group === 'Document reading' ? item.uses_files : !item.uses_files)
        return <section key={group} className="space-y-3">
          <h3 className="text-title-2 font-bold">{group}</h3>
          <div className="grid gap-4 md:grid-cols-2">
            {items.map((item) => (
              <Card key={item.key} variant="flat" className="flex min-h-44 flex-col">
                <Badge tone={item.expected_status === 'approved' ? 'success' : item.expected_status === 'rejected' ? 'danger' : 'warn'}>{item.expected_status}</Badge>
                <h4 className="mt-3 text-title-2 font-bold">{item.title}</h4>
                <p className="mt-2 flex-1 text-ink-600">{item.what}</p>
                <Button className="mt-4" isLoading={running === item.key} loadingText="Starting" onClick={() => run(item.key)}>Run</Button>
              </Card>
            ))}
          </div>
        </section>
      })}
    </div>
  )
}
