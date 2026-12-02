import { useEffect, useState } from 'react'
import { getSampleSets, getSampleVendor, submitJson, submitMultipart } from '../api/client'
import type { VendorSubmission } from '../api/types'
import { navigate } from '../lib/route'
import { buildVendorPayload } from '../lib/formPayload'
import { DOC_LABELS } from '../lib/labels'
import { FORM_FIELD_HELP } from '../lib/helpText'
import Button from '../ui/Button'
import Card from '../ui/Card'
import { SelectField, TextField } from '../ui/Field'
import InfoTip from '../ui/InfoTip'
import DocumentDropzone from './DocumentDropzone'

const EMPTY: VendorSubmission = {}

export default function SubmissionForm() {
  const [form, setForm] = useState<VendorSubmission>(EMPTY)
  const [files, setFiles] = useState<Record<string, File | null>>({})
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [sets, setSets] = useState<Awaited<ReturnType<typeof getSampleSets>>>([])

  useEffect(() => {
    getSampleSets().then(setSets).catch(() => setSets([]))
  }, [])

  function setField(key: keyof VendorSubmission, value: string) {
    setForm((current) => ({ ...current, [key]: value }))
  }

  async function fillSample() {
    setError('')
    try {
      setForm(await getSampleVendor())
    } catch (cause) {
      setError(
        cause instanceof Error
          ? `${cause.message}. Start the backend with start.bat and try again.`
          : 'Could not load sample vendor. Start the backend with start.bat and try again.',
      )
    }
  }

  async function loadSampleSet(key: string) {
    if (!key) return
    setError('')
    try {
      const loadedSets = await getSampleSets()
      const set = loadedSets.find((item) => item.key === key)
      if (!set) return
      const next: Record<string, File | null> = {}
      await Promise.all(
        set.files.map(async (item) => {
          const response = await fetch(`/api/demo/sample-sets/${encodeURIComponent(set.key)}/${encodeURIComponent(item.filename)}`)
          if (!response.ok) throw new Error('Could not load sample document')
          const blob = await response.blob()
          next[item.doc_type] = new File([blob], item.filename, { type: blob.type })
        }),
      )
      setFiles(next)
    } catch (cause) {
      setError(
        cause instanceof Error
          ? `${cause.message}. Check that the backend is running.`
          : 'Could not load sample documents.',
      )
    }
  }

  async function submit() {
    setLoading(true)
    setError('')
    try {
      const payload = buildVendorPayload(form as unknown as Record<string, unknown>)
      const selected = Object.entries(files)
        .filter(([, file]) => file)
        .map(([docType, file]) => ({ docType, file: file! }))
      const response = selected.length ? await submitMultipart(payload, selected) : await submitJson(payload)
      navigate(`#/run/${response.run_id}`)
    } catch (cause) {
      setError(
        cause instanceof Error
          ? `${cause.message}. Verify the backend is running (start.bat) and retry.`
          : 'Could not submit vendor.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-5">
      <Card variant="flat" className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <Button variant="secondary" onClick={fillSample}>
            Fill sample vendor
          </Button>
          <select
            aria-label="Load sample documents"
            className="input max-w-sm"
            defaultValue=""
            onChange={(event) => loadSampleSet(event.target.value)}
          >
            <option value="">Load sample documents…</option>
            {sets.map((set) => (
              <option key={set.key} value={set.key}>
                {set.title}
              </option>
            ))}
          </select>
          <Button
            variant="ghost"
            onClick={() => {
              setForm(EMPTY)
              setFiles({})
              setError('')
            }}
          >
            Clear
          </Button>
        </div>
        <p className="text-caption text-ink-600">
          Tip: click <strong>Fill sample vendor</strong> and load a document set to test quickly.
        </p>
      </Card>

      <Card>
        <h3 className="text-title-2 font-bold text-ink-900">Company</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <TextField label="Legal name" value={form.legal_name ?? ''} onChange={(event) => setField('legal_name', event.target.value)} />
          <TextField label="Trade name" value={form.trade_name ?? ''} onChange={(event) => setField('trade_name', event.target.value)} />
          <SelectField label="Country" value={form.country ?? ''} onChange={(event) => setField('country', event.target.value)}>
            <option value="">Select country</option>
            <option value="IN">IN (India — full registry checks)</option>
            <option value="US">US (United States — format checks)</option>
            <option value="GB">GB (United Kingdom — format checks)</option>
          </SelectField>
          <SelectField label="Entity type" value={form.entity_type ?? ''} onChange={(event) => setField('entity_type', event.target.value)}>
            <option value="">Select entity type</option>
            <option value="company">Company</option>
            <option value="llp">LLP</option>
            <option value="proprietorship">Proprietorship</option>
            <option value="partnership">Partnership</option>
            <option value="other">Other</option>
          </SelectField>
          <TextField label="Registered address" value={form.registered_address ?? ''} onChange={(event) => setField('registered_address', event.target.value)} />
          <TextField label="Contact name" value={form.contact_name ?? ''} onChange={(event) => setField('contact_name', event.target.value)} />
          <TextField label="Contact email" type="email" value={form.contact_email ?? ''} onChange={(event) => setField('contact_email', event.target.value)} />
        </div>
      </Card>

      <Card>
        <h3 className="text-title-2 font-bold text-ink-900">Tax</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          <SelectField
            label={
              <>
                {FORM_FIELD_HELP.tax_id_type.label}
                <InfoTip title={FORM_FIELD_HELP.tax_id_type.label} body={FORM_FIELD_HELP.tax_id_type.description} />
              </>
            }
            value={form.tax_id_type ?? ''}
            onChange={(event) => setField('tax_id_type', event.target.value)}
          >
            <option value="">Select type</option>
            <option value="GSTIN">GSTIN</option>
            <option value="PAN">PAN</option>
            <option value="EIN">EIN</option>
            <option value="VAT">VAT</option>
          </SelectField>
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.tax_id.label}
                <InfoTip title={FORM_FIELD_HELP.tax_id.label} body={FORM_FIELD_HELP.tax_id.description} />
              </>
            }
            value={form.tax_id ?? ''}
            onChange={(event) => setField('tax_id', event.target.value)}
          />
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.pan.label}
                <InfoTip title={FORM_FIELD_HELP.pan.label} body={FORM_FIELD_HELP.pan.description} />
              </>
            }
            value={form.pan ?? ''}
            onChange={(event) => setField('pan', event.target.value)}
          />
        </div>
      </Card>

      <Card>
        <h3 className="text-title-2 font-bold text-ink-900">Bank</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.bank_account_holder.label}
                <InfoTip
                  title={FORM_FIELD_HELP.bank_account_holder.label}
                  body={FORM_FIELD_HELP.bank_account_holder.description}
                />
              </>
            }
            value={form.bank_account_holder ?? ''}
            onChange={(event) => setField('bank_account_holder', event.target.value)}
          />
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.bank_name.label}
                <InfoTip title={FORM_FIELD_HELP.bank_name.label} body={FORM_FIELD_HELP.bank_name.description} />
              </>
            }
            value={form.bank_name ?? ''}
            onChange={(event) => setField('bank_name', event.target.value)}
          />
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.account_number.label}
                <InfoTip title={FORM_FIELD_HELP.account_number.label} body={FORM_FIELD_HELP.account_number.description} />
              </>
            }
            value={form.account_number ?? ''}
            onChange={(event) => setField('account_number', event.target.value)}
          />
          <TextField
            label={
              <>
                {FORM_FIELD_HELP.bank_code.label}
                <InfoTip title={FORM_FIELD_HELP.bank_code.label} body={FORM_FIELD_HELP.bank_code.description} />
              </>
            }
            value={form.bank_code ?? ''}
            onChange={(event) => setField('bank_code', event.target.value)}
          />
        </div>
      </Card>

      <Card>
        <h3 className="text-title-2 font-bold text-ink-900">Documents</h3>
        <p className="field-hint mt-1">
          Leave fields empty to see how the process handles incomplete submissions.
        </p>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {(['tax_certificate', 'bank_proof', 'incorporation_proof'] as const).map((key) => {
            const docHelp = FORM_FIELD_HELP[key]
            return (
              <DocumentDropzone
                key={key}
                label={
                  <>
                    <span className="capitalize">{DOC_LABELS[key]}</span>
                    <InfoTip title={DOC_LABELS[key]} body={docHelp.description} />
                  </>
                }
                value={files[key] ?? null}
                onChange={(file) => setFiles((current) => ({ ...current, [key]: file }))}
              />
            )
          })}
        </div>
      </Card>

      {error && (
        <div className="notice-error" role="alert">
          {error}
        </div>
      )}

      <Button block size="lg" isLoading={loading} loadingText="Starting verification run…" onClick={submit}>
        Submit for review
      </Button>
    </div>
  )
}
