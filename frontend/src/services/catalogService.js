import apiClient from './apiClient'

export async function getAreas() {
  const { data } = await apiClient.get('/areas/')
  return data
}

export const createArea = payload => mutateCatalog('post', '/areas/', payload)
export const updateArea = (id, payload) => mutateCatalog('put', `/areas/${id}`, payload)
export const deleteArea = id => mutateCatalog('delete', `/areas/${id}`)

export async function getUsers() {
  const { data } = await apiClient.get('/users/')
  return data
}

export const createUser = payload => mutateCatalog('post', '/users/', payload)
export const updateUser = (id, payload) => mutateCatalog('put', `/users/${id}`, payload)
export const deleteUser = id => mutateCatalog('delete', `/users/${id}`)

export async function getIndicatorTypes() {
  const { data } = await apiClient.get('/indicator-types/')
  return data
}

export const createIndicatorType = payload => mutateCatalog('post', '/indicator-types/', payload)
export const updateIndicatorType = (id, payload) => mutateCatalog('put', `/indicator-types/${id}`, payload)
export const deleteIndicatorType = id => mutateCatalog('delete', `/indicator-types/${id}`)

export async function getVariableTypes() {
  const { data } = await apiClient.get('/variable-types/')
  return data
}

export const createVariableType = payload => mutateCatalog('post', '/variable-types/', payload)
export const updateVariableType = (id, payload) => mutateCatalog('put', `/variable-types/${id}`, payload)
export const deleteVariableType = id => mutateCatalog('delete', `/variable-types/${id}`)

export async function getPeriodicities() {
  const { data } = await apiClient.get('/periodicities/')
  return data
}

export const createPeriodicity = payload => mutateCatalog('post', '/periodicities/', payload)
export const updatePeriodicity = (id, payload) => mutateCatalog('put', `/periodicities/${id}`, payload)
export const deletePeriodicity = id => mutateCatalog('delete', `/periodicities/${id}`)

export async function getCatalogs() {
  const [areas, users, indicatorTypes, variableTypes, periodicities] = await Promise.all([
    getAreas(),
    getUsers(),
    getIndicatorTypes(),
    getVariableTypes(),
    getPeriodicities(),
  ])

  return {
    areas,
    users,
    indicatorTypes,
    variableTypes,
    periodicities,
  }
}

async function mutateCatalog(method, url, payload) {
  const { data } = await apiClient.request({ method, url, data: payload })
  return data
}
