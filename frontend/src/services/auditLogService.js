import apiClient from './apiClient'

export async function getAuditLogs() {
  const { data } = await apiClient.get('/audit-logs/')
  return data
}
