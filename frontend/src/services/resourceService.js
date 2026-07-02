import apiClient from './apiClient'

export async function getResources() {
  const { data } = await apiClient.get('/resources/')
  return data
}

export async function createResource(payload) {
  const { data } = await apiClient.post('/resources/', payload)
  return data
}

export async function updateResource(id, payload) {
  const { data } = await apiClient.put(`/resources/${id}`, payload)
  return data
}

export async function deleteResource(id) {
  const { data } = await apiClient.delete(`/resources/${id}`)
  return data
}
