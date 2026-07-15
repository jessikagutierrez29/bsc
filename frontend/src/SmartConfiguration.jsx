import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, CheckCircle2, Eye, Pencil, Plus, Star, Target, UserRound, Users } from 'lucide-react'
import { getCatalogs } from './services/catalogService'
import { getFollowupHistory } from './services/followupService'
import { createIndicator } from './services/indicatorService'
import { createIndicatorVariable, getIndicatorVariables } from './services/indicatorVariableService'
import { createKeyResult, getKeyResults } from './services/keyResultService'
import { createObjective, getObjectives, updateObjective } from './services/objectiveService'
import { getIndicators } from './services/indicatorService'
import { getPerspectives as getStrategicPerspectives } from './services/perspectiveService'
import { formatMeta, formatPercentage, formatValueByType } from './utils/formatters'

const statusStyle = {
  Cumplido: 'bg-green-50 text-green-700 border-green-100',
  'En riesgo': 'bg-amber-50 text-amber-700 border-amber-100',
  Vencido: 'bg-red-50 text-red-700 border-red-100',
  CONFIGURADO: 'bg-slate-50 text-slate-600 border-slate-100',
  FINALIZADO: 'bg-slate-100 text-slate-700 border-slate-200',
  Pendiente: 'bg-slate-50 text-slate-600 border-slate-100',
}

const valueTypeOptions = [
  { id: 'NUMBER', name: 'Número' },
  { id: 'PERCENTAGE', name: 'Porcentaje' },
  { id: 'CURRENCY', name: 'Moneda' },
  { id: 'HOURS', name: 'Horas' },
  { id: 'DAYS', name: 'Días' },
  { id: 'UNITS', name: 'Unidades' },
  { id: 'PEOPLE', name: 'Personas' },
  { id: 'DOCUMENTS', name: 'Documentos' },
  { id: 'CUSTOM', name: 'Personalizado' },
]

const targetDirectionOptions = [
  { id: 'GREATER_IS_BETTER', name: 'Mayor o igual que la meta' },
  { id: 'LESS_IS_BETTER', name: 'Menor o igual que la meta' },
  { id: 'EQUAL_TO_TARGET', name: 'Igual a la meta' },
]

export function SmartObjectivesPage({ mode = 'list' }) {
  const navigate = useNavigate()
  const { id } = useParams()
  const [state, setState] = useState({ loading: true, error: '', success: '', data: null })
  const [editing, setEditing] = useState(null)

  async function load(success = '') {
    setState(current => ({ ...current, loading: true, error: '', success: '' }))
    try {
      const data = await loadSmartData()
      setState({ loading: false, error: '', success, data })
    } catch (error) {
      setState(current => ({ ...current, loading: false, error: error.message || 'No fue posible cargar objetivos SMART.', success: '' }))
    }
  }

  useEffect(() => { load() }, [])

  async function saveObjective(form, objective = null) {
    const perspectiveId = objective?.perspective_id || state.data?.perspectives?.[0]?.id
    if (!perspectiveId) throw new Error('No existe una perspectiva base para asociar el objetivo SMART.')
    const responsibleUserId = toNullableNumber(form.responsible_user_id)
    const areaId = toNullableNumber(form.area_id)
    const payload = {
      perspective_id: perspectiveId,
      responsible_user_id: responsibleUserId,
      area_id: areaId,
      title: form.title.trim(),
      description: [`Tipo de objetivo: ${form.type}`, form.description?.trim()].filter(Boolean).join('\n'),
      status: form.status || null,
      start_date: form.start_date || null,
      end_date: form.end_date || null,
    }
    if (objective) await updateObjective(objective.id, payload)
    else await createObjective(payload)
    setEditing(null)
    await load(objective ? 'Objetivo SMART actualizado correctamente.' : 'Objetivo SMART creado correctamente.')
  }

  if (state.loading) return <DashboardLoading />
  if (state.error) return <DashboardError message={state.error} />

  const rows = buildSmartRows(state.data)
  const current = rows.find(item => String(item.id) === String(id))

  if (mode === 'detail') {
    if (!current) return <DashboardError message="No se encontró el objetivo SMART solicitado." />
    return <ObjectiveDetail objective={current} success={state.success} editing={editing} onEdit={setEditing} onSave={saveObjective} onBack={() => navigate('/configuracion/objetivos-smart')} onCreateKr={() => navigate(`/configuracion/objetivos-smart/${current.id}/kr/nuevo`)} />
  }

  return <>
    <PageIntro eyebrow="Configuración" title="Objetivos SMART" description="Configura la estrategia organizacional mediante objetivos SMART y sus resultados clave." action={<button type="button" onClick={() => setEditing({})} className="btn-primary"><Plus size={16} /> Crear Objetivo SMART</button>} />
    <SupportAccess />
    {state.success && <Success message={state.success} />}
    {editing && <ObjectiveForm objective={editing.id ? editing : null} catalogs={state.data.catalogs} onCancel={() => setEditing(null)} onSubmit={saveObjective} />}
    <ObjectivesTable rows={rows} onView={row => navigate(`/configuracion/objetivos-smart/${row.id}`)} onEdit={row => setEditing(row.raw)} />
  </>
}

