import { useEffect, useState } from 'react'
import { getSampleSets, getSampleVendor, submitJson, submitMultipart } from '../api/client'
import type { VendorSubmission } from '../api/types'
import { navigate } from '../lib/route'
import { buildVendorPayload } from '../lib/formPayload'
import { DOC_LABELS } from '../lib/labels'
import Button from '../ui/Button'
import Card from '../ui/Card'
import { SelectField, TextField } from '../ui/Field'
import DocumentDropzone from './DocumentDropzone'

const EMPTY: VendorSubmission = {}

export default function SubmissionForm() {
  const [form, setForm] = useState<VendorSubmission>(EMPTY)
  const [files, setFiles] = useState<Record<string, File | null>>({})
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [sets, setSets] = useState<Awaited<ReturnType<typeof getSampleSets>>>([])

  useEffect(() => { getSampleSets().then(setSets).catch(() => setSets([])) }, [])

  function setField(key: keyof VendorSubmission, value: string) {
    setForm((current) => ({ ...current, [key]: value }))
  }

  async function fillSample() {
    try { setForm(await getSampleVendor()) } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not load sample') }
  }
  async function loadSampleSet(key: string) {
    if (!key) return
    try {
      const sets = await getSampleSets()
      const set = sets.find((item) => item.key === key)
      if (!set) return
      const next: Record<string, File | null> = {}
      await Promise.all(set.files.map(async (item) => {
        const response = await fetch(`/api/demo/sample-sets/${encodeURIComponent(set.key)}/${encodeURIComponent(item.filename)}`)
        if (!response.ok) throw new Error('Could not load sample document')
        const blob = await response.blob()
        next[item.doc_type] = new File([blob], item.filename, { type: blob.type })
      }))
      setFiles(next)
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not load sample documents') }
  }
  async function submit() {
    setLoading(true)
    setError('')
    try {
      const payload = buildVendorPayload(form as unknown as Record<string, unknown>)
      const selected = Object.entries(files).filter(([, file]) => file).map(([docType, file]) => ({ docType, file: file! }))
      const response = selected.length ? await submitMultipart(payload, selected) : await submitJson(payload)
      navigate(`#/run/${response.run_id}`)
    } catch (cause) { setError(cause instanceof Error ? cause.message : 'Could not submit') }
    finally { setLoading(false) }
  }

  return (
    <div className="space-y-5">
      <Card variant="flat" className="flex flex-wrap gap-3">
        <Button variant="secondary" onClick={fillSample}>Fill sample vendor</Button>
        <select aria-label="Load sample documents" className="input max-w-sm" defaultValue="" onChange={(event) => loadSampleSet(event.target.value)}>
          <option value="">Load sample documents</option>
          {sets.map((set) => <option key={set.key} value={set.key}>{set.title}</option>)}
        </select>
        <Button variant="ghost" onClick={() => { setForm(EMPTY); setFiles({}); setError('') }}>Clear</Button>
      </Card>
      <Card>
        <h3 className="text-title-2 font-bold">Company</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <TextField label="Legal name" value={form.legal_name ?? ''} onChange={(event) => setField('legal_name', event.target.value)} />
          <TextField label="Trade name" value={form.trade_name ?? ''} onChange={(event) => setField('trade_name', event.target.value)} />
          <SelectField label="Country" value={form.country ?? ''} onChange={(event) => setField('country', event.target.value)}>
            <option value="">Select country</option><option value="IN">IN</option><option value="US">US</option><option value="GB">GB</option>
          </SelectField>
          <SelectField label="Entity type" value={form.entity_type ?? ''} onChange={(event) => setField('entity_type', event.target.value)}>
            <option value="">Select entity type</option><option value="company">Company</option><option value="llp">LLP</option><option value="proprietorship">Proprietorship</option><option value="partnership">Partnership</option><option value="other">Other</option>
          </SelectField>
          <TextField label="Registered address" value={form.registered_address ?? ''} onChange={(event) => setField('registered_address', event.target.value)} />
          <TextField label="Contact name" value={form.contact_name ?? ''} onChange={(event) => setField('contact_name', event.target.value)} />
          <TextField label="Contact email" type="email" value={form.contact_email ?? ''} onChange={(event) => setField('contact_email', event.target.value)} />
        </div>
      </Card>
      <Card>
        <h3 className="text-title-2 font-bold">Tax</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          <SelectField label="Tax ID type" value={form.tax_id_type ?? ''} onChange={(event) => setField('tax_id_type', event.target.value)}>
            <option value="">Select type</option><option value="GSTIN">GSTIN</option><option value="PAN">PAN</option><option value="EIN">EIN</option><option value="VAT">VAT</option>
          </SelectField>
          <TextField label="Tax ID" value={form.tax_id ?? ''} onChange={(event) => setField('tax_id', event.target.value)} />
          <TextField label="PAN" value={form.pan ?? ''} onChange={(event) => setField('pan', event.target.value)} />
        </div>
      </Card>
      <Card>
        <h3 className="text-title-2 font-bold">Bank</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <TextField label="Bank account holder" value={form.bank_account_holder ?? ''} onChange={(event) => setField('bank_account_holder', event.target.value)} />
          <TextField label="Bank name" value={form.bank_name ?? ''} onChange={(event) => setField('bank_name', event.target.value)} />
          <TextField label="Account number" value={form.account_number ?? ''} onChange={(event) => setField('account_number', event.target.value)} />
          <TextField label="Bank code" value={form.bank_code ?? ''} onChange={(event) => setField('bank_code', event.target.value)} />
        </div>
      </Card>
      <Card>
        <h3 className="text-title-2 font-bold">Documents</h3>
        <p className="mt-1 field-hint">Leave fields empty to see how the process handles incomplete submissions.</p>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {['tax_certificate', 'bank_proof', 'incorporation_proof'].map((key) => (
            <DocumentDropzone key={key} label={DOC_LABELS[key]} value={files[key] ?? null} onChange={(file) => setFiles((current) => ({ ...current, [key]: file }))} />
          ))}
        </div>
      </Card>
      {error && <div className="notice-error" role="alert">{error}</div>}
      <Button block isLoading={loading} loadingText="Submitting" onClick={submit}>Submit for review</Button>
    </div>
  )
}
