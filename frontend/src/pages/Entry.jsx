import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { api } from '../api/client.js'
import { Button, Card, ErrorBox } from '../components/ui.jsx'

export default function Entry() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [entry, setEntry] = useState(null)
  const [error, setError] = useState('')
  const [confirming, setConfirming] = useState(false)

  useEffect(() => {
    api(`/api/entries/${id}`)
      .then(setEntry)
      .catch((err) => setError(err.message))
  }, [id])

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
      <Card>
        <h1 className="mb-3 text-sm font-semibold uppercase tracking-wide text-stone-500">{entry.entry_date}</h1>
        <p className="whitespace-pre-wrap leading-relaxed">{entry.text}</p>
      </Card>
    </div>
  )
}