export function SmartKrCreatePage() {
  const navigate = useNavigate()
  const { id } = useParams()
  const [state, setState] = useState({ loading: true, error: '', objective: null, catalogs: null })
  const [form, setForm] = useState({
    title: '',
    target_date: '',
    description: '',
    target_value: '',
    periodicity_id: '',
    formula_expression: '',
    value_type: 'NUMBER',
    value_type_label: '',
    target_direction: 'GREATER_IS_BETTER',
  })
  const [periodTargets, setPeriodTargets] = useState([])
  const [variables, setVariables] = useState([newVariable()])
  const formulaInputRef = useRef(null)
  const [saving, setSaving] = useState(false)
  const [savingMessage, setSavingMessage] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  useEffect(() => {
    let mounted = true

    async function load() {
      setState({ loading: true, error: '', objective: null, catalogs: null })
      try {
        const [catalogs, objectives] = await Promise.all([getCatalogs(), getObjectives()])
        const objective = objectives.find(item => String(item.id) === String(id))
        if (!objective) throw new Error('No se encontró el objetivo SMART.')
        if (!mounted) return
        setState({ loading: false, error: '', objective, catalogs })
        setForm(current => ({
          ...current,
          periodicity_id: current.periodicity_id || catalogs.periodicities?.[0]?.id || '',
          target_date: current.target_date || objective.end_date || '',
          value_type: current.value_type || 'NUMBER',
        }))
      } catch (requestError) {
        if (!mounted) return
        setState({ loading: false, error: requestError.message || 'No fue posible cargar la configuración del objetivo.', objective: null, catalogs: null })
      }
    }

    load()
    return () => { mounted = false }
  }, [id])

  const periodicity = (state.catalogs?.periodicities || []).find(item => String(item.id) === String(form.periodicity_id))
  const periodTargetsState = getPeriodTargetsState({
    startDate: state.objective?.start_date,
    endDate: form.target_date,
    periodicityName: periodicity?.name,
  })
  const periodTargetsStateKey = periodTargetsState.rows.map(target => `${target.period_start}-${target.period_end}`).join('|')

  useEffect(() => {
    if (!periodTargetsState.ready) {
      setPeriodTargets([])
      return
    }

    setPeriodTargets(current => periodTargetsState.rows.map(target => {
      const existing = current.find(item => item.period_start === target.period_start && item.period_end === target.period_end)
      return existing ? { ...target, target_value: existing.target_value } : target
    }))
  }, [periodTargetsState.ready, periodTargetsStateKey])

  function updatePeriodTargetDependencies(field, value) {
    const nextForm = { ...form, [field]: value }
    const nextPeriodicity = (state.catalogs?.periodicities || []).find(item => String(item.id) === String(nextForm.periodicity_id))
    const nextState = getPeriodTargetsState({
      startDate: state.objective?.start_date,
      endDate: nextForm.target_date,
      periodicityName: nextPeriodicity?.name,
    })
    const hasCapturedTargets = periodTargets.some(target => target.target_value !== '' && target.target_value !== null && target.target_value !== undefined)
    const currentKeys = periodTargets.map(target => `${target.period_start}-${target.period_end}`).join('|')
    const nextKeys = nextState.rows.map(target => `${target.period_start}-${target.period_end}`).join('|')

    if (hasCapturedTargets && currentKeys && currentKeys !== nextKeys) {
      const confirmed = window.confirm('Cambiar la periodicidad o la Fecha Objetivo del KR regenerará las metas por período y puede reemplazar valores ya diligenciados. ¿Deseas continuar?')
      if (!confirmed) return
    }

    setForm(nextForm)
  }

  function applyGeneralTargetToAllPeriods() {
    if (form.target_value === '') return
    setPeriodTargets(current => current.map(item => ({ ...item, target_value: form.target_value })))
  }

  function clearPeriodTargets() {
    setPeriodTargets(current => current.map(item => ({ ...item, target_value: '' })))
  }

  function insertFormulaToken(token) {
    insertTokenAtCursor(formulaInputRef, token, value => setForm(current => ({ ...current, formula_expression: value })), form.formula_expression)
  }

  async function submit(event) {
    event.preventDefault()
    if (saving) return
    if (!state.objective || !state.catalogs) return
    if (!form.title.trim()) return setError('El nombre del KR es obligatorio.')
    if (!state.objective.responsible_user_id) return setError('El objetivo SMART debe tener un líder responsable antes de crear KR / indicador.')
    if (!state.objective.area_id) return setError('El objetivo SMART debe tener un área responsable antes de crear KR / indicador.')
    if (!state.objective.start_date) return setError('El objetivo SMART debe tener fecha de inicio para generar seguimientos.')
    if (!form.target_date) return setError('La fecha objetivo es obligatoria.')
    if (form.target_value === '') return setError('La meta es obligatoria.')
    if (!form.periodicity_id) return setError('La periodicidad es obligatoria.')
    if (!form.value_type) return setError('El tipo de valor es obligatorio.')
    if (!form.target_direction) return setError('La regla de evaluación de la meta es obligatoria.')
    if (form.value_type === 'CUSTOM' && !form.value_type_label.trim()) return setError('Debe indicar una etiqueta para el tipo de valor personalizado.')
    if (!form.formula_expression.trim()) return setError('La fórmula es obligatoria.')
    if (!state.catalogs.indicatorTypes?.length) return setError('No hay tipos de indicador disponibles para configurar el KR.')
    if (variables.some(variable => !variable.name.trim() || !variable.variable_type_id)) return setError('Complete nombre y tipo de todas las variables requeridas.')
    const formulaValidation = validateFormulaExpression(form.formula_expression, variables)
    if (formulaValidation.invalidTokens.length) return setError(`La fórmula contiene variables inexistentes: ${formulaValidation.invalidTokens.join(', ')}.`)
    if (!formulaValidation.usedCodes.length) return setError('La fórmula debe utilizar al menos una variable.')
    if (formulaValidation.unusedCodes.length) return setError(`Existen variables creadas que no se usan en la fórmula: ${formulaValidation.unusedCodes.join(', ')}.`)
    setSaving(true)
    setSavingMessage('Creando KR...')
    setError('')
    setSuccess('')
    let completed = false
    let createdKeyResult = null
    let createdIndicator = null
    try {
      createdKeyResult = await createKeyResult({
        objective_id: Number(id),
        title: form.title.trim(),
        target_date: form.target_date || null,
        description: form.description.trim() || null,
      })
      setSavingMessage('Creando indicador...')
      createdIndicator = await createIndicator({
        key_result_id: createdKeyResult.id,
        assigned_user_id: state.objective.responsible_user_id,
        name: form.title.trim(),
        indicator_type_id: state.catalogs.indicatorTypes[0].id,
        periodicity_id: form.periodicity_id,
        formula_expression: normalizeFormula(form.formula_expression, variables),
        target_value: Number(form.target_value),
        value_type: form.value_type,
        value_type_label: form.value_type === 'CUSTOM' ? form.value_type_label.trim() : null,
        target_direction: form.target_direction,
        start_date: state.objective.start_date || null,
        end_date: form.target_date || null,
        description: form.description.trim() || 'Indicador configurado desde la creación del KR.',
        allow_multiple_submissions: true,
        is_active: true,
        period_targets: periodTargets.map(target => ({
          period_name: target.period_name,
          period_start: target.period_start,
          period_end: target.period_end,
          target_value: target.target_value === '' ? null : Number(target.target_value),
        })),
      })
      setSavingMessage('Guardando variables...')
      for (const variable of variables) {
        await createIndicatorVariable({
          indicator_id: createdIndicator.id,
          code: variableCode(variable.name),
          name: variable.name.trim(),
          description: null,
          variable_type_id: variable.variable_type_id,
          default_value: null,
          is_required: true,
        })
      }
      setSuccess('KR e indicador creados correctamente.')
      setSavingMessage('Finalizando...')
      completed = true
      window.setTimeout(() => {
        navigate(`/configuracion/objetivos-smart/${id}/kr/${createdKeyResult.id}`, {
          replace: true,
          state: { success: 'KR e indicador creados correctamente.' },
        })
      }, 500)
    } catch (requestError) {
      if (!createdKeyResult) {
        setError(requestError.message || 'No fue posible crear el KR.')
      } else if (!createdIndicator) {
        setError(requestError.message || `El KR fue creado, pero ocurrió un error al crear el indicador.`)
      } else {
        setError(requestError.message || 'El indicador fue creado, pero no fue posible guardar las variables.')
      }
    } finally {
      if (!completed) {
        setSaving(false)
        setSavingMessage('')
      }
    }
  }

  if (state.loading) return <DashboardLoading />
  if (state.error) return <DashboardError message={state.error} />

  const objective = state.objective
  const catalogs = state.catalogs
  const responsibleUser = findById(catalogs.users || [], objective.responsible_user_id)
  const area = findById(catalogs.areas || [], objective.area_id)

  return <>
    <button onClick={() => navigate(`/configuracion/objetivos-smart/${id}`)} className="mb-5 inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Volver al objetivo</button>
    <PageIntro eyebrow="Objetivo SMART" title="Crear KR / Indicador" description="Configura en un solo paso el KR, su indicador principal, variables y seguimientos." />
    <form onSubmit={submit} className="card-pad mx-auto max-w-[1220px] !p-4 sm:!p-5 lg:!p-6">
      {success && <Success message={success} />}
      <div className="mb-5 rounded-2xl border border-slate-200/80 bg-[#F8F9F5] px-4 py-4 sm:px-5">
        <div className="mb-3">
          <h3 className="section-title">Detalle del Objetivo SMART</h3>
        </div>
        <div className="grid gap-x-8 gap-y-3 sm:grid-cols-2">
          <FactPair label="Objetivo SMART" value={objective.title} />
          <FactPair label="Líder responsable" value={responsibleUser?.name || 'No definido'} />
          <FactPair label="Área responsable" value={area?.name || 'No definida'} />
          <FactPair label="Fecha de inicio" value={formatDate(objective.start_date)} />
        </div>
      </div>
      <div className="grid gap-3.5 md:grid-cols-2">
        <label className="md:col-span-2"><span className="label">Nombre KR</span><input className="field" value={form.title} onChange={event => setForm(current => ({ ...current, title: event.target.value }))} /></label>
        <label><span className="label">Meta</span><input type="number" step="any" className="field" value={form.target_value} onChange={event => setForm(current => ({ ...current, target_value: event.target.value }))} /></label>
        <Select label="Tipo de valor" value={form.value_type} options={valueTypeOptions} onChange={value => setForm(current => ({ ...current, value_type: value, value_type_label: value === 'CUSTOM' ? current.value_type_label : '' }))} />
        <Select label="Regla de evaluación" value={form.target_direction} options={targetDirectionOptions} onChange={value => setForm(current => ({ ...current, target_direction: value }))} />
        {form.value_type === 'CUSTOM' && <label><span className="label">Etiqueta personalizada</span><input className="field" value={form.value_type_label} onChange={event => setForm(current => ({ ...current, value_type_label: event.target.value }))} placeholder="Ej. contratos, tickets, licencias" /></label>}
        <Select label="Periodicidad" value={form.periodicity_id} options={catalogs.periodicities || []} onChange={value => updatePeriodTargetDependencies('periodicity_id', value)} />
        <label><span className="label">Fecha Objetivo del KR</span><input type="date" className="field" value={form.target_date} onChange={event => updatePeriodTargetDependencies('target_date', event.target.value)} /></label>
        <label className="md:col-span-2"><span className="label">Descripción</span><textarea rows={3} className="field min-h-[92px] resize-none overflow-hidden" value={form.description} onInput={event => autoResizeTextarea(event.currentTarget)} onChange={event => setForm(current => ({ ...current, description: event.target.value }))} /></label>
      </div>
      <PeriodTargetsEditor
        rows={periodTargets}
        status={periodTargetsState}
        valueType={form.value_type}
        valueTypeLabel={form.value_type_label}
        onApplyGeneral={applyGeneralTargetToAllPeriods}
        onClear={clearPeriodTargets}
        onChange={(index, value) => setPeriodTargets(current => current.map((item, itemIndex) => itemIndex === index ? { ...item, target_value: value } : item))}
      />
      <div className="mt-5 space-y-3">
        <ChartHeader title="Variables" subtitle="Define las variables requeridas por la fórmula del KR / indicador." action={<button type="button" onClick={() => setVariables(current => [...current, newVariable()])} className="btn-ghost !px-3 !py-2"><Plus size={14} /> Agregar variable</button>} />
        {variables.map((variable, index) => <div key={variable.localId} className="rounded-xl border border-slate-200 p-3.5 sm:p-4">
          <div className="grid gap-3.5 md:grid-cols-2">
            <label><span className="label">Nombre de la variable</span><input className="field" value={variable.name} onChange={event => setVariables(current => current.map((item, itemIndex) => itemIndex === index ? { ...item, name: event.target.value } : item))} /></label>
            <Select label="Tipo de variable" value={variable.variable_type_id} options={catalogs.variableTypes || []} onChange={value => setVariables(current => current.map((item, itemIndex) => itemIndex === index ? { ...item, variable_type_id: value } : item))} />
          </div>
          {variables.length > 1 && <button type="button" onClick={() => setVariables(current => current.filter((_, itemIndex) => itemIndex !== index))} className="mt-3 text-xs font-bold text-red-600">Eliminar variable</button>}
        </div>)}
      </div>
      <FormulaBuilder
        formulaRef={formulaInputRef}
        value={form.formula_expression}
        onChange={value => setForm(current => ({ ...current, formula_expression: value }))}
        variables={variables}
        onInsertToken={insertFormulaToken}
      />
      {error && <ErrorBox message={error} />}
      <div className="mt-5 flex justify-end"><button type="submit" disabled={saving} className="btn-primary disabled:opacity-50">{saving ? (savingMessage || 'Creando KR...') : 'Crear KR / Indicador'}</button></div>
    </form>
  </>
}

