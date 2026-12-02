export function relativeTime(iso: string | null, now = Date.now()) {
  if (!iso) return 'Unknown'
  const ms = now - new Date(iso).getTime()
  if (ms < 60_000) return 'just now'
  if (ms < 3_600_000) return `${Math.floor(ms / 60_000)} min ago`
  if (ms < 86_400_000) return `${Math.floor(ms / 3_600_000)} h ago`
  if (ms < 172_800_000) return 'yesterday'
  return new Date(iso).toLocaleDateString()
}
export function barPercent(value: number, max: number) {
  if (!max || max <= 0) return 0
  return Math.max(0, Math.min(100, (value / max) * 100))
}
export function statusFilterFor(value: 'all' | 'approved' | 'waiting-vendor' | 'internal-review' | 'rejected' | 'processing') {
  const filters = {
    all: '',
    approved: 'approved',
    'waiting-vendor': 'pending_vendor',
    'internal-review': 'pending_internal',
    rejected: 'rejected',
    processing: 'processing',
  } as const
  return filters[value]
}
