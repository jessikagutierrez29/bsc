export const indicators = [
  { name: 'Cumplimiento Presupuesto Anual', type: 'Estratégico', area: 'Financiera', owner: 'Andrés López', meta: '$48.000 M', result: '$43.680 M', progress: 91, status: 'En seguimiento', due: '30 Dic 2026' },
  { name: 'Satisfacción del Cliente', type: 'Específico', area: 'Comercial', owner: 'Laura Torres', meta: '92%', result: '88%', progress: 96, status: 'Cumplido', due: '15 Jun 2026' },
  { name: 'Rotación de Personal', type: 'Estratégico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '< 8%', result: '9,4%', progress: 72, status: 'En riesgo', due: '30 Jun 2026' },
  { name: 'Cumplimiento Plan de Capacitación', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '95%', result: '91%', progress: 96, status: 'Cumplido', due: '20 Jun 2026' },
  { name: 'Evaluación de Desempeño', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '90%', result: '79%', progress: 88, status: 'En seguimiento', due: '15 Jul 2026' },
  { name: 'Cobertura de Vacantes', type: 'Estratégico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '85%', result: '65%', progress: 76, status: 'En riesgo', due: '30 Jun 2026' },
  { name: 'Clima Organizacional', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '82%', result: '65%', progress: 79, status: 'En riesgo', due: '10 Jul 2026' },
  { name: 'Control de Ausentismo', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '< 4%', result: '4,8%', progress: 83, status: 'En seguimiento', due: '05 Jul 2026' },
  { name: 'Plan de Bienestar Laboral', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '90%', result: '83%', progress: 92, status: 'Cumplido', due: '25 Jun 2026' },
  { name: 'Cultura Organizacional', type: 'Específico', area: 'Talento Humano', owner: 'Diana Gómez', meta: '88%', result: '76%', progress: 86, status: 'En seguimiento', due: '18 Jul 2026' },
  { name: 'Tiempo de Respuesta PQRS', type: 'Estratégico', area: 'Operaciones', owner: 'María José Peña', meta: '< 3 días', result: '4,2 días', progress: 64, status: 'Vencido', due: '31 May 2026' },
  { name: 'Eficiencia Operativa', type: 'Específico', area: 'Operaciones', owner: 'María José Peña', meta: '90%', result: '82%', progress: 91, status: 'En seguimiento', due: '30 Jun 2026' },
  { name: 'Cumplimiento de Proyectos Estratégicos', type: 'Estratégico', area: 'Tecnología', owner: 'Carlos Ruiz', meta: '100%', result: '93%', progress: 93, status: 'En seguimiento', due: '25 Jun 2026' },
]

export const leaderRanking = [
  { name: 'Carlos Ruiz', area: 'Tecnología', value: 98 },
  { name: 'Diana Gómez', area: 'Talento Humano', value: 84 },
  { name: 'Andrés López', area: 'Financiera', value: 91 },
  { name: 'Laura Torres', area: 'Comercial', value: 88 },
]

export const areaPerformance = [
  { area: 'Talento Humano', value: 84 },
  { area: 'Tecnología', value: 98 },
  { area: 'Financiera', value: 91 },
  { area: 'Operaciones', value: 76 },
  { area: 'Comercial', value: 88 },
]

export const perspectiveData = [
  { name: 'Financiera', value: 28, color: '#08086B' },
  { name: 'Clientes', value: 24, color: '#818E53' },
  { name: 'Procesos Internos', value: 29, color: '#B5C187' },
  { name: 'Aprendizaje', value: 19, color: '#D7DEC0' },
]

export const evolutionData = [
  { month: 'Ene', value: 64 }, { month: 'Feb', value: 69 },
  { month: 'Mar', value: 72 }, { month: 'Abr', value: 78 },
  { month: 'May', value: 82 }, { month: 'Jun', value: 87 },
]

export const alerts = [
  { title: 'Tiempo de Respuesta PQRS', owner: 'María José Peña', type: 'Sin actualización', priority: 'Alta', date: 'Hoy, 08:30', tone: 'red' },
  { title: 'Rotación de Personal', owner: 'Diana Gómez', type: 'Bajo cumplimiento', priority: 'Alta', date: 'Hoy, 10:15', tone: 'amber' },
  { title: 'Cobertura de Vacantes', owner: 'Diana Gómez', type: 'Sin actualización', priority: 'Alta', date: 'Hoy, 12:00', tone: 'red' },
  { title: 'Clima Organizacional', owner: 'Diana Gómez', type: 'Próximo a vencer', priority: 'Media', date: 'Ayer, 15:40', tone: 'blue' },
  { title: 'Plan de Bienestar Laboral', owner: 'Diana Gómez', type: 'Objetivo alcanzado', priority: 'Informativa', date: 'Ayer, 09:20', tone: 'green' },
  { title: 'Eficiencia Operativa', owner: 'María José Peña', type: 'Próximo a vencer', priority: 'Media', date: 'Ayer, 16:20', tone: 'blue' },
  { title: 'Satisfacción del Cliente', owner: 'Laura Torres', type: 'Objetivo alcanzado', priority: 'Informativa', date: 'Ayer, 11:45', tone: 'green' },
  { title: 'Cumplimiento Presupuesto Anual', owner: 'Andrés López', type: 'Próximo a vencer', priority: 'Media', date: '02 Jun, 14:10', tone: 'blue' },
]

