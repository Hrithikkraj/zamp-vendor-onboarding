import type { Run, Stage } from '../api/types'

const STAGE_ORDER = [
  'intake', 'completeness', 'document_read', 'format_check', 'registry_lookup',
  'cross_check', 'risk_screen', 'decision', 'communication',
]

function orderStages(stages: Stage[]) {
  const known = new Set(STAGE_ORDER)
  const byKey = new Map(stages.filter((stage) => known.has(stage.key)).map((stage) => [stage.key, stage]))
  return STAGE_ORDER.map((key) => byKey.get(key)).filter((stage): stage is Stage => Boolean(stage))
}

export function applySnapshot(_run: Run | null, snapshot: Run): Run {
  return { ...snapshot, stages: orderStages(snapshot.stages) }
}

export function applyStageUpdate(run: Run | null, update: Stage): Run | null {
  if (!run || !STAGE_ORDER.includes(update.key)) return run
  return {
    ...run,
    stages: orderStages(run.stages.map((stage) => stage.key === update.key ? { ...stage, ...update } : stage)),
  }
}

export function applyRunFinished(run: Run | null, finished: Run): Run | null {
  if (!run) return { ...finished, stages: orderStages(finished.stages) }
  return {
    ...run,
    ...finished,
    stages: orderStages(finished.stages),
  }
}
