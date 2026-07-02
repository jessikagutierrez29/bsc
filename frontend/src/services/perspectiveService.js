import apiClient from './apiClient'

export async function getPerspectives() {
  const { data } = await apiClient.get('/perspectives/')
  return data
}

export async function createPerspective(payload) {
  const { data } = await apiClient.post('/perspectives/', payload)
  return data
}

export async function updatePerspective(id, payload) {
  const { data } = await apiClient.put(`/perspectives/${id}`, payload)
  return data
}

export async function deletePerspective(id) {
  const { data } = await apiClient.delete(`/perspectives/${id}`)
  return data
}
