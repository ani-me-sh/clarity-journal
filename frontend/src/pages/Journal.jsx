import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { api } from '../api/client.js'
import StatusBadge from '../components/StatusBadge.jsx'
import { Button, Card, ErrorBox } from '../components/ui.jsx'

// "YYYY-MM-DD" for the browser's local day (en-CA happens to format dates that way).
const todayLocal = () => new Date().toLocaleDateString('en-CA')

export default function Journal() {
  const navigate = useNavigate()
  const [entries, setEntries] = useState([])
  const [text, setText] = useState('')
  const [entryDate, setEntryDate] = useState(todayLocal())
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    api('/api/entries')
      .then(setEntries)
      .catch((err) => setError(err.message))
  }, [])

  async function onSave(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const entry = await api('/api/entries', { method: 'POST', body: { text, entry_date: entryDate } })
      navigate(`/entries/${entry.id}`)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <form onSubmit={onSave} className="space-y-3">
          <div className="flex items-center justify-between">
            <h1 className="text-lg font-semibold">How was your day?</h1>
            <input
              type="date"
              value={entryDate}
              max={todayLocal()}
              onChange={(e) => setEntryDate(e.target.value)}
              className="rounded-lg border border-stone-300 px-2 py-1 text-sm"
            />
          </div>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={7}
            required
            maxLength={10000}
            placeholder="Write freely: what happened, how it felt, which habits held…"
            className="w-full rounded-lg border border-stone-300 p-3 outline-none focus:border-stone-500"
          />
          <ErrorBox error={error} />
          <Button type="submit" disabled={busy || !text.trim()}>
            {busy ? 'Saving…' : 'Save entry'}
          </Button>
        </form>
      </Card>

      <section>
        <h2 className="mb-2 text-sm font-semibold uppercase tracking-wide text-stone-500">Entries</h2>
        {entries.length === 0 && <p className="text-stone-500">No entries yet.</p>}
        <ul className="space-y-2">
          {entries.map((entry) => (
            <li key={entry.id}>
              <Link
                to={`/entries/${entry.id}`}
                className="block rounded-lg border border-stone-200 bg-white p-3 hover:border-stone-400"
              >
                <span className="flex items-center gap-2 text-sm font-medium">
                  {entry.entry_date} <StatusBadge status={entry.analysis_status} />
                </span>
                <p className="text-sm text-stone-600">{entry.preview}</p>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}
