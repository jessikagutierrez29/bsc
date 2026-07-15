import apiClient from './apiClient'

export async function getKeyResults() {
  try {
    const { data } = await apiClient.get('/key-results/')
    return data
  } catch (error) {
    if (!isReadAvailabilityError(error)) throw error
    return getKeyResultsFromMeasurements()
  }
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

async function getKeyResultsFromMeasurements() {
  const { data } = await apiClient.get('/indicators/')
  const ids = Array.from(new Set(data.map(item => item.key_result_id).filter(Boolean)))
  return ids.map(id => ({
    id,
    objective_id: null,
    title: `KR #${id}`,
    description: null,
    target_date: null,
    weight_percentage: null,
  }))
}

function isReadAvailabilityError(error) {
  return !error?.status || error.status >= 500
}