export function SmartKrDetailPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { id, krId } = useParams()
  const [state, setState] = useState({ loading: true, error: '', success: '', data: null })

  async function load(success = '') {
    setState(current => ({ ...current, loading: true, error: '', success: '' }))
    try {
      const data = await loadSmartData()
      setState({ loading: false, error: '', success, data })
    } catch (error) {
      setState(current => ({ ...current, loading: false, error: error.message || 'No fue posible cargar el KR.', success: '' }))
    }
  }

  useEffect(() => { load(location.state?.success || '') }, [krId])

  if (state.loading) return <DashboardLoading />
  if (state.error) return <DashboardError message={state.error} />

  const objective = buildSmartRows(state.data).find(item => String(item.id) === String(id))
  const kr = objective?.keyResults.find(item => String(item.id) === String(krId))
  if (!objective || !kr) return <DashboardError message="No se encontró el KR solicitado." />

  return <>
    <button onClick={() => navigate(`/configuracion/objetivos-smart/${id}`)} className="mb-5 inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Volver al objetivo</button>
    <PageIntro eyebrow="KR / Indicador" title={kr.title} description={kr.description || 'Detalle funcional del KR tratado como indicador medible.'} />
    {state.success && <Success message={state.success} />}
    <section className="card-pad mb-6">
      <ChartHeader title="Detalle KR / Indicador" subtitle="Meta, responsable, periodicidad, fórmula, variables y cumplimiento." action={null} />
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Summary label="Meta" value={kr.meta} />
        <Summary label="Tipo de valor" value={kr.valueTypeLabel} />
        <Summary label="Responsable" value={kr.owner} />
        <Summary label="Periodicidad" value={kr.periodicity} />
        <Summary label="Estado" value={kr.statusLabel} />
        <Summary label="Cumplimiento" value={kr.compliance !== null ? formatPercentage(kr.compliance) : 'Pendiente'} />
        <Summary label="Fecha objetivo" value={formatDate(kr.targetDate)} />
        <Summary label="Variables" value={kr.variables.length} />
        <Summary label="Objetivo SMART" value={objective.title} />
      </div>
      <div className="mt-5 rounded-xl bg-slate-50 p-4"><p className="label">Fórmula</p><p className="mt-2 break-words font-mono text-sm font-semibold text-navy">{kr.formula}</p></div>
    </section>
    <PeriodTargetsReadOnly rows={kr.periodTargets} />
    {!kr.measurement && <div className="mb-6 rounded-2xl border border-amber-100 bg-amber-50 p-5 text-sm font-semibold text-amber-800">Este KR no tiene medición asociada. En el flujo SMART actual, el KR y el indicador deben crearse en un solo paso.</div>}
    <HistoryTable rows={kr.history.map(item => ({ ...item, krTitle: kr.title }))} />
  </>
}

