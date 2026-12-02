import { describe, expect, it } from 'vitest'
import { formatDuration, STATUS_LABELS, SEVERITY_LABELS, STAGE_LABELS } from './labels'

describe('labels', () => {
  it('maps every status and severity', () => {
    expect(Object.keys(STATUS_LABELS)).toHaveLength(5)
    expect(Object.keys(SEVERITY_LABELS)).toHaveLength(4)
    expect(Object.keys(STAGE_LABELS)).toHaveLength(6)
  })
  it('formats durations', () => {
    expect(formatDuration(0)).toBe('0 ms')
    expect(formatDuration(450)).toBe('450 ms')
    expect(formatDuration(6469)).toBe('6.5 s')
    expect(formatDuration(65000)).toBe('1 m 5 s')
  })
})
