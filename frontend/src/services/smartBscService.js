import apiClient from './apiClient'

export async function getSmartKeyResult(keyResultId) {
  const { data } = await apiClient.get(`/smart-bsc/key-results/${keyResultId}`)
  return data
}
