import apiClient from './apiClient'

export async function getPendingFollowups() {
  const { data } = await apiClient.get('/dashboard/pending-followups')
  return data
}

export async function submitFollowup(followupPeriodId, values, submittedBy, options = {}) {
  const { data } = await apiClient.post(`/followups/${followupPeriodId}/submit`, {
    values,
    comments: options.comments || null,
    evidence: options.evidence || null,
  }, {
    params: { submitted_by: submittedBy },
  })
  return data
}

export async function getFollowupHistory(indicatorId) {
  const { data } = await apiClient.get(`/followups/indicator/${indicatorId}/history`)
  return data
}
