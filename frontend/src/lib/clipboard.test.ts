import { describe, expect, it, vi } from 'vitest'
import { copyFallback } from './clipboard'

describe('clipboard fallback', () => {
  it('uses a hidden textarea and returns execCommand success', () => {
    const textarea = {
      value: '',
      style: {},
      select: vi.fn(),
    }
    vi.stubGlobal('document', {
      createElement: vi.fn(() => textarea),
      body: { appendChild: vi.fn(), removeChild: vi.fn() },
      execCommand: vi.fn(() => true),
    })
    expect(copyFallback('hello')).toBe(true)
  })
  it('returns false when execCommand fails', () => {
    const textarea = { value: '', style: {}, select: vi.fn() }
    vi.stubGlobal('document', {
      createElement: vi.fn(() => textarea),
      body: { appendChild: vi.fn(), removeChild: vi.fn() },
      execCommand: vi.fn(() => false),
    })
    expect(copyFallback('hello')).toBe(false)
  })
})
