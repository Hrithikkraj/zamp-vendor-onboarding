import type { Run, Scenario, SampleSet, StatsResponse, RunListRow, VendorSubmission, TimelineEntry, StageAverage, RegistrySummary } from './types'

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(path, options)
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new ApiError(response.status, typeof body?.detail === 'string' ? body.detail : `Request failed (${response.status})`)
  }
  return response.status === 204 ? (undefined as T) : response.json()
}

const jsonHeaders = { 'Content-Type': 'application/json' }
export const getScenarios = () => request<Scenario[]>('/api/demo/scenarios')
export const runScenario = (key: string) => request<{ submission_id: number; run_id: number }>(`/api/demo/scenarios/${encodeURIComponent(key)}/run`, { method: 'POST' })
export const getSampleVendor = () => request<VendorSubmission>('/api/demo/sample-vendor')
export const getSampleSets = () => request<SampleSet[]>('/api/demo/sample-sets')
export const fetchSampleFile = async (key: string, filename: string) => {
  const response = await fetch(`/api/demo/sample-sets/${encodeURIComponent(key)}/${encodeURIComponent(filename)}`)
  if (!response.ok) throw new ApiError(response.status, 'Sample file could not be loaded')
  return response.blob()
}
export const submitJson = (vendor: VendorSubmission) => request<{ submission_id: number; run_id: number }>('/api/submissions', { method: 'POST', headers: jsonHeaders, body: JSON.stringify(vendor) })
export const submitMultipart = (vendor: VendorSubmission, files: { file: File; docType: string }[]) => {
  const form = new FormData()
  form.set('payload', JSON.stringify(vendor))
  files.forEach(({ file, docType }) => {
    form.append('files', file, file.name)
    form.append('doc_types', docType)
  })
  return request<{ submission_id: number; run_id: number }>('/api/submissions/upload', { method: 'POST', body: form })
}
export const getRun = (runId: number) => request<Run>(`/api/runs/${runId}`)
export const getRuns = (limit = 50, status?: string) => request<RunListRow[]>(`/api/runs?limit=${limit}${status ? `&status=${encodeURIComponent(status)}` : ''}`)
export async function getRunsPage(params: { q?: string; status?: string; offset?: number; limit?: number }) {
  const search = new URLSearchParams()
  if (params.q) search.set('q', params.q)
  if (params.status) search.set('status', params.status)
  search.set('offset', String(params.offset ?? 0))
  search.set('limit', String(params.limit ?? 25))
  const response = await fetch(`/api/runs?${search}`)
  if (!response.ok) throw new ApiError(response.status, 'Could not load runs')
  const rows = await response.json() as RunListRow[]
  return { rows, total: Number(response.headers.get('X-Total-Count') ?? rows.length) }
}
export const getStats = () => request<StatsResponse>('/api/stats')
export const getTimeline = (days = 14) => request<TimelineEntry[]>(`/api/stats/timeline?days=${days}`)
export const getStageAverages = () => request<StageAverage[]>('/api/stats/stages')
export const getRegistrySummary = () => request<RegistrySummary>('/api/registries/summary')
