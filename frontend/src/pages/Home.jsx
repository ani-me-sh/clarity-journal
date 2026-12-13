import { useAuth } from '../auth/AuthContext.jsx'
import { Card } from '../components/ui.jsx'

export default function Home() {
  const { user } = useAuth()

  return (
    <Card>
      <h1 className="text-xl font-semibold">Hi, {user.display_name}</h1>
      <p className="mt-2 text-stone-600">
        You're logged in as <span className="font-mono">{user.email}</span> ({user.timezone}).
      </p>
      <p className="mt-1 text-sm text-stone-500">
        This page is protected: without a valid token, the app sends you to /login.
      </p>
    </Card>
  )
}