function ObjectiveDetail({ objective, success, editing, onEdit, onSave, onBack, onCreateKr }) {
  return <>
    <button onClick={onBack} className="mb-5 inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Volver a objetivos SMART</button>
    <PageIntro
      eyebrow="Objetivo SMART"
      title={objective.title}
      description={objective.description || 'Detalle funcional del objetivo SMART y sus KR asociados.'}
      action={<button type="button" onClick={() => onEdit(objective.raw)} className="btn-ghost !px-3 !py-2"><Pencil size={14} /> Editar objetivo</button>}
    />
    {success && <Success message={success} />}
    {editing && <ObjectiveForm objective={editing.id ? editing : null} catalogs={objective.catalogs} onCancel={() => onEdit(null)} onSubmit={onSave} />}
    <section className="card-pad mb-6">
      <ChartHeader title="Resumen del objetivo" subtitle="Contexto general, responsable, fechas y cumplimiento." action={null} />
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Summary label="Tipo" value={objective.type} />
        <Summary label="Líder responsable" value={objective.owner} />
        <Summary label="Área responsable" value={objective.area} />
        <Summary label="Estado" value={objective.statusLabel} />
        <Summary label="Cumplimiento" value={objective.compliance !== null ? formatPercentage(objective.compliance) : 'Pendiente'} />
        <Summary label="Fecha inicio" value={formatDate(objective.startDate)} />
        <Summary label="Fecha fin" value={formatDate(objective.endDate)} />
        <Summary label="KR asociados" value={objective.keyResults.length} />
      </div>
    </section>
    <div className="mb-6 flex justify-end">
      <button type="button" onClick={onCreateKr} className="btn-primary"><Plus size={16} /> Crear KR / Indicador</button>
    </div>
    <KrTable objective={objective} />
    <HistoryTable rows={objective.keyResults.flatMap(row => row.history.map(item => ({ ...item, krTitle: row.title })))} />
  </>
}

async function loadSmartData() {
  const [catalogs, perspectives, objectives, keyResults, indicators, variables] = await Promise.all([
    getCatalogs(),
    getStrategicPerspectives(),
    getObjectives(),
    getKeyResults(),
    getIndicators(),
    getIndicatorVariables(),
  ])
  const histories = {}
  await Promise.all(indicators.map(async indicator => {
    try { histories[indicator.id] = await getFollowupHistory(indicator.id) } catch { histories[indicator.id] = [] }
  }))
  return { catalogs, perspectives, objectives, keyResults, indicators, variables, histories }
}

function ObjectivesTable({ rows, onView, onEdit }) {
  return <div className="card overflow-hidden">
    <div className="thin-scrollbar overflow-x-auto">
      <table className="w-full min-w-[1080px] text-left">
        <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400">
          <tr>
            <th className="p-4">Objetivo SMART</th>
            <th className="p-4">Tipo</th>
            <th className="p-4">Líder</th>
            <th className="p-4">Área</th>
            <th className="p-4">Periodo</th>
            <th className="p-4">KR</th>
            <th className="p-4">Cumplimiento</th>
            <th className="p-4">Estado</th>
            <th className="p-4">Acciones</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.length ? rows.map(row => <tr key={row.id} onClick={() => onView(row)} className="cursor-pointer hover:bg-slate-50">
            <td className="p-4">
              <p className="text-sm font-bold text-slate-700">{row.title}</p>
              <p className="text-[11px] text-slate-400">{row.description || 'Sin descripción'}</p>
            </td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.type}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.owner}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.area}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{formatDate(row.startDate)} - {formatDate(row.endDate)}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.keyResults.length}</td>
            <td className="p-4">{row.compliance !== null ? <ProgressValue value={row.compliance} /> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td>
            <td className="p-4"><StatusBadge status={row.statusLabel} /></td>
            <td className="p-4">
              <div className="flex gap-2">
                <button type="button" onClick={event => { event.stopPropagation(); onEdit(row) }} className="rounded-lg border border-slate-200 px-3 py-2 text-[11px] font-bold text-slate-600 hover:border-gen hover:text-gen">Editar</button>
              </div>
            </td>
          </tr>) : <tr><td colSpan="9" className="p-8 text-center text-sm font-medium text-slate-400">No hay objetivos SMART registrados.</td></tr>}
        </tbody>
      </table>
    </div>
  </div>
}

function SupportAccess() {
  const navigate = useNavigate()
  const items = [
    { title: 'Áreas', description: 'Estructura responsable de la estrategia.', icon: Users, to: '/configuracion/areas' },
    { title: 'Líderes', description: 'Responsables y roles de seguimiento.', icon: UserRound, to: '/configuracion/lideres' },
  ]
  return <div className="mb-6 grid gap-4 md:grid-cols-2">{items.map(item => <button key={item.title} type="button" onClick={() => navigate(item.to)} className="card p-5 text-left transition hover:-translate-y-0.5 hover:shadow-lg"><span className="mb-4 grid h-10 w-10 place-items-center rounded-xl bg-gen/10 text-gen"><item.icon size={18} /></span><h3 className="section-title">{item.title}</h3><p className="mt-2 text-sm leading-6 text-slate-500">{item.description}</p></button>)}</div>
}

