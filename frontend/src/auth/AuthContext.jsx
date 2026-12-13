import { createContext, useContext, useEffect, useState } from 'react'
import { api, clearToken, getToken, setOnUnauthorized, setToken } from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    setOnUnauthorized(() => setUser(null))
    // On page load: if a token is stored, ask the API who we are.
    if (!getToken()) {
      setReady(true)
      return
    }
    api('/api/me')
      .then(setUser)
      .catch(() => clearToken())
      .finally(() => setReady(true))
  }, [])

  async function login(email, password) {
    const { access_token } = await api('/api/auth/login', { method: 'POST', body: { email, password } })
    setToken(access_token)
    setUser(await api('/api/me'))
  }

  async function register(form) {
    await api('/api/auth/register', { method: 'POST', body: form })
    await login(form.email, form.password)
  }

  function logout() {
    clearToken()
    setUser(null)
  }

  // React 19: a context object can be rendered directly as its provider.
  return <AuthContext value={{ user, ready, login, register, logout }}>{children}</AuthContext>
}

export function useAuth() {
  return useContext(AuthContext)
}
