import type { Run, Stage } from './types'

export type StreamHandlers = {
  snapshot: (run: Run) => void
  stageUpdate: (stage: Stage) => void
  runFinished: (run: Run) => void
  timeout: () => void
  error: () => void
}

export function openRunStream(runId: number, handlers: StreamHandlers) {
  const source = new EventSource(`/api/runs/${runId}/events`)
  source.addEventListener('snapshot', (event) => handlers.snapshot(JSON.parse((event as MessageEvent).data)))
  source.addEventListener('stage_update', (event) => handlers.stageUpdate(JSON.parse((event as MessageEvent).data)))
  source.addEventListener('run_finished', (event) => handlers.runFinished(JSON.parse((event as MessageEvent).data)))
  source.addEventListener('timeout', handlers.timeout)
  source.onerror = handlers.error
  return () => source.close()
}