function ObjectiveForm({ objective, catalogs, onCancel, onSubmit }) {
  const leaderOptions = (catalogs?.users || []).filter(user => user.role === 'LEADER')
  const areaOptions = catalogs?.areas || []
  const [form, setForm] = useState({ title: objective?.title || '', type: getObjectiveType(objective), status: objective?.status || 'ACTIVE', start_date: objective?.start_date || '', end_date: objective?.end_date || '', description: cleanObjectiveDescription(objective), responsible_user_id: objective?.responsible_user_id || '', area_id: objective?.area_id || '' })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const filteredLeaderOptions = filterUsersByArea(leaderOptions, form.area_id, form.responsible_user_id)

  useEffect(() => {
    if (!shouldKeepLeaderSelection(form.responsible_user_id, leaderOptions, form.area_id)) {
      setForm(current => current.responsible_user_id ? { ...current, responsible_user_id: '' } : current)
    }
  }, [form.area_id])

  async function submit(event) {
    event.preventDefault()
    if (!form.title.trim()) return setError('El nombre del objetivo SMART es obligatorio.')
    if (!form.area_id) return setError('El área responsable es obligatoria.')
    if (!form.responsible_user_id) return setError('El líder responsable es obligatorio.')
    if (form.start_date && form.end_date && form.end_date < form.start_date) return setError('La fecha fin no puede ser anterior a la fecha inicio.')
    setSaving(true)
    setError('')
    try {
      await onSubmit(form, objective)
    } catch (requestError) {
      setError(requestError.message || 'No fue posible guardar el objetivo SMART.')
    } finally {
      setSaving(false)
    }
  }

  return <form onSubmit={submit} className="card-pad mb-6">
      <ChartHeader title={objective ? 'Editar Objetivo SMART' : 'Crear Objetivo SMART'} subtitle="Define objetivo, fechas, área y líder responsable." action={null} />
    <div className="grid gap-4 md:grid-cols-2">
      <label className="md:col-span-2"><span className="label">Nombre del objetivo SMART</span><input className="field" value={form.title} onChange={event => setForm(current => ({ ...current, title: event.target.value }))} /></label>
      <Select label="Tipo de objetivo" value={form.type} options={[{ id: 'Estratégico', name: 'Estratégico' }, { id: 'Táctico', name: 'Táctico' }, { id: 'Operativo', name: 'Operativo' }]} onChange={value => setForm(current => ({ ...current, type: value }))} />
      <Select label="Estado" value={form.status} options={[{ id: 'ACTIVE', name: 'Activo' }, { id: 'IN_PROGRESS', name: 'En progreso' }, { id: 'COMPLETED', name: 'Completado' }, { id: 'ON_HOLD', name: 'En pausa' }]} onChange={value => setForm(current => ({ ...current, status: value }))} />
      <Select label="Área responsable" value={form.area_id} options={areaOptions} onChange={value => setForm(current => ({ ...current, area_id: value }))} />
      <Select label="Líder responsable" value={form.responsible_user_id} options={filteredLeaderOptions} onChange={value => setForm(current => ({ ...current, responsible_user_id: value }))} />
      <label><span className="label">Fecha inicio</span><input type="date" className="field" value={form.start_date} onChange={event => setForm(current => ({ ...current, start_date: event.target.value }))} /></label>
      <label><span className="label">Fecha fin</span><input type="date" className="field" value={form.end_date} onChange={event => setForm(current => ({ ...current, end_date: event.target.value }))} /></label>
      <label className="md:col-span-2"><span className="label">Descripción</span><textarea className="field min-h-28 resize-none" value={form.description} onChange={event => setForm(current => ({ ...current, description: event.target.value }))} /></label>
    </div>
    {error && <ErrorBox message={error} />}
    <div className="mt-6 flex flex-col-reverse gap-2 border-t border-slate-100 pt-5 sm:flex-row sm:justify-end"><button type="button" onClick={onCancel} className="btn-ghost">Cancelar</button><button type="submit" disabled={saving} className="btn-primary disabled:opacity-50">{saving ? 'Guardando...' : objective ? 'Guardar cambios' : 'Crear objetivo'}</button></div>
  </form>
}

function KrTable({ objective }) {
  const navigate = useNavigate()

  return <div className="card mb-6 overflow-hidden">
    <div className="border-b border-slate-100 p-5">
      <h3 className="section-title">KR / Indicadores asociados</h3>
      <p className="section-kicker mt-1">Cada KR se configura y mide como un único indicador.</p>
    </div>
    <div className="thin-scrollbar overflow-x-auto">
      <table className="w-full min-w-[1220px] text-left">
        <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400">
          <tr>
            <th className="p-4">Nombre KR</th>
            <th className="p-4">Meta</th>
            <th className="p-4">Responsable</th>
            <th className="p-4">Periodicidad</th>
            <th className="p-4">Fórmula</th>
            <th className="p-4">Variables</th>
            <th className="p-4">Cumplimiento</th>
            <th className="p-4">Estado</th>
            <th className="p-4">Acciones</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {objective.keyResults.length ? objective.keyResults.map(row => <tr key={row.id} className="hover:bg-slate-50">
            <td className="p-4">
              <p className="text-sm font-bold text-slate-700">{row.title}</p>
              <p className="text-[11px] text-slate-400">{row.description || 'Sin descripción'}</p>
            </td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.meta}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.owner}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.periodicity}</td>
            <td className="max-w-[220px] p-4 font-mono text-[11px] font-semibold text-slate-500">{row.formula}</td>
            <td className="p-4 text-xs font-semibold text-slate-500">{row.variables.length ? row.variables.map(item => item.name).join(', ') : 'Sin variables'}</td>
            <td className="p-4">{row.compliance !== null ? <ProgressValue value={row.compliance} /> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td>
            <td className="p-4"><StatusBadge status={row.statusLabel} /></td>
            <td className="p-4">
              <button type="button" onClick={() => navigate(`/configuracion/objetivos-smart/${objective.id}/kr/${row.id}`)} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">Ver detalle KR</button>
            </td>
          </tr>) : <tr><td colSpan="9" className="p-8 text-center text-sm font-medium text-slate-400">Este objetivo aún no tiene KR asociados.</td></tr>}
        </tbody>
      </table>
    </div>
  </div>
}

