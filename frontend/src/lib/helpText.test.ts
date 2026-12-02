import { describe, expect, it } from 'vitest'
import {
  DECISION_RULES_HELP,
  GLOSSARY_ITEMS,
  KEYBOARD_SHORTCUTS,
  NAV_DESCRIPTIONS,
  PAGE_INTRO,
  RECOMMENDED_DEMO_KEYS,
  RULE_THRESHOLDS,
  SCENARIO_INSIGHTS,
  SEVERITY_HELP,
  STAGE_HELP,
  STAGE_ORDER,
  STAGE_STATUS_HELP,
  STATUS_HELP,
} from './helpText'

describe('helpText registry completeness', () => {
  it('defines plain-English copy for all 9 pipeline stages in order', () => {
    expect(STAGE_ORDER).toHaveLength(9)
    for (const key of STAGE_ORDER) {
      const entry = STAGE_HELP[key]
      expect(entry).toBeDefined()
      expect(entry.whatItChecks.length).toBeGreaterThan(10)
      expect(entry.whyItMatters.length).toBeGreaterThan(10)
      expect(entry.runningCaption.length).toBeGreaterThan(10)
    }
  })

  it('covers all statuses, severities, stage statuses, and pages', () => {
    expect(Object.keys(STATUS_HELP)).toEqual(
      expect.arrayContaining(['processing', 'approved', 'pending', 'pending_vendor', 'pending_internal', 'rejected', 'errored']),
    )
    expect(Object.keys(SEVERITY_HELP)).toEqual(expect.arrayContaining(['block', 'fix', 'review', 'info']))
    expect(Object.keys(STAGE_STATUS_HELP)).toEqual(
      expect.arrayContaining(['pending', 'running', 'passed', 'flagged', 'failed', 'skipped']),
    )
    expect(Object.keys(PAGE_INTRO)).toEqual(expect.arrayContaining(['dashboard', 'new', 'run', 'vendors']))
    expect(Object.keys(NAV_DESCRIPTIONS)).toEqual(expect.arrayContaining(['dashboard', 'new', 'run', 'vendors']))
  })

  it('covers recommended demo scenarios and threshold documentation', () => {
    for (const key of RECOMMENDED_DEMO_KEYS) {
      expect(SCENARIO_INSIGHTS[key]).toBeDefined()
    }
    expect(RULE_THRESHOLDS.nameMatch).toBe(0.9)
    expect(RULE_THRESHOLDS.nameSimilar).toBe(0.75)
    expect(RULE_THRESHOLDS.sanctionsMatch).toBe(0.88)
    expect(RULE_THRESHOLDS.docMaxAgeDays).toBe(90)
    expect(GLOSSARY_ITEMS.length).toBeGreaterThanOrEqual(6)
    expect(DECISION_RULES_HELP.length).toBe(4)
    expect(KEYBOARD_SHORTCUTS.length).toBeGreaterThanOrEqual(3)
  })
})
