import { describe, expect, it } from 'vitest'
import type { Stage } from '../api/types'
import { groupFindingsBySeverity, summarizeStageResult } from './stageSummary'
import { decisionNextStep } from './helpText'

function makeStage(overrides: Partial<Stage>): Stage {
  return {
    key: 'completeness',
    label: 'Check completeness',
    status: 'passed',
    started_at: null,
    finished_at: null,
    checks: [],
    findings: [],
    error: null,
    ...overrides,
  }
}

describe('summarizeStageResult', () => {
  it('returns live caption while running', () => {
    const stage = makeStage({ key: 'format_check', status: 'running' })
    expect(summarizeStageResult(stage)).toContain('Now checking tax ID and bank code format')
  })

  it('summarizes passed stage with checks', () => {
    const stage = makeStage({
      checks: [
        { name: 'required_fields', passed: true, detail: 'all 10 required fields present' },
        { name: 'required_docs', passed: true, detail: 'all 3 required documents present' },
      ],
    })
    expect(summarizeStageResult(stage)).toContain('Passed: all 2 checks cleared')
  })

  it('summarizes flagged and blocked stages using top finding message', () => {
    const flagged = makeStage({
      status: 'flagged',
      findings: [{ code: 'DOC_EXPIRED', severity: 'fix', field: 'bank_proof', message: 'Bank proof is older than 90 days.', vendor_action: 'Upload recent proof' }],
    })
    expect(summarizeStageResult(flagged)).toBe('Flagged: Bank proof is older than 90 days.')

    const blocked = makeStage({
      status: 'failed',
      findings: [{ code: 'TAX_ID_CANCELLED', severity: 'block', field: 'tax_id', message: 'Tax registration is cancelled.', vendor_action: null }],
    })
    expect(summarizeStageResult(blocked)).toBe('Blocked: Tax registration is cancelled.')
  })
})

describe('groupFindingsBySeverity', () => {
  it('groups findings in priority order block -> fix -> review -> info', () => {
    const stages: Stage[] = [
      makeStage({
        key: 'completeness',
        label: 'Check completeness',
        findings: [
          { code: 'MISSING_FIELD', severity: 'fix', field: 'address', message: 'Missing address', vendor_action: 'Provide address' },
        ],
      }),
      makeStage({
        key: 'risk_screen',
        label: 'Screen risk',
        findings: [
          { code: 'SANCTIONS_HIT', severity: 'block', field: 'legal_name', message: 'Sanctions match', vendor_action: null },
          { code: 'SHARED_BANK', severity: 'review', field: 'account_number', message: 'Shared bank', vendor_action: null },
        ],
      }),
    ]
    const groups = groupFindingsBySeverity(stages)
    expect(groups.map((g) => g.severity)).toEqual(['block', 'fix', 'review'])
    expect(groups[0].findings[0].stageLabel).toBe('Screen risk')
  })
})

describe('decisionNextStep', () => {
  it('returns plain-English next steps for each outcome', () => {
    expect(decisionNextStep('approved', null, [])).toContain('can be onboarded and paid')
    expect(decisionNextStep('pending', 'vendor', ['Upload a fresh bank letter'])).toContain('Upload a fresh bank letter')
    expect(decisionNextStep('pending', 'internal', [])).toContain('internal team must review')
    expect(decisionNextStep('rejected', null, [])).toContain('do not pay')
  })
})
