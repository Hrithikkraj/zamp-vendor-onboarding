export type RunStatus = 'queued' | 'running' | 'finished' | 'errored'
export type DecisionStatus = 'approved' | 'pending' | 'rejected'
export type PendingOn = 'vendor' | 'internal'
export type Severity = 'block' | 'fix' | 'review' | 'info'
export type StageStatus = 'pending' | 'running' | 'passed' | 'flagged' | 'failed' | 'skipped'
export type Audience = 'vendor' | 'internal'

export type Check = { name: string; passed: boolean; detail: string }
export type Finding = { code: string; severity: Severity; field: string | null; message: string; vendor_action: string | null }
export type Stage = {
  key: string
  label: string
  status: StageStatus
  started_at: string | null
  finished_at: string | null
  checks: Check[]
  findings: Finding[]
  error: string | null
}
export type Decision = {
  status: DecisionStatus
  pending_on: PendingOn | null
  headline: string
  reasons: string[]
  vendor_actions: string[]
}
export type Message = { audience: Audience; subject: string; body: string }
export type DocumentInfo = {
  id: number
  doc_type: string
  filename: string
  detected_type: string | null
  method: 'text_layer' | 'ocr' | null
  confidence: number | null
  elapsed_ms: number | null
  extracted: Record<string, unknown> | null
  field_sources: Record<string, 'rules' | 'llm'>
}
export type Run = {
  run_id: number
  submission_id: number
  vendor: { legal_name: string | null; country: string | null }
  status: RunStatus
  started_at: string | null
  finished_at: string | null
  duration_ms: number
  stages: Stage[]
  decision: Decision | null
  messages: Message[]
  documents: DocumentInfo[]
}
export type Scenario = { key: string; title: string; what: string; expected_status: DecisionStatus; uses_files: boolean }
export type SampleSetFile = { doc_type: string; filename: string }
export type SampleSet = { key: string; title: string; files: SampleSetFile[] }
export type DocumentIn = { doc_type: string | null; filename: string | null; extracted: Record<string, unknown> | null; stored_path: string | null }
export type VendorSubmission = {
  legal_name?: string
  trade_name?: string
  country?: 'IN' | 'US' | 'GB'
  entity_type?: 'company' | 'llp' | 'proprietorship' | 'partnership' | 'other'
  registered_address?: string
  contact_name?: string
  contact_email?: string
  tax_id?: string
  tax_id_type?: 'GSTIN' | 'PAN' | 'EIN' | 'VAT'
  pan?: string
  bank_account_holder?: string
  bank_name?: string
  account_number?: string
  bank_code?: string
  documents?: DocumentIn[]
}
export type StatsResponse = {
  total: number
  approved: number
  pending_vendor: number
  pending_internal: number
  rejected: number
  processing: number
  avg_duration_ms: number
  approval_rate: number
  top_finding_codes: { code: string; title: string; severity: Severity; count: number }[]
}
export type RunListRow = {
  run_id: number
  submission_id: number
  legal_name: string | null
  country: string | null
  status: DecisionStatus | 'processing' | 'errored'
  pending_on: PendingOn | null
  'created/started time': string | null
  duration_ms: number
  finding_counts: Record<Severity, number>
  findings_by_severity: Record<Severity, number>
  submitted_at: string | null
}

export type TimelineEntry = { date: string; approved: number; pending: number; rejected: number }
export type StageAverage = { stage_key: string; label: string; avg_ms: number; runs: number }
export type RegistrySummary = { tax_registry: number; existing_vendors: number; sanctions_list: number; bank_directory: number }
