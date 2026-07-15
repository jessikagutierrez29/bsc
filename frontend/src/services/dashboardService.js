import apiClient from './apiClient'

export async function getSummary() {
  const { data } = await apiClient.get('/dashboard/summary')
  return data
}

export async function getPerspectives() {
  const { data } = await apiClient.get('/dashboard/perspectives')
  return data
}

export async function getLeaders() {
  const { data } = await apiClient.get('/dashboard/leaders')
  return data
}

export async function getIndicatorsAtRisk() {
  const { data } = await apiClient.get('/dashboard/indicators-at-risk')
  return data
}

export async function getPendingFollowups() {
  const { data } = await apiClient.get('/dashboard/pending-followups')
  return data
}

export async function getTopPerformers(limit = 3) {
  const { data } = await apiClient.get('/dashboard/top-performers', { params: { limit } })
  return data
}

export async function getDashboardData() {
  const [summary, perspectives, leaders, indicatorsAtRisk, pendingFollowups] = await Promise.all([
    getSummary(),
    getPerspectives(),
    getLeaders(),
    getIndicatorsAtRisk(),
    getPendingFollowups(),
  ])

  return {
    summary,
    perspectives,
    leaders,
    indicatorsAtRisk,
    pendingFollowups,
  }
}
