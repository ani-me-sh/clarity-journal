const STATUS_STYLES = {
  kept: 'bg-emerald-50 text-emerald-700',
  broken: 'bg-amber-50 text-amber-700',
  not_mentioned: 'bg-stone-100 text-stone-500',
}

const SECTION_TITLES = {
  encourage: 'Encouragement',
  habit_coach: 'Habit coach',
  obstacles: 'Obstacles & direction',
}

function List({ title, items }) {
  if (!items?.length) return null
  return (
    <div>
      <h3 className="text-xs font-semibold uppercase tracking-wide text-stone-500">{title}</h3>
      <ul className="mt-1 list-disc space-y-0.5 pl-5 text-sm">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  )
}

export default function AnalysisView({ entry, onRetry }) {
  const status = entry.analysis_status
  if (status === 'queued') return <p className="text-sm text-stone-500">Waiting in the queue…</p>
  if (status === 'running') return <p className="animate-pulse text-sm text-stone-500">Analysing your entry…</p>
  if (status === 'failed') {
    return (
      <div className="space-y-2">
        <p className="text-sm text-red-700">Analysis failed: {entry.analysis_error}</p>
        <button onClick={onRetry} className="text-sm underline">
          Try again
        </button>
      </div>
    )
  }
  if (status !== 'done') return <p className="text-sm text-stone-500">No analysis for this entry.</p>

  const a = entry.analysis
  const sections = a.sections || {}
  return (
    <div className="space-y-4">
      {sections.concern_note && (
        <p className="rounded-lg bg-sky-50 p-3 text-sm text-sky-900">
          {sections.concern_note}{' '}
          <a href="https://findahelpline.com" target="_blank" rel="noreferrer" className="underline">
            Find a helpline
          </a>
        </p>
      )}
      <p className="leading-relaxed">{a.summary}</p>
      {a.mood && <p className="text-sm text-stone-500">Mood: {'●'.repeat(a.mood) + '○'.repeat(5 - a.mood)}</p>}
      <List title="Went well" items={a.positives} />
      <List title="Was hard" items={a.negatives} />
      {a.habits.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-stone-500">Habits</h3>
          <ul className="mt-1 space-y-1 text-sm">
            {a.habits.map((h) => (
              <li key={h.habit_id} className="flex items-baseline gap-2">
                <span className={`rounded px-1.5 py-0.5 text-xs ${STATUS_STYLES[h.status]}`}>
                  {h.status.replace('_', ' ')}
                </span>
                <span>{h.name}</span>
                {h.evidence && <span className="text-stone-400">“{h.evidence}”</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
      <List title="Habits to consider" items={a.suggested_habits} />
      <List title="Worth noticing" items={a.concerns.map((c) => c.text)} />
      {/* Only the agents the router chose have a section. */}
      {Object.entries(SECTION_TITLES).map(
        ([key, title]) =>
          sections[key] && (
            <div key={key} className="rounded-lg bg-stone-50 p-3">
              <h3 className="text-xs font-semibold uppercase tracking-wide text-stone-500">{title}</h3>
              <p className="mt-1 text-sm leading-relaxed">{sections[key]}</p>
            </div>
          ),
      )}
      <div className="border-t border-stone-100 pt-2 text-xs text-stone-400">
        {(a.nodes || []).map((n) => (
          <div key={n.node}>
            {n.node}: {n.provider} · {n.model} · {n.seconds}s
          </div>
        ))}
      </div>
    </div>
  )
}
