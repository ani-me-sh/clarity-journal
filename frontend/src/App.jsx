import { useEffect, useState } from 'react'

export default function App() {
  const [health, setHealth] = useState({ status: 'checking…', db: 'checking…' })

  useEffect(() => {
    // Relative URL: the browser calls :5173, the Vite proxy forwards to FastAPI on :8000.
    // A 503 still has a JSON body ({status, db}), so read it either way.
    fetch('/api/health')
      .then((res) => res.json())
      .then(setHealth)
      .catch((err) => setHealth({ status: `unreachable (${err.message})`, db: '?' }))
  }, [])

  return (
    <main className="min-h-screen bg-stone-50 text-stone-800 grid place-items-center">
      <div className="rounded-xl border border-stone-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold">Clarity Journal</h1>
        <p className="mt-2 text-stone-600">
          API: <span className="font-mono font-medium">{health.status}</span>
        </p>
        <p className="text-stone-600">
          DB: <span className="font-mono font-medium">{health.db}</span>
        </p>
      </div>
    </main>
  )
}
