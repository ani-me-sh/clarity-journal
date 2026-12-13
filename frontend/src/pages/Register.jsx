import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router'
import { useAuth } from '../auth/AuthContext.jsx'
import { Button, Card, ErrorBox, Field } from '../components/ui.jsx'

export default function Register() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', password: '', display_name: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/" replace />

  const update = (key) => (event) => setForm({ ...form, [key]: event.target.value })

  async function onSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      // The browser knows the user's IANA timezone; the API uses it to decide what "today" is.
      const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone
      await register({ ...form, timezone })
      navigate('/', { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-stone-50 px-4">
      <Card className="w-full max-w-sm">
        <h1 className="mb-4 text-xl font-semibold">Create account</h1>
        <form onSubmit={onSubmit} className="space-y-3">
          <Field label="Name" required value={form.display_name} onChange={update('display_name')} />
          <Field label="Email" type="email" required value={form.email} onChange={update('email')} />
          <Field
            label="Password (8+ characters)"
            type="password"
            required
            minLength={8}
            value={form.password}
            onChange={update('password')}
          />
          <ErrorBox error={error} />
          <Button type="submit" disabled={busy} className="w-full">
            {busy ? 'Creating…' : 'Create account'}
          </Button>
        </form>
        <p className="mt-4 text-sm text-stone-500">
          Have an account?{' '}
          <Link to="/login" className="underline">
            Log in
          </Link>
        </p>
      </Card>
    </main>
  )
}
