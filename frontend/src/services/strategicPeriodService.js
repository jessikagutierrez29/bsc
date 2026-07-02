import apiClient from './apiClient'

export async function getStrategicPeriods() {
  const { data } = await apiClient.get('/strategic-periods/')
  return data
}

export async function createStrategicPeriod(payload) {
  const { data } = await apiClient.post('/strategic-periods/', payload)
  return data
}

export async function updateStrategicPeriod(id, payload) {
  const { data } = await apiClient.put(`/strategic-periods/${id}`, payload)
  return data
}

export async function deleteStrategicPeriod(id) {
  const { data } = await apiClient.delete(`/strategic-periods/${id}`)
  return data
}
