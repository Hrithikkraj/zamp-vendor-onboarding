import { describe, expect, it } from 'vitest'
import type { Run, Stage } from '../api/types'
import { applySnapshot, applyStageUpdate, applyRunFinished } from './runReducer'

const stage = (key: string, status: Stage['status'] = 'pending'): Stage => ({
  key, label: key, status, started_at: null, finished_at: null, checks: [], findings: [], error: null,
})
const snapshot: Run = {
  run_id: 1, submission_id: 1, vendor: { legal_name: 'Test', country: 'IN' },
  status: 'running', started_at: null, finished_at: null, duration_ms: 0,
  stages: ['intake', 'completeness', 'document_read', 'format_check', 'registry_lookup', 'cross_check', 'risk_screen', 'decision', 'communication'].map((key) => stage(key)),
  decision: null, messages: [], documents: [],
}

describe('runReducer', () => {
  it('merges snapshots and stage updates in pipeline order', () => {
    let run = applySnapshot(null, snapshot)
    run.stages.forEach((item) => { run = applyStageUpdate(run, { ...item, status: 'passed', finished_at: '2026-12-01T12:00:00' })! })
    run = applyRunFinished(run, { ...snapshot, status: 'finished', stages: snapshot.stages })!
    expect(run.stages).toHaveLength(9)
  })
  it('ignores duplicate, out-of-order and unknown updates', () => {
    let run = applySnapshot(null, snapshot)
    run = applyStageUpdate(run, stage('unknown', 'passed'))!
    run = applyStageUpdate(run, stage('intake', 'passed'))!
    run = applyStageUpdate(run, stage('intake', 'pending'))!
    expect(run.stages[0].status).toBe('pending')
  })
})
