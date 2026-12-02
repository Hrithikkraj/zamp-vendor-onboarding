import { describe, expect, it } from 'vitest'
import { parseHash } from './route'

describe('parseHash', () => {
  it('parses supported routes', () => {
    expect(parseHash('')).toEqual({ page: 'dashboard' })
    expect(parseHash('#/')).toEqual({ page: 'dashboard' })
    expect(parseHash('#/new')).toEqual({ page: 'new' })
    expect(parseHash('#/run/12')).toEqual({ page: 'run', runId: 12 })
  })
  it('sends invalid run ids and unknown paths to run not-found state', () => {
    expect(parseHash('#/run/abc')).toEqual({ page: 'run' })
    expect(parseHash('#/unknown')).toEqual({ page: 'run' })
  })
})
