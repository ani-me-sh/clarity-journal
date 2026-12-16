const STYLES = {
  queued: 'bg-sky-50 text-sky-700',
  running: 'bg-violet-50 text-violet-700 animate-pulse',
  done: 'bg-emerald-50 text-emerald-700',
  failed: 'bg-red-50 text-red-700',
}

const LABELS = { queued: 'queued', running: 'analysing…', done: 'analysed', failed: 'failed' }

export default function StatusBadge({ status }) {
  if (!STYLES[status]) return null
  return <span className={`rounded px-1.5 py-0.5 text-xs ${STYLES[status]}`}>{LABELS[status]}</span>
}
