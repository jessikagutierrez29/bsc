import apiClient from './apiClient'

export async function getResourceGaps() {
  const { data } = await apiClient.get('/resource-gaps/')
  return data
}

export async function getOpenResourceGaps() {
  const { data } = await apiClient.get('/resource-gaps/open')
  return data
}

export async function createResourceGap(payload) {
  const { data } = await apiClient.post('/resource-gaps/', payload)
  return data
}

export async function updateResourceGap(id, payload) {
  const { data } = await apiClient.put(`/resource-gaps/${id}`, payload)
  return data
}

export async function deleteResourceGap(id) {
  const { data } = await apiClient.delete(`/resource-gaps/${id}`)
  return data
}
