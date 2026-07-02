import apiClient, { clearAuthToken, setAuthToken } from './apiClient'

const AUTH_USER_KEY = 'user'

export async function login({ email, password }) {
  const { data } = await apiClient.post('/auth/login', { email, password })
  setAuthToken(data.access_token)
  return data
}

export async function getCurrentUser() {
  const { data } = await apiClient.get('/auth/me')
  return data
}

export function storeAuthUser(user) {
  window.localStorage.setItem(AUTH_USER_KEY, JSON.stringify(user))
}

export function readStoredUser() {
  const rawUser = window.localStorage.getItem(AUTH_USER_KEY) || window.sessionStorage.getItem(AUTH_USER_KEY)
  if (!rawUser) return null

  try {
    return JSON.parse(rawUser)
  } catch {
    return null
  }
}

export function clearAuthSession() {
  clearAuthToken()
  window.localStorage.removeItem(AUTH_USER_KEY)
  window.sessionStorage.removeItem(AUTH_USER_KEY)
}
