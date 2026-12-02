import { describe, expect, it } from 'vitest'
import { validateFile } from './DocumentDropzone'

describe('file validation', () => {
  it('accepts pdf png and jpg', () => {
    expect(validateFile(new File(['x'], 'a.pdf', { type: 'application/pdf' }))).toBeNull()
    expect(validateFile(new File(['x'], 'a.png', { type: 'image/png' }))).toBeNull()
    expect(validateFile(new File(['x'], 'a.jpg', { type: 'image/jpeg' }))).toBeNull()
  })
  it('rejects exe and oversized files', () => {
    expect(validateFile(new File(['x'], 'a.exe', { type: 'application/octet-stream' }))).not.toBeNull()
    expect(validateFile(new File([new Uint8Array(11 * 1024 * 1024)], 'a.pdf', { type: 'application/pdf' }))).not.toBeNull()
  })
})
