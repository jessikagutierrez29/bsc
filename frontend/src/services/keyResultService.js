import apiClient from './apiClient'

export async function getKeyResults() {
  const { data } = await apiClient.get('/key-results/')
  return data
}

export async function createKeyResult(payload) {
  const { data } = await apiClient.post('/key-results/', payload)
  return data
}

export async function updateKeyResult(id, payload) {
  const { data } = await apiClient.put(`/key-results/${id}`, payload)
  return data
}

export async function deleteKeyResult(id) {
  const { data } = await apiClient.delete(`/key-results/${id}`)
  return data
}
