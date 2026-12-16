import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { api } from '../api/client.js'
import AnalysisView from '../components/AnalysisView.jsx'
import { Button, Card, ErrorBox } from '../components/ui.jsx'

export default function Entry() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [entry, setEntry] = useState(null)
  const [error, setError] = useState('')
  const [confirming, setConfirming] = useState(false)

  const status = entry?.analysis_status

  useEffect(() => {
    api(`/api/entries/${id}`)
      .then(setEntry)
      .catch((err) => setError(err.message))
  }, [id])

  // Poll while the worker has the job: the request that saved the entry returned long ago.
  useEffect(() => {
    if (status !== 'queued' && status !== 'running') return
    const timer = setTimeout(() => {
      api(`/api/entries/${id}`)
        .then(setEntry)
        .catch((err) => setError(err.message))
    }, 2000)
    return () => clearTimeout(timer)
  }, [id, status, entry])

  async function onRetry() {
    try {
      setEntry(await api(`/api/entries/${id}/analyze`, { method: 'POST' }))
    } catch (err) {
      setError(err.message)
    }
  }

  async function onDelete() {
    try {
      await api(`/api/entries/${id}`, { method: 'DELETE' })
      navigate('/', { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }

  if (error) return <ErrorBox error={error} />
  if (!entry) return <p className="text-stone-500">Loading…</p>

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <Link to="/" className="text-sm text-stone-500 hover:underline">
          ← All entries
        </Link>
        {confirming ? (
          <span className="flex gap-2">
            <Button variant="danger" onClick={onDelete}>
              Yes, delete
            </Button>
            <Button variant="ghost" onClick={() => setConfirming(false)}>
              Cancel
            </Button>
          </span>
        ) : (
          <Button variant="danger" onClick={() => setConfirming(true)}>
            Delete
          </Button>
        )}
      </div>
      <h1 className="text-sm font-semibold uppercase tracking-wide text-stone-500">{entry.entry_date}</h1>
      {/* Side by side: what you wrote, and what the model made of it. */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="mb-3 text-xs font-semibold uppercase tracking-wide text-stone-500">Your words</h2>
          <p className="whitespace-pre-wrap leading-relaxed">{entry.text}</p>
        </Card>
        <Card>
          <h2 className="mb-3 text-xs font-semibold uppercase tracking-wide text-stone-500">Analysis</h2>
          <AnalysisView entry={entry} onRetry={onRetry} />
        </Card>
      </div>
    </div>
  )
}
