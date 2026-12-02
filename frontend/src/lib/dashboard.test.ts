import { describe, expect, it } from 'vitest'
import { relativeTime, barPercent, statusFilterFor } from './dashboard'

describe('dashboard helpers', () => {
  it('relativeTime cases', () => {
    const now = Date.parse('2026-12-02T12:00:00Z')
    expect(relativeTime('2026-12-02T12:00:00Z', now)).toBe('just now')
    expect(relativeTime('2026-12-02T11:55:00Z', now)).toBe('5 min ago')
    expect(relativeTime('2026-12-02T09:00:00Z', now)).toBe('3 h ago')
    expect(relativeTime('2026-12-01T12:00:00Z', now)).toBe('yesterday')
  })
  it('barPercent clamps values', () => {
    expect(barPercent(5, 10)).toBe(50)
    expect(barPercent(15, 10)).toBe(100)
    expect(barPercent(5, 0)).toBe(0)
  })
  it('maps outcome filters to API statuses', () => {
    expect(statusFilterFor('waiting-vendor')).toBe('pending_vendor')
    expect(statusFilterFor('internal-review')).toBe('pending_internal')
    expect(statusFilterFor('all')).toBe('')
  })
})
