import axios from 'axios'

function normalizeApiBaseUrl(value) {
  const baseUrl = String(value || '').trim().replace(/\/+$/, '')
  if (!baseUrl) return 'http://localhost:8000/api/v1'
  if (baseUrl.endsWith('/api')) return `${baseUrl}/v1`
  return baseUrl.endsWith('/api/v1') ? baseUrl : `${baseUrl}/api/v1`
}

export const API_BASE_URL = normalizeApiBaseUrl(import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL)
export const AUTH_TOKEN_KEY = 'token'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export function getAuthToken() {
  return window.localStorage.getItem(AUTH_TOKEN_KEY) || window.sessionStorage.getItem(AUTH_TOKEN_KEY)
}

export function setAuthToken(token, storage = window.localStorage) {
  storage.setItem(AUTH_TOKEN_KEY, token)
}

export function clearAuthToken() {
  window.localStorage.removeItem(AUTH_TOKEN_KEY)
  window.sessionStorage.removeItem(AUTH_TOKEN_KEY)
}

apiClient.interceptors.request.use(config => {
  const token = getAuthToken()

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

apiClient.interceptors.response.use(
  response => response,
  error => {
    const status = error.response?.status
    const detail = error.response?.data?.detail
    const message = Array.isArray(detail)
      ? detail.map(item => item.msg).join(', ')
      : detail || error.message || 'Error de comunicacion con el servidor'

    if (status === 401) {
      clearAuthToken()
      window.dispatchEvent(new Event('bsc:unauthorized'))
    }

    return Promise.reject({
      status,
      message,
      data: error.response?.data,
      originalError: error,
    })
  },
)

export default apiClient
