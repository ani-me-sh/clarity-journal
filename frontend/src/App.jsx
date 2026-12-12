import { useEffect, useState } from 'react'

export default function App() {
  const [status, setStatus] = useState('checking…')

  useEffect(() => {
    // Relative URL: the browser calls :5173, the Vite proxy forwards to FastAPI on :8000.
    fetch('/api/health')
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(`HTTP ${res.status}`))))
      .then((data) => setStatus(data.status))
      .catch((err) => setStatus(`unreachable (${err.message})`))
  }, [])

  return (
    <main className="min-h-screen bg-stone-50 text-stone-800 grid place-items-center">
      <div className="rounded-xl border border-stone-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold">Clarity Journal</h1>
        <p className="mt-2 text-stone-600">
          API: <span className="font-mono font-medium">{status}</span>
        </p>
      </div>
    </main>
  )
}
