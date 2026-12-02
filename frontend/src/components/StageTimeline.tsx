import type { Stage } from '../api/types'
import Card from '../ui/Card'
import StageRow from './StageRow'

export default function StageTimeline({ stages }: { stages: Stage[] }) {
  return (
    <Card>
      <h2 className="text-title-2 font-bold">Process stages</h2>
      <ul className="mt-3">
        {stages.map((stage) => <StageRow key={stage.key} stage={stage} forceOpen={stage.status === 'running' || stage.findings.length > 0} />)}
      </ul>
    </Card>
  )
}
