import apiClient from './apiClient'

export async function getIndicatorVariables() {
  const { data } = await apiClient.get('/indicator-variables/')
  return data
}

export async function createIndicatorVariable(payload) {
  const { data } = await apiClient.post('/indicator-variables/', payload)
  return data
}

export async function updateIndicatorVariable(id, payload) {
  const { data } = await apiClient.put(`/indicator-variables/${id}`, payload)
  return data
}

export async function deleteIndicatorVariable(id) {
  const { data } = await apiClient.delete(`/indicator-variables/${id}`)
  return data
}
