import apiClient from './apiClient'

export async function getIndicators() {
  const { data } = await apiClient.get('/indicators/')
  return data
}

export async function createIndicator(payload) {
  const { data } = await apiClient.post('/indicators/', payload)
  return data
}

export async function updateIndicator(id, payload) {
  const { data } = await apiClient.put(`/indicators/${id}`, payload)
  return data
}

export async function deleteIndicator(id) {
  const { data } = await apiClient.delete(`/indicators/${id}`)
  return data
}
