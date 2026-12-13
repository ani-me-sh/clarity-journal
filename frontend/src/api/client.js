// Every API call goes through here: relative /api URLs, JSON in/out, the Bearer token, errors.
// The access token lives only in this module's memory. The refresh token is an httpOnly cookie
// that JavaScript can't see; the browser sends it to /api/auth/* by itself.
let accessToken = null
export const setAccessToken = (token) => {
  accessToken = token
}

let onAuthLost = () => {}
export const setOnAuthLost = (fn) => {
  onAuthLost = fn
}

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

// These endpoints answer 401 for reasons a refresh can't fix (wrong password, no session).
const NO_REFRESH = ['/api/auth/login', '/api/auth/register', '/api/auth/refresh', '/api/auth/logout']

let refreshing = null

// Ask for a new access token using the cookie. If several requests get 401 at the same time,
// they all wait for this one shared request: two refreshes with the same cookie would look
// like token theft to the server (the second one reuses an already-rotated token).
export function refreshSession() {
  if (!refreshing) {
    refreshing = fetch('/api/auth/refresh', { method: 'POST' })
      .then(async (res) => {
        if (!res.ok) return null
        const data = await res.json()
        accessToken = data.access_token
        return data.user
      })
      .catch(() => null)
      .finally(() => {
        refreshing = null
      })
  }
  return refreshing
}

export async function api(path, { method = 'GET', body, retried = false } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`

  const res = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  })

  if (res.status === 401 && !retried && !NO_REFRESH.includes(path)) {
    // Access token expired: refresh once, then repeat the original request once.
    const user = await refreshSession()
    if (user) return api(path, { method, body, retried: true })
    accessToken = null
    onAuthLost()
  }
  if (res.status === 204) return null
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new ApiError(res.status, errorMessage(data, res.status))
  return data
}

function errorMessage(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  // FastAPI validation errors (422) are a list of {loc, msg}.
  if (Array.isArray(detail)) return detail.map((d) => `${d.loc?.at(-1)}: ${d.msg}`).join('; ')
  return `Request failed (${status})`
}
