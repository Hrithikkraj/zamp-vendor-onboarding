import type { VendorSubmission } from '../api/types'

export function undefinedEmptyStrings(value: Record<string, unknown>) {
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, typeof item === 'string' && item.trim() === '' ? undefined : item]))
}

export function buildVendorPayload(form: Record<string, unknown>): VendorSubmission {
  const result = undefinedEmptyStrings(form) as Record<string, unknown>
  for (const key of ['legal_name', 'trade_name', 'registered_address', 'contact_name', 'contact_email', 'tax_id', 'pan', 'bank_account_holder', 'bank_name', 'account_number', 'bank_code']) {
    if (typeof result[key] === 'string') result[key] = (result[key] as string).trim()
  }
  return result as VendorSubmission
}

export function buildMultipartPayload(vendor: VendorSubmission, files: { file: File; docType: string }[]) {
  const form = new FormData()
  form.set('payload', JSON.stringify(vendor))
  files.forEach(({ file, docType }) => {
    form.append('files', file, file.name)
    form.append('doc_types', docType)
  })
  return form
}
