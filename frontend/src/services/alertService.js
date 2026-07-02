import apiClient from './apiClient'

export async function getAlerts() {
  const { data } = await apiClient.get('/alerts/')
  return data
}

export async function getOpenAlerts() {
  const { data } = await apiClient.get('/alerts/open')
  return data
}

export async function getAlertsByUser(userId) {
  const { data } = await apiClient.get(`/alerts/by-user/${userId}`)
  return data
}

export async function resolveAlert(id) {
  const { data } = await apiClient.post(`/alerts/${id}/resolve`)
  return data
}

export async function dismissAlert(id) {
  const { data } = await apiClient.post(`/alerts/${id}/dismiss`)
  return data
}

export async function generateAlerts() {
  const { data } = await apiClient.post('/alerts/generate')
  return data
}
