export default function ConnectionDot({ connection }: { connection: 'connecting' | 'live' | 'polling' | 'done' | 'error' }) {
  const text = connection === 'live' ? 'Live' : connection === 'polling' ? 'Reconnecting' : connection === 'done' ? 'Done' : connection === 'error' ? 'Error' : 'Connecting'
  const tone = connection === 'live' ? 'bg-success-500' : connection === 'done' ? 'bg-ink-400' : connection === 'error' ? 'bg-danger-500' : 'bg-warn-500'
  return <span className="inline-flex items-center gap-2 text-small text-ink-600"><span className={`size-2 rounded-full ${tone}`} />{text}</span>
}
