import apiClient from './apiClient'

export async function getObjectives() {
  try {
    const { data } = await apiClient.get('/objectives/')
    return data
  } catch (error) {
    if (!isReadAvailabilityError(error)) throw error
    return []
  }
}

export async function createObjective(payload) {
  const { data } = await apiClient.post('/objectives/', payload)
  return data
}

export async function updateObjective(id, payload) {
  const { data } = await apiClient.put(`/objectives/${id}`, payload)
  return data
}

export async function deleteObjective(id) {
  const { data } = await apiClient.delete(`/objectives/${id}`)
  return data
}

function isReadAvailabilityError(error) {
  return !error?.status || error.status >= 500
}
