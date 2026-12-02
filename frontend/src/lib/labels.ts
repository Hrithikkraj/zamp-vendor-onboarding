import type { DecisionStatus, Severity, StageStatus } from '../api/types'

export type Tone = 'success' | 'warn' | 'danger' | 'neutral' | 'brand' | 'info'
export const STATUS_LABELS: Record<DecisionStatus | 'processing' | 'errored', { label: string; tone: Tone }> = {
  processing: { label: 'Processing', tone: 'brand' },
  approved: { label: 'Approved', tone: 'success' },
  pending: { label: 'Pending', tone: 'warn' },
  rejected: { label: 'Rejected', tone: 'danger' },
  errored: { label: 'Error', tone: 'danger' },
}
export const SEVERITY_LABELS: Record<Severity, { label: string; tone: Tone }> = {
  block: { label: 'Blocks approval', tone: 'danger' },
  fix: { label: 'Vendor must fix', tone: 'warn' },
  review: { label: 'Internal review', tone: 'info' },
  info: { label: 'Recorded', tone: 'neutral' },
}
export const STAGE_LABELS: Record<StageStatus, { label: string; tone: Tone }> = {
  pending: { label: 'Pending', tone: 'neutral' },
  running: { label: 'Running', tone: 'brand' },
  passed: { label: 'Passed', tone: 'success' },
  flagged: { label: 'Needs attention', tone: 'warn' },
  failed: { label: 'Failed', tone: 'danger' },
  skipped: { label: 'Skipped', tone: 'neutral' },
}
export const DOC_LABELS: Record<string, string> = {
  tax_certificate: 'tax registration certificate',
  bank_proof: 'bank proof (cancelled cheque or bank letter)',
  incorporation_proof: 'incorporation or business registration proof',
}
export function formatDuration(ms: number | null | undefined) {
  if (!ms || ms < 1000) return ms ? `${ms} ms` : '0 ms'
  if (ms < 60000) return ms < 10000 ? `${(ms / 1000).toFixed(1)} s` : `${Math.round(ms / 1000)} s`
  const minutes = Math.floor(ms / 60000)
  const seconds = Math.round((ms % 60000) / 1000)
  return `${minutes} m ${seconds} s`
}