function FormulaBuilder({ formulaRef, value, onChange, variables, onInsertToken }) {
  const availableVariables = buildVariableDescriptors(variables)
  const operators = [' + ', ' - ', ' * ', ' / ', '(', ')']

  return <div className="mt-5 space-y-3 rounded-2xl border border-slate-200 p-4 sm:p-5">
    <ChartHeader title="Fórmula" subtitle="Construye la fórmula usando las variables ya definidas." action={null} />
    <div>
      <p className="label mb-2">Variables disponibles</p>
      <div className="flex flex-wrap gap-2">
        {availableVariables.length ? availableVariables.map(variable => <button key={variable.localId} type="button" onClick={() => onInsertToken(variable.code)} className="rounded-full border border-gen/20 bg-gen/5 px-3 py-1.5 text-xs font-bold text-gen hover:bg-gen hover:text-white">{variable.code}</button>) : <span className="text-xs font-semibold text-slate-400">Define variables para habilitar el editor asistido.</span>}
      </div>
    </div>
    <div>
      <p className="label mb-2">Operadores rápidos</p>
      <div className="flex flex-wrap gap-2">
        {operators.map(operator => <button key={operator} type="button" onClick={() => onInsertToken(operator)} className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-bold text-slate-600 hover:border-gen hover:text-gen">{operator.trim() || operator}</button>)}
      </div>
    </div>
    <label className="block">
      <span className="label">Editor de fórmula</span>
      <textarea
        ref={formulaRef}
        className="field mt-2 min-h-[136px] resize-none font-mono"
        value={value}
        onChange={event => onChange(event.target.value)}
        placeholder="(ventas / meta) * 100"
      />
    </label>
  </div>
}

function buildSmartRows(data) {
  const indicatorsByKr = data.indicators.reduce((acc, indicator) => {
    if (!acc[indicator.key_result_id]) acc[indicator.key_result_id] = []
    acc[indicator.key_result_id].push(indicator)
    return acc
  }, {})
  return data.objectives.map(objective => {
    const objectiveKeyResults = data.keyResults
      .filter(row => String(row.objective_id) === String(objective.id))
      .filter(kr => !isDuplicatedObjectiveKr(kr, data.keyResults, indicatorsByKr))
    const objectiveOwner = findById(data.catalogs.users || [], objective.responsible_user_id)
    const objectiveArea = findById(data.catalogs.areas || [], objective.area_id)
    const keyResults = objectiveKeyResults.map(kr => mapKr(kr, indicatorsByKr[kr.id] || [], data, objectiveOwner, objectiveArea))
    const measured = keyResults.filter(kr => kr.compliance !== null)
    const compliance = measured.length ? Math.round(measured.reduce((sum, kr) => sum + kr.compliance, 0) / measured.length) : null
    const primary = keyResults.find(kr => kr.owner !== 'Sin responsable') || keyResults[0]
    return {
      id: objective.id,
      raw: objective,
      catalogs: data.catalogs,
      title: objective.title,
      description: cleanObjectiveDescription(objective),
      type: getObjectiveType(objective),
      owner: objectiveOwner?.name || primary?.owner || 'Sin responsable',
      area: objectiveArea?.name || primary?.area || 'Sin área',
      statusLabel: mapStatus(objective.status, compliance, keyResults.length),
      compliance,
      startDate: objective.start_date || primary?.startDate || '',
      endDate: objective.end_date || primary?.endDate || primary?.targetDate || '',
      keyResults,
    }
  }).sort((a, b) => a.title.localeCompare(b.title))
}

function isDuplicatedObjectiveKr(currentKr, allKeyResults, indicatorsByKr = {}) {
  const currentTitle = normalizeComparableText(currentKr?.title)
  if (!currentTitle) return false

  const currentIndicators = indicatorsByKr[currentKr.id] || []
  const hasIndicatorWithSameTitle = currentIndicators.some(indicator => normalizeComparableText(indicator?.name) === currentTitle)
  if (!hasIndicatorWithSameTitle) return false

  return allKeyResults.some(otherKr =>
    otherKr.id !== currentKr.id
    && String(otherKr.objective_id) === String(currentKr.objective_id)
    && /^KR\s+\d+$/i.test(String(otherKr.title || '').trim())
    && normalizeComparableText(otherKr.description) === currentTitle
  )
}

function normalizeComparableText(value) {
  return String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim()
}

function mapKr(kr, measurements, data, objectiveOwner = null, objectiveArea = null) {
  const primaryMeasurement = [...measurements].sort((left, right) => Number(right.id) - Number(left.id))[0] || null
  const mapped = primaryMeasurement ? [mapMeasurement(primaryMeasurement, data)] : []
  const primary = mapped[0]
  const measured = mapped.filter(item => item.progress !== null)
  return {
    id: kr.id,
    title: kr.title,
    description: kr.description,
    targetDate: kr.target_date,
    meta: primary?.meta || 'Sin meta',
    owner: objectiveOwner?.name || primary?.owner || 'Sin responsable',
    area: objectiveArea?.name || primary?.area || 'Sin área',
    responsible_user_id: objectiveOwner?.id || primary?.assigned_user_id || null,
    area_id: objectiveArea?.id || null,
    periodicity: primary?.periodicity || 'Sin periodicidad',
    formula: primary?.formula || 'Sin fórmula',
    valueType: primary?.valueType || 'NUMBER',
    valueTypeLabel: primary?.valueTypeLabel || 'Número',
    variables: primary ? data.variables.filter(variable => String(variable.indicator_id) === String(primary.id)) : [],
    periodTargets: primary?.followups?.map(followup => ({
      period_name: followup.period_name,
      period_start: followup.period_start,
      period_end: followup.period_end,
      target_value: followup.period_target_value,
      target_value_used: followup.target_value_used,
      is_overachieved: followup.is_overachieved,
      result: followup.result,
      compliance: followup.compliance,
      status: followup.result_status || followup.status,
      valueType: primary?.valueType || 'NUMBER',
      valueTypeLabel: primary?.valueTypeLabel || 'Número',
    })) || [],
    compliance: measured.length ? Math.round(measured.reduce((sum, item) => sum + item.progress, 0) / measured.length) : null,
    statusLabel: primary?.measurementStatus || primary?.status || 'Pendiente',
    measurement: primaryMeasurement,
    history: primaryMeasurement ? (data.histories[primaryMeasurement.id] || []) : [],
  }
}

function mapMeasurement(item, data) {
  const user = data.catalogs.users?.find(row => String(row.id) === String(item.assigned_user_id))
  const area = data.catalogs.areas?.find(row => String(row.id) === String(user?.area_id))
  const periodicity = data.catalogs.periodicities?.find(row => String(row.id) === String(item.periodicity_id))
  const history = data.histories[item.id] || []
  const latest = history[0]
  const progress = latest?.compliance !== undefined && latest?.compliance !== null ? normalizePercent(latest.compliance) : null
  return {
    id: item.id,
    assigned_user_id: item.assigned_user_id,
    owner: user?.name || `Usuario #${item.assigned_user_id}`,
    area: area?.name || 'Sin área',
    periodicity: periodicity?.name || `#${item.periodicity_id}`,
    meta: item.target_value === null || item.target_value === undefined || item.target_value === '' ? 'Sin meta' : formatValueByType(item.target_value, item.value_type, item.value_type_label),
    formula: item.formula_expression || 'Sin fórmula',
    progress,
    followups: item.period_targets || [],
    valueType: item.value_type || 'NUMBER',
    valueTypeLabel: getValueTypeLabel(item.value_type, item.value_type_label),
    measurementStatus: progress === null ? null : progress >= 90 ? 'Cumplido' : progress >= 75 ? 'En riesgo' : 'Vencido',
    status: item.is_active ? 'CONFIGURADO' : 'FINALIZADO',
  }
}

function HistoryTable({ rows }) {
  const shown = rows.slice(0, 6)
  return <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Histórico resumido</h3><p className="section-kicker mt-1">Últimos resultados registrados.</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[860px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">KR</th><th className="p-4">Periodo</th><th className="p-4">Meta evaluada</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Fecha</th></tr></thead><tbody className="divide-y divide-slate-100">{shown.length ? shown.map((item, index) => <tr key={`${item.krTitle}-${index}`}><td className="p-4 text-sm font-bold text-slate-700">{item.krTitle}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.period_name || 'Sin periodo'}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.target_value_used !== null && item.target_value_used !== undefined ? formatValueByType(item.target_value_used, item.valueType, item.valueTypeLabel) : 'Meta general'} </td><td className="p-4 text-xs font-semibold text-slate-500">{item.result !== null && item.result !== undefined ? formatValueByType(item.result, item.valueType, item.valueTypeLabel) : 'Sin dato'}</td><td className="p-4"><div className="flex items-center gap-2 text-xs font-bold text-slate-700"><span>{item.compliance === null || item.compliance === undefined ? 'Sin dato' : formatPercentage(normalizePercent(item.compliance))}</span>{item.is_overachieved && <OverachievementBadge />}</div></td><td className="p-4 text-xs font-semibold text-slate-500">{formatDate(item.submitted_at)}</td></tr>) : <tr><td colSpan="6" className="p-8 text-center text-sm font-medium text-slate-400">No hay histórico registrado.</td></tr>}</tbody></table></div></div>
}

function PeriodTargetsEditor({ rows, status, valueType, valueTypeLabel, onApplyGeneral, onClear, onChange }) {
  return <section className="mt-5">
    <ChartHeader title="Metas por período" subtitle="Si una meta queda vacía, el seguimiento usará la Meta General del KR." action={rows.length ? <div className="flex gap-2"><button type="button" onClick={onApplyGeneral} className="btn-ghost !px-3 !py-2">Aplicar Meta General a todos</button><button type="button" onClick={onClear} className="btn-ghost !px-3 !py-2">Limpiar metas por período</button></div> : null} />
    <div className="overflow-x-auto rounded-2xl border border-slate-200">
      <table className="w-full min-w-[880px] text-left xl:min-w-0">
        <tbody className="bg-white">
          {rows.length ? <>
            <tr className="bg-slate-50/80 text-[10px] uppercase tracking-wider text-slate-400">
              {rows.map(row => <th key={`${row.period_start}-${row.period_end}`} className="min-w-[132px] px-3 py-3 text-center">{row.period_name}</th>)}
            </tr>
            <tr className="divide-x divide-slate-100">
              {rows.map((row, index) => <td key={`${row.period_start}-${row.period_end}`} className="px-3 py-3 align-top">
                <input type="number" step="any" className="field !min-w-0 !py-2.5 text-center" value={row.target_value} onChange={event => onChange(index, event.target.value)} placeholder={placeholderByValueType(valueType, valueTypeLabel)} />
              </td>)}
            </tr>
          </> : <tr><td colSpan="1" className="px-4 py-6 text-sm font-medium text-slate-400">{status?.message || 'Selecciona la periodicidad y la Fecha Objetivo del KR para generar las metas por período.'}</td></tr>}
        </tbody>
      </table>
    </div>
  </section>
}

function PeriodTargetsReadOnly({ rows }) {
  if (!rows?.length) return null

  return <section className="card overflow-hidden mb-6">
    <div className="border-b border-slate-100 p-5">
      <h3 className="section-title">Metas por período</h3>
      <p className="section-kicker mt-1">Referencia operativa adicional a la Meta General del KR.</p>
    </div>
    <div className="thin-scrollbar overflow-x-auto">
      <table className="w-full min-w-[720px] text-left">
        <tbody>
          <tr className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400">
            {rows.map(row => <th key={`${row.period_start}-${row.period_end}`} className="p-4 text-center">{row.period_name}</th>)}
          </tr>
          <tr className="divide-x divide-slate-100">
            {rows.map(row => <td key={`${row.period_start}-${row.period_end}`} className="p-4 text-center text-xs font-semibold text-slate-500">{row.target_value !== null && row.target_value !== undefined ? formatValueByType(row.target_value, row.valueType, row.valueTypeLabel) : 'Usa Meta General'}</td>)}
          </tr>
        </tbody>
      </table>
    </div>
  </section>
}

function PageIntro({ eyebrow, title, description, action }) {
  return <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end"><div><p className="mb-1 text-[11px] font-bold uppercase tracking-[.16em] text-gen">{eyebrow}</p><h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-[28px]">{title}</h2>{description && <p className="mt-2 max-w-3xl text-sm font-medium leading-6 text-slate-500">{description}</p>}</div>{action}</div>
}

function ChartHeader({ title, subtitle, action }) {
  return <div className="mb-5 flex items-start justify-between gap-3"><div><h3 className="section-title">{title}</h3><p className="section-kicker mt-1">{subtitle}</p></div>{action}</div>
}

function Summary({ label, value }) {
  return <div className="rounded-xl bg-white p-4"><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{label}</p><p className="mt-1 text-sm font-bold text-slate-700">{value}</p></div>
}

function FactPair({ label, value }) {
  return <div className="min-w-0">
    <p className="text-[10px] font-bold uppercase tracking-[.14em] text-slate-400">{label}</p>
    <p className="mt-1 text-sm font-bold text-slate-800">{value}</p>
  </div>
}

function ProgressValue({ value }) {
  return <div className="flex w-36 items-center gap-3"><div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100"><div className={`h-full rounded-full ${value < 75 ? 'bg-red-500' : value < 90 ? 'bg-amber-500' : 'bg-gen'}`} style={{ width: `${Math.min(value, 100)}%` }} /></div><span className="text-xs font-bold text-slate-700">{formatPercentage(value)}</span></div>
}

function StatusBadge({ status }) {
  return <span className={`inline-flex whitespace-nowrap rounded-full border px-2.5 py-1 text-[10px] font-bold ${statusStyle[status] || statusStyle.Pendiente}`}>{status}</span>
}

function DashboardLoading() {
  return <div className="grid gap-4 md:grid-cols-3">{[1, 2, 3].map(item => <div key={item} className="card h-32 animate-pulse bg-slate-100" />)}</div>
}

function DashboardError({ message }) {
  return <div className="rounded-2xl border border-red-100 bg-red-50 p-5 text-sm font-semibold text-red-700">{message}</div>
}

function Select({ label, value, options, onChange }) {
  function parseValue(rawValue) {
    if (rawValue === '') return ''
    const sampleId = options.find(option => option?.id !== undefined)?.id
    return typeof sampleId === 'number' ? Number(rawValue) : rawValue
  }

  return <label><span className="label">{label}</span><select className="field" value={value} onChange={event => onChange(parseValue(event.target.value))}><option value="">Seleccione...</option>{options.map(option => <option key={option.id} value={option.id}>{option.name || option.title || `#${option.id}`}</option>)}</select></label>
}

function Success({ message }) { return <div className="mb-5 rounded-xl border border-green-100 bg-green-50 px-4 py-3 text-sm font-semibold text-green-700">{message}</div> }
function ErrorBox({ message }) { return <div className="mt-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">{message}</div> }
function OverachievementBadge() { return <span className="inline-flex items-center gap-1 rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[10px] font-bold text-amber-700"><Star size={11} fill="currentColor" /> Sobrecumplido</span> }

function autoResizeTextarea(element) {
  if (!element) return
  element.style.height = 'auto'
  element.style.height = `${element.scrollHeight}px`
}

function formatDate(value) {
  if (!value) return 'Sin fecha'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' })
}

function normalizePercent(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return 0
  return Math.max(0, Math.min(100, Math.round(number)))
}

function toNullableNumber(value) {
  if (value === '' || value === null || value === undefined) return null
  const normalized = Number(value)
  return Number.isFinite(normalized) ? normalized : null
}

function getObjectiveType(objective) {
  const type = String(objective?.description || '').match(/Tipo de objetivo:\s*(Estratégico|Estrategico|Específico|Especifico|Táctico|Tactico|Operativo)/i)?.[1]
  if (!type) return 'Estratégico'
  const normalized = type.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  if (normalized.includes('especifico')) return 'Específico'
  if (normalized.includes('tactico')) return 'Táctico'
  if (normalized.includes('operativo')) return 'Operativo'
  return 'Estratégico'
}

function cleanObjectiveDescription(objective) {
  return String(objective?.description || '').replace(/Tipo de objetivo:\s*(Estratégico|Estrategico|Específico|Especifico|Táctico|Tactico|Operativo)\s*/i, '').trim()
}

function mapStatus(status, compliance, krCount) {
  if (status === 'CLOSED') return 'FINALIZADO'
  if (!krCount) return 'Pendiente'
  if (compliance === null) return 'CONFIGURADO'
  if (compliance >= 90) return 'Cumplido'
  if (compliance >= 75) return 'En riesgo'
  return 'Vencido'
}

function newVariable() {
  return { localId: `${Date.now()}-${Math.random()}`, name: '', variable_type_id: '' }
}

function variableCode(value) {
  return String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9_]/g, '_').replace(/_+/g, '_').replace(/^_+|_+$/g, '').replace(/^\d+/, '')
}

function normalizeFormula(formula, variables) {
  return variables.reduce((current, variable) => {
    const code = variableCode(variable.name)
    return current.replace(new RegExp(`\\b${escapeRegExp(variable.name)}\\b`, 'g'), code)
  }, formula)
}

function buildVariableDescriptors(variables) {
  return variables.map(variable => ({ ...variable, code: variableCode(variable.name) })).filter(variable => variable.code)
}

function extractFormulaTokens(formula) {
  return Array.from(new Set(String(formula || '').match(/\b[a-zA-Z_][a-zA-Z0-9_]*\b/g) || []))
}

function validateFormulaExpression(formula, variables) {
  const descriptors = buildVariableDescriptors(variables)
  const validCodes = new Set(descriptors.map(variable => variable.code))
  const tokens = extractFormulaTokens(formula)
  const invalidTokens = tokens.filter(token => !validCodes.has(variableCode(token)))
  const usedCodes = descriptors.map(variable => variable.code).filter(code => tokens.some(token => variableCode(token) === code))
  const unusedCodes = descriptors.map(variable => variable.code).filter(code => !usedCodes.includes(code))
  return { invalidTokens, usedCodes, unusedCodes }
}

function insertTokenAtCursor(inputRef, token, onChange, currentValue) {
  const input = inputRef.current
  if (!input) {
    onChange(`${currentValue || ''}${token}`)
    return
  }

  const start = input.selectionStart ?? String(currentValue || '').length
  const end = input.selectionEnd ?? start
  const nextValue = `${currentValue.slice(0, start)}${token}${currentValue.slice(end)}`
  onChange(nextValue)

  requestAnimationFrame(() => {
    input.focus()
    const cursor = start + token.length
    input.setSelectionRange(cursor, cursor)
  })
}

function escapeRegExp(value) {
  return String(value).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function filterUsersByArea(users, areaId, selectedUserId = '') {
  if (!areaId) return users
  const filtered = users.filter(user => String(user.area_id) === String(areaId) || String(user.id) === String(selectedUserId))
  return filtered.length ? filtered : users
}

function shouldKeepLeaderSelection(selectedUserId, users, areaId) {
  if (!selectedUserId) return false
  return filterUsersByArea(users, areaId, selectedUserId).some(user => String(user.id) === String(selectedUserId))
}

function getMeasurementResponsibleOptions(kr, users) {
  if (kr.responsible_user_id) {
    return users.filter(user => String(user.id) === String(kr.responsible_user_id))
  }
  if (kr.area_id) {
    return filterUsersByArea(users, kr.area_id)
  }
  return users
}

function buildPeriodTargets({ startDate, endDate, periodicityName }) {
  const start = parseDateOnly(startDate)
  const end = parseDateOnly(endDate)
  const normalized = normalizePeriodicity(periodicityName)

  if (!start || !end || start > end) return []

  if (normalized === 'MONTHLY') return buildMonthlyTargets(start, end, 1)
  if (normalized === 'BIMONTHLY') return buildMonthlyTargets(start, end, 2)
  if (normalized === 'QUARTERLY') return buildQuarterlyTargets(start, end)
  if (normalized === 'SEMIANNUAL') return buildMonthlyTargets(start, end, 6)
  if (normalized === 'ANNUAL') {
    return [{
      period_name: 'Año',
      period_start: toIsoDate(start),
      period_end: toIsoDate(end),
      target_value: '',
    }]
  }

  return []
}

function getPeriodTargetsState({ startDate, endDate, periodicityName }) {
  if (!periodicityName || !endDate) {
    return {
      ready: false,
      rows: [],
      message: 'Selecciona la periodicidad y la Fecha Objetivo del KR para generar las metas por período.',
    }
  }

  const start = parseDateOnly(startDate)
  const end = parseDateOnly(endDate)

  if (!start) {
    return {
      ready: false,
      rows: [],
      message: 'No existe una fecha de inicio válida para generar las metas por período.',
    }
  }

  if (!end) {
    return {
      ready: false,
      rows: [],
      message: 'La Fecha Objetivo del KR no es válida.',
    }
  }

  if (end < start) {
    return {
      ready: false,
      rows: [],
      message: 'La Fecha Objetivo del KR debe ser posterior a la fecha de inicio.',
    }
  }

  return {
    ready: true,
    rows: buildPeriodTargets({ startDate, endDate, periodicityName }),
    message: '',
  }
}

function getValueTypeLabel(valueType, customLabel = '') {
  if (valueType === 'CUSTOM' && customLabel) return customLabel
  return valueTypeOptions.find(option => option.id === valueType)?.name || 'Número'
}

function placeholderByValueType(valueType, customLabel = '') {
  if (valueType === 'PERCENTAGE') return '0 %'
  if (valueType === 'CURRENCY') return '$ 0'
  return getValueTypeLabel(valueType, customLabel) === 'Número' ? '0' : getValueTypeLabel(valueType, customLabel)
}

function buildMonthlyTargets(start, end, monthStep) {
  const rows = []
  let cursor = new Date(start.getFullYear(), start.getMonth(), 1)

  while (cursor <= end) {
    const blockStart = new Date(Math.max(cursor.getTime(), start.getTime()))
    const rawEnd = new Date(cursor.getFullYear(), cursor.getMonth() + monthStep, 0)
    const blockEnd = new Date(Math.min(rawEnd.getTime(), end.getTime()))
    rows.push({
      period_name: buildMonthLabel(blockStart, blockEnd),
      period_start: toIsoDate(blockStart),
      period_end: toIsoDate(blockEnd),
      target_value: '',
    })
    cursor = new Date(blockEnd.getFullYear(), blockEnd.getMonth(), blockEnd.getDate() + 1)
  }

  return rows
}

function buildQuarterlyTargets(start, end) {
  const rows = []
  let cursor = new Date(start)

  while (cursor <= end) {
    const quarterStartMonth = Math.floor(cursor.getMonth() / 3) * 3
    const quarterEnd = new Date(cursor.getFullYear(), quarterStartMonth + 3, 0)
    const blockEnd = new Date(Math.min(quarterEnd.getTime(), end.getTime()))
    rows.push({
      period_name: buildMonthLabel(cursor, blockEnd),
      period_start: toIsoDate(cursor),
      period_end: toIsoDate(blockEnd),
      target_value: '',
    })
    cursor = new Date(blockEnd.getFullYear(), blockEnd.getMonth(), blockEnd.getDate() + 1)
  }

  return rows
}

function buildMonthLabel(start, end) {
  const startMonth = shortMonthName(start)
  const endMonth = shortMonthName(end)
  if (start.getMonth() === end.getMonth() && start.getFullYear() === end.getFullYear()) return startMonth
  return `${startMonth} - ${endMonth}`
}

function shortMonthName(value) {
  return value.toLocaleDateString('es-CO', { month: 'short' })
    .replace('.', '')
    .replace(/^./, char => char.toUpperCase())
}

function normalizePeriodicity(value) {
  const normalized = String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .toUpperCase()
  const aliases = {
    MENSUAL: 'MONTHLY',
    BIMESTRAL: 'BIMONTHLY',
    TRIMESTRAL: 'QUARTERLY',
    SEMESTRAL: 'SEMIANNUAL',
    ANUAL: 'ANNUAL',
    ANUALMENTE: 'ANNUAL',
  }
  return aliases[normalized] || normalized
}

function parseDateOnly(value) {
  if (!value) return null
  const date = new Date(`${value}T00:00:00`)
  return Number.isNaN(date.getTime()) ? null : date
}

function toIsoDate(value) {
  return `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, '0')}-${String(value.getDate()).padStart(2, '0')}`
}

function findById(rows, id) {
  return rows.find(row => String(row.id) === String(id))
}

