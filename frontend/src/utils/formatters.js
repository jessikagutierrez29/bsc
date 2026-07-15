export function formatNumber(value) {
  if (value === null || value === undefined || value === '') return ''
  const numericValue = Number(value)
  if (!Number.isFinite(numericValue)) return String(value)
  return new Intl.NumberFormat('es-CO', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 20,
  }).format(numericValue)
}

export function formatDecimal(value) {
  if (value === null || value === undefined || value === '') return ''
  const numericValue = Number(value)
  if (!Number.isFinite(numericValue)) return String(value)
  return new Intl.NumberFormat('es-CO', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(numericValue)
}

export function formatPercentage(value) {
  const formattedValue = formatDecimal(value)
  return formattedValue ? `${formattedValue} %` : ''
}

export function formatCurrency(value) {
  if (value === null || value === undefined || value === '') return ''
  const numericValue = Number(value)
  if (!Number.isFinite(numericValue)) return String(value)
  return new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(numericValue)
}

export function formatMeta(value) {
  return formatNumber(value)
}

export function formatValueByType(value, valueType, customLabel = '') {
  if (value === null || value === undefined || value === '') return ''

  if (valueType === 'PERCENTAGE') return formatPercentage(value)
  if (valueType === 'CURRENCY') return formatCurrency(value)

  const formatted = formatNumber(value)
  if (!formatted) return ''

  const suffixByType = {
    HOURS: ' h',
    DAYS: ' días',
    UNITS: ' unidades',
    PEOPLE: ' personas',
    DOCUMENTS: ' documentos',
  }

  if (valueType === 'CUSTOM' && customLabel) return `${formatted} ${customLabel}`
  return `${formatted}${suffixByType[valueType] || ''}`
}
