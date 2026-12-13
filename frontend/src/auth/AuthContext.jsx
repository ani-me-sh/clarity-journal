import { createContext, useContext, useEffect, useState } from 'react'
import { api, refreshSession, setAccessToken, setOnAuthLost } from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    setOnAuthLost(() => setUser(null))
    // On page load there is no access token in memory. If the refresh cookie is still valid,
    // this gets a new access token and the user back: the session survives a reload.
    refreshSession()
      .then(setUser)
      .finally(() => setReady(true))
  }, [])

  async function login(email, password) {
    const data = await api('/api/auth/login', { method: 'POST', body: { email, password } })
    setAccessToken(data.access_token)
    setUser(data.user)
  }

  async function register(form) {
    await api('/api/auth/register', { method: 'POST', body: form })
    await login(form.email, form.password)
  }

  async function logout() {
    await api('/api/auth/logout', { method: 'POST' }).catch(() => {})
    setAccessToken(null)
    setUser(null)
  }

  async function logoutEverywhere() {
    await api('/api/auth/logout-all', { method: 'POST' }).catch(() => {})
    setAccessToken(null)
    setUser(null)
  }

  // React 19: a context object can be rendered directly as its provider.
  return (
    <AuthContext value={{ user, ready, login, register, logout, logoutEverywhere }}>{children}</AuthContext>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
