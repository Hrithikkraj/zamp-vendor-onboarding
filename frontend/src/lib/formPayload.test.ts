import { describe, expect, it } from 'vitest'
import { buildVendorPayload, buildMultipartPayload } from './formPayload'

describe('form payload', () => {
  it('empty strings become undefined and values are trimmed', () => {
    const payload = buildVendorPayload({ legal_name: '  Acme  ', country: 'IN', contact_email: '   ' })
    expect(payload.legal_name).toBe('Acme')
    expect(payload.contact_email).toBeUndefined()
  })
  it('multipart keeps payload text and aligns files/doc_types', () => {
    const file = new File(['pdf'], 'tax.pdf', { type: 'application/pdf' })
    const form = buildMultipartPayload({ country: 'IN' }, [{ file, docType: 'tax_certificate' }])
    expect(form.get('payload')).toBeTypeOf('string')
    expect(form.getAll('files')).toHaveLength(1)
    expect(form.getAll('doc_types')).toEqual(['tax_certificate'])
  })
})
