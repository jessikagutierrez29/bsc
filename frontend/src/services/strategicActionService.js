import apiClient from './apiClient'

export async function getStrategicActions() {
  const { data } = await apiClient.get('/strategic-actions/')
  return data
}

export async function getOverdueStrategicActions() {
  const { data } = await apiClient.get('/strategic-actions/overdue')
  return data
}

export async function createStrategicAction(payload) {
  const { data } = await apiClient.post('/strategic-actions/', payload)
  return data
}

export async function updateStrategicAction(id, payload) {
  const { data } = await apiClient.put(`/strategic-actions/${id}`, payload)
  return data
}

export async function deleteStrategicAction(id) {
  const { data } = await apiClient.delete(`/strategic-actions/${id}`)
  return data
}
