import { useEffect, useState } from 'react'
import { NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import {
  AlertCircle, ArrowLeft, ArrowRight, BarChart3, Bell, BookOpen, Check,
  CheckCircle2, ChevronDown, ChevronRight, CircleGauge, Clock3, FileBarChart,
  FileText, Flag, LayoutDashboard, LogOut, Menu, MoreHorizontal, Paperclip, Pencil,
  Plus, Search, Settings, ShieldAlert, Sparkles, Target, TrendingUp, Upload,
  UserRound, Users, XCircle, Zap,
} from 'lucide-react'
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { IsotipoGenBlanco, LogoGenBlanco, LogoGenVerde } from './assets/logos'
import Watermark from './components/Watermark'
import { alerts, evolutionData, indicators } from './data'

const managerNavItems = [
  { label: 'Resumen Ejecutivo', icon: LayoutDashboard, to: '/' },
  { label: 'Indicadores Estratégicos', icon: Target, to: '/indicadores' },
  { label: 'Cumplimiento', icon: CheckCircle2, to: '/cumplimiento' },
  { label: 'Alertas', icon: Bell, to: '/alertas', badge: 17 },
  { label: 'Reportes', icon: FileBarChart, to: '/reportes' },
  { label: 'Vista por Líder', icon: Users, to: '/vista-lider' },
  { label: 'Administración', icon: Settings, to: '/administracion' },
]

const leaderNavItems = [
  { label: 'Mis Indicadores', icon: Target, to: '/mis-indicadores' },
  { label: 'Crear Indicador', icon: Plus, to: '/indicadores' },
  { label: 'Seguimiento', icon: TrendingUp, to: '/seguimiento' },
  { label: 'Cumplimiento', icon: CheckCircle2, to: '/cumplimiento' },
  { label: 'Alertas', icon: Bell, to: '/alertas', badge: 2 },
  { label: 'Reportes', icon: FileBarChart, to: '/reportes' },
]

const statusStyle = {
  Cumplido: 'bg-green-50 text-green-700 border-green-100',
  'En riesgo': 'bg-amber-50 text-amber-700 border-amber-100',
  'En Riesgo': 'bg-amber-50 text-amber-700 border-amber-100',
  Vencido: 'bg-red-50 text-red-700 border-red-100',
  'No Cumplido': 'bg-red-50 text-red-700 border-red-100',
  'En seguimiento': 'bg-blue-50 text-blue-700 border-blue-100',
  Pendiente: 'bg-slate-50 text-slate-600 border-slate-100',
}

function SidebarHeader({ compact = false }) {
  return compact
    ? <img src={LogoGenBlanco} alt="GEN" className="h-7 w-auto" />
    : <div className="flex min-w-0 flex-col items-start leading-tight">
      <img src={LogoGenBlanco} alt="GEN" className="mb-3 h-8 w-auto" />
      <p className="whitespace-nowrap text-[15px] font-black uppercase tracking-[0.08em] text-white">balance score card</p>
      <p className="mt-1 text-[11px] font-normal text-white/60">Gestión Estratégica</p>
    </div>
}

function AppShell({ onLogout, profile }) {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [logoutOpen, setLogoutOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const isLeader = profile?.role === 'leader'
  const navItems = isLeader ? leaderNavItems : managerNavItems
  const pageName = navItems.find(item => item.to === location.pathname)?.label || 'Detalle de indicador'
  const visibleIndicators = isLeader ? indicators.filter(item => item.owner === profile.name) : indicators
  const visibleAlerts = isLeader ? alerts.filter(item => item.owner === profile.name) : alerts
  const initials = profile?.initials || 'AM'

  function openProfile() {
    setUserMenuOpen(false)
    navigate(isLeader ? '/mis-indicadores' : '/vista-lider')
  }

  function requestLogout() {
    setUserMenuOpen(false)
    setLogoutOpen(true)
  }

  function confirmLogout() {
    setLogoutOpen(false)
    onLogout()
  }

  return <div className="min-h-screen bg-canvas">
    {mobileOpen && <button aria-label="Cerrar navegación" onClick={() => setMobileOpen(false)} className="fixed inset-0 z-30 bg-navy/30 backdrop-blur-sm lg:hidden" />}
    <aside className={`fixed inset-y-0 left-0 z-40 flex flex-col overflow-hidden bg-gen text-white transition-all duration-300 ${collapsed ? 'w-[84px]' : 'w-[248px]'} ${mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
      <Watermark variant="sidebar" />
      <div className={`relative z-10 flex min-h-[118px] items-center px-5 pt-2 ${collapsed ? 'justify-center' : 'justify-between gap-3'}`}>
        <SidebarHeader compact={collapsed} />
        {!collapsed && <button onClick={() => setCollapsed(true)} className="hidden shrink-0 rounded-lg p-1 text-white/35 transition hover:bg-white/10 hover:text-white/80 lg:block"><ArrowLeft size={14} /></button>}
      </div>
      <nav className="relative z-10 flex-1 space-y-1.5 px-3 py-4">
        {navItems.map(item => <NavLink key={item.to} to={item.to} onClick={() => setMobileOpen(false)} className={({ isActive }) => `group relative flex h-12 items-center gap-3 rounded-xl px-3 transition ${isActive ? 'bg-white text-gen shadow-lg shadow-black/5' : 'text-white/70 hover:bg-white/10 hover:text-white'} ${collapsed ? 'justify-center' : ''}`}>
          <item.icon size={19} strokeWidth={2.2} />
          {!collapsed && <span className="text-sm font-semibold">{item.label}</span>}
          {!collapsed && item.badge && <span className="ml-auto rounded-full bg-red-400 px-2 py-0.5 text-[10px] font-bold text-white">{item.badge}</span>}
          {collapsed && <span className="pointer-events-none absolute left-[68px] z-50 hidden rounded-lg bg-slate-900 px-3 py-1.5 text-xs text-white shadow-xl group-hover:block">{item.label}</span>}
        </NavLink>)}
      </nav>
      <div className="relative z-10 p-3 pb-5">
        <NavLink to={isLeader ? '/mis-indicadores' : '/vista-lider'} className={`flex items-center gap-3 rounded-xl p-3 text-white/75 hover:bg-white/10 hover:text-white ${collapsed ? 'justify-center' : ''}`}>
          <UserRound size={19} />{!collapsed && <span className="text-sm font-semibold">Mi dashboard</span>}
        </NavLink>
        {collapsed && <button onClick={() => setCollapsed(false)} className="mt-2 grid h-10 w-full place-items-center rounded-xl bg-white/10 text-white"><ArrowRight size={17} /></button>}
      </div>
    </aside>
    <div className={`transition-all duration-300 ${collapsed ? 'lg:pl-[84px]' : 'lg:pl-[248px]'}`}>
      <header className="sticky top-0 z-20 flex h-[82px] items-center justify-between border-b border-slate-200/70 bg-white/90 px-4 backdrop-blur-xl sm:px-7">
        <div className="flex items-center gap-3">
          <button onClick={() => setMobileOpen(true)} className="rounded-xl border border-slate-200 p-2.5 text-slate-500 lg:hidden"><Menu size={18} /></button>
          <div><img src={LogoGenVerde} alt="GEN" className="mb-1 h-5 w-auto" /><h1 className="text-lg font-bold text-slate-800">{pageName}</h1></div>
        </div>
        <div className="flex items-center gap-2 sm:gap-4">
          <div className="relative hidden md:block"><Search className="absolute left-3 top-2.5 text-slate-400" size={17} /><input className="w-56 rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-9 pr-4 text-sm outline-none focus:border-gen" placeholder="Buscar indicador..." /></div>
          <button className="relative rounded-xl border border-slate-200 bg-white p-2.5 text-slate-500"><Bell size={18} /><span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-red-500 ring-2 ring-white" /></button>
          <div className="hidden h-8 w-px bg-slate-200 sm:block" />
          <div className="relative">
            <button onClick={() => setUserMenuOpen(open => !open)} className={`flex items-center gap-2.5 rounded-2xl border px-2 py-1.5 transition ${userMenuOpen ? 'border-gen/30 bg-gen/5 shadow-sm' : 'border-transparent hover:border-slate-200 hover:bg-slate-50'}`} aria-haspopup="menu" aria-expanded={userMenuOpen}>
              <div className="grid h-10 w-10 place-items-center rounded-xl bg-navy text-xs font-bold text-white">{initials}</div>
              <div className="hidden text-left leading-tight sm:block"><p className="text-sm font-bold text-slate-700">{profile.name}</p><p className="text-xs text-slate-400">{profile.title}</p></div>
              <ChevronDown className={`hidden text-slate-400 transition sm:block ${userMenuOpen ? 'rotate-180 text-gen' : ''}`} size={15} />
            </button>
            {userMenuOpen && <>
              <button aria-label="Cerrar menu de usuario" onClick={() => setUserMenuOpen(false)} className="fixed inset-0 z-40 cursor-default bg-transparent" />
              <div className="user-menu-pop absolute right-0 top-[calc(100%+10px)] z-50 w-64 overflow-hidden rounded-2xl border border-slate-200/80 bg-white shadow-[0_22px_55px_rgba(31,41,55,0.16)]">
                <div className="border-b border-slate-100 bg-[#F6F7F3] px-4 py-4">
                  <p className="text-sm font-bold text-slate-800">{profile.name}</p>
                  <p className="mt-0.5 text-xs font-medium text-slate-400">{profile.title}</p>
                </div>
                <div className="p-2">
                  <button onClick={openProfile} className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-bold text-slate-600 transition hover:bg-gen/5 hover:text-gen"><UserRound size={17} /> Mi Perfil</button>
                  <button className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-bold text-slate-600 transition hover:bg-gen/5 hover:text-gen"><Settings size={17} /> Configuración</button>
                </div>
                <div className="border-t border-slate-100 p-2">
                  <button onClick={requestLogout} className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-bold text-red-600 transition hover:bg-red-50"><LogOut size={17} /> Cerrar Sesión</button>
                </div>
              </div>
            </>}
          </div>
        </div>
      </header>
      <main className="relative isolate mx-auto max-w-[1600px] p-4 sm:p-7">
        <Routes>
          <Route path="/" element={<><Watermark />{isLeader ? <LeaderAreaDashboard profile={profile} items={visibleIndicators} personalAlerts={visibleAlerts} /> : <Dashboard />}</>} />
          <Route path="/mis-indicadores" element={<><Watermark /><LeaderAreaDashboard profile={profile} items={visibleIndicators} personalAlerts={visibleAlerts} /></>} />
          <Route path="/indicadores" element={isLeader ? <IndicatorsWizard /> : <ExecutiveIndicatorsBank />} />
          <Route path="/seguimiento" element={<><Watermark /><Tracking items={visibleIndicators} profile={profile} /></>} />
          <Route path="/seguimiento/:id" element={<TrackingDetail />} />
          <Route path="/cumplimiento" element={<><Watermark /><Compliance items={visibleIndicators} isLeader={isLeader} /></>} />
          <Route path="/alertas" element={<Alerts items={visibleAlerts} isLeader={isLeader} />} />
          <Route path="/reportes" element={<><Watermark /><Reports /></>} />
          <Route path="/vista-lider" element={<LeaderDashboard />} />
          {!isLeader && <Route path="/administracion" element={<Administration />} />}
        </Routes>
      </main>
    </div>
    {logoutOpen && <div className="fixed inset-0 z-[70] grid place-items-center bg-navy/45 px-4 backdrop-blur-sm">
      <section className="modal-pop relative w-full max-w-md overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-[0_28px_80px_rgba(31,41,55,0.22)]">
        <GenWatermark opacity="opacity-[0.08]" className="absolute right-[-70px] top-[-56px] z-0 w-56 max-w-none scale-[1.15]" />
        <div className="relative z-10 bg-[#F6F7F3]/95 px-6 py-5">
          <div className="mb-4 grid h-11 w-11 place-items-center rounded-xl bg-gen/10 text-gen shadow-sm"><LogOut size={20} /></div>
          <h2 className="text-xl font-black text-slate-900">Cerrar sesión</h2>
          <p className="mt-2 text-sm leading-6 text-slate-500">¿Está seguro de que desea cerrar la sesión actual?</p>
        </div>
        <div className="relative z-10 flex flex-col-reverse gap-3 bg-white/95 px-6 py-5 sm:flex-row sm:justify-end">
          <button onClick={() => setLogoutOpen(false)} className="btn-ghost">Cancelar</button>
          <button onClick={confirmLogout} className="inline-flex items-center justify-center gap-2 rounded-xl bg-gen px-4 py-3 text-sm font-bold text-white shadow-lg shadow-gen/20 transition hover:bg-[#738048]"><LogOut size={16} /> Cerrar Sesión</button>
        </div>
      </section>
    </div>}
  </div>
}

function PageIntro({ eyebrow, title, description, action }) {
  return <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
    <div><p className="mb-1 text-[11px] font-bold uppercase tracking-[.16em] text-gen">{eyebrow}</p><h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-[28px]">{title}</h2><p className="mt-1 max-w-2xl text-sm text-slate-500">{description}</p></div>{action}
  </div>
}

function MetricCard({ label, value, icon: Icon, tone = 'gen', trend }) {
  const tones = { gen: 'bg-gen/10 text-gen', green: 'bg-green-50 text-green-600', amber: 'bg-amber-50 text-amber-600', red: 'bg-red-50 text-red-600', blue: 'bg-blue-50 text-blue-600', navy: 'bg-navy/5 text-navy' }
  return <div className="card p-4 transition hover:-translate-y-0.5 hover:shadow-lg">
    <div className="mb-4 flex items-start justify-between"><span className={`grid h-9 w-9 place-items-center rounded-xl ${tones[tone]}`}><Icon size={17} /></span>{trend && <span className="rounded-full bg-green-50 px-2 py-1 text-[10px] font-bold text-green-600">{trend}</span>}</div>
    <p className="text-2xl font-bold tracking-tight text-slate-900">{value}</p><p className="mt-1 text-xs font-medium text-slate-400">{label}</p>
  </div>
}

function ChartHeader({ title, subtitle, action }) {
  return <div className="mb-5 flex items-start justify-between gap-3"><div><h3 className="section-title">{title}</h3><p className="section-kicker mt-1">{subtitle}</p></div>{action || <button className="text-slate-300 hover:text-slate-500"><MoreHorizontal size={20} /></button>}</div>
}

function Progress({ value, color = 'bg-gen', slim = false }) {
  return <div className={`w-full overflow-hidden rounded-full bg-slate-100 ${slim ? 'h-1.5' : 'h-2'}`}><div className={`h-full rounded-full ${color}`} style={{ width: `${Math.min(value, 100)}%` }} /></div>
}

function StatusBadge({ status }) {
  return <span className={`inline-flex whitespace-nowrap rounded-full border px-2.5 py-1 text-[10px] font-bold ${statusStyle[status] || statusStyle.Pendiente}`}>{status}</span>
}

const allLeadersOption = 'Todos los líderes'
const perspectiveByArea = {
  Comercial: 'Clientes',
  Financiera: 'Financiera',
  Operaciones: 'Procesos Internos',
  'Tecnología': 'Procesos Internos',
  'Talento Humano': 'Aprendizaje',
}
const perspectiveColors = {
  Financiera: '#08086B',
  Clientes: '#818E53',
  'Procesos Internos': '#B5C187',
  Aprendizaje: '#D7DEC0',
}
const areaColors = {
  Financiera: '#343E62',
  Comercial: '#4691B5',
  'Talento Humano': '#5FC5B4',
  Operaciones: '#EAE977',
  'Tecnología': '#818E53',
}

function averageProgress(items) {
  if (!items.length) return 0
  return Math.round(items.reduce((sum, item) => sum + item.progress, 0) / items.length)
}

function buildLeaderRanking(items) {
  const grouped = items.reduce((acc, item) => {
    if (!acc[item.owner]) acc[item.owner] = { name: item.owner, area: item.area, total: 0, count: 0 }
    acc[item.owner].total += item.progress
    acc[item.owner].count += 1
    return acc
  }, {})

  return Object.values(grouped)
    .map(item => ({ name: item.name, area: item.area, value: Math.round(item.total / item.count) }))
    .sort((a, b) => b.value - a.value)
}

function buildAreaPerformance(items) {
  const grouped = items.reduce((acc, item) => {
    if (!acc[item.area]) acc[item.area] = { area: item.area, total: 0, count: 0 }
    acc[item.area].total += item.progress
    acc[item.area].count += 1
    return acc
  }, {})

  return Object.values(grouped).map(item => {
    const value = Math.round(item.total / item.count)
    return { area: item.area, value, color: areaColors[item.area] || '#818E53', state: getPerformanceState(value) }
  })
}

function buildPerspectiveData(items) {
  const grouped = items.reduce((acc, item) => {
    const name = perspectiveByArea[item.area] || 'Procesos Internos'
    if (!acc[name]) acc[name] = { name, total: 0, count: 0, color: perspectiveColors[name] }
    acc[name].total += item.progress
    acc[name].count += 1
    return acc
  }, {})

  return Object.values(grouped).map(item => ({
    name: item.name,
    value: Math.round(item.total / item.count),
    color: item.color,
  }))
}

const defaultTrackingDefinition = {
  periodicity: 'Mensual',
  formula: '(valor_actual / meta_configurada) * 100',
  variables: [
    { key: 'valor_actual', label: 'Valor actual' },
    { key: 'meta_configurada', label: 'Meta configurada' },
  ],
  calculate: values => safePercent(values.valor_actual, values.meta_configurada),
}

const trackingDefinitions = {
  'Cumplimiento Plan de Capacitación': {
    periodicity: 'Mensual',
    formula: '(empleados_capacitados / empleados_objetivo) * 100',
    variables: [
      { key: 'empleados_capacitados', label: 'Empleados Capacitados' },
      { key: 'empleados_objetivo', label: 'Empleados Objetivo' },
    ],
    calculate: values => safePercent(values.empleados_capacitados, values.empleados_objetivo),
  },
  'Rotación de Personal': {
    periodicity: 'Mensual',
    formula: '100 - ((retiros_periodo / empleados_promedio) * 100)',
    variables: [
      { key: 'retiros_periodo', label: 'Retiros del Periodo' },
      { key: 'empleados_promedio', label: 'Empleados Promedio' },
    ],
    calculate: values => Math.max(0, 100 - safePercent(values.retiros_periodo, values.empleados_promedio)),
  },
  'Eficiencia Operativa': {
    periodicity: 'Mensual',
    formula: '(produccion_real / capacidad_estimada) * 100',
    variables: [
      { key: 'produccion_real', label: 'Producción Real' },
      { key: 'capacidad_estimada', label: 'Capacidad Estimada' },
    ],
    calculate: values => safePercent(values.produccion_real, values.capacidad_estimada),
  },
}

function safePercent(numerator, denominator) {
  const top = Number(numerator)
  const bottom = Number(denominator)
  if (!Number.isFinite(top) || !Number.isFinite(bottom) || bottom <= 0) return 0
  return Math.max(0, Math.min(100, Math.round((top / bottom) * 100)))
}

function getTrackingDefinition(indicator) {
  return trackingDefinitions[indicator?.name] || defaultTrackingDefinition
}

function getCalculatedStatus(value) {
  if (value >= 90) return { label: 'Cumplido', color: 'text-green-700', bg: 'bg-green-50', bar: 'bg-green-500' }
  if (value >= 75) return { label: 'En riesgo', color: 'text-amber-700', bg: 'bg-amber-50', bar: 'bg-amber-500' }
  return { label: 'Vencido', color: 'text-red-700', bg: 'bg-red-50', bar: 'bg-red-500' }
}

function parseNumericValue(value) {
  const match = String(value || '').replace(',', '.').match(/-?\d+(\.\d+)?/)
  return match ? Number(match[0]) : null
}

function getResultStatus(indicator) {
  const target = parseNumericValue(indicator?.meta)
  const result = parseNumericValue(indicator?.result)
  if (target === null || result === null) return getCalculatedStatus(indicator?.progress || 0)

  if (String(indicator.meta).trim().startsWith('<')) {
    if (result <= target) return { label: 'Cumplido', color: 'text-green-700', bg: 'bg-green-50', bar: 'bg-green-500' }
    if (result <= target * 1.2) return { label: 'En Riesgo', color: 'text-amber-700', bg: 'bg-amber-50', bar: 'bg-amber-500' }
    return { label: 'No Cumplido', color: 'text-red-700', bg: 'bg-red-50', bar: 'bg-red-500' }
  }

  if (result >= target) return { label: 'Cumplido', color: 'text-green-700', bg: 'bg-green-50', bar: 'bg-green-500' }
  if (result >= target * 0.85) return { label: 'En Riesgo', color: 'text-amber-700', bg: 'bg-amber-50', bar: 'bg-amber-500' }
  return { label: 'No Cumplido', color: 'text-red-700', bg: 'bg-red-50', bar: 'bg-red-500' }
}

function getPerformanceState(value) {
  if (value >= 90) return 'Excelente'
  if (value >= 80) return 'Bueno'
  if (value >= 70) return 'Atención'
  return 'Crítico'
}

function AreaPerformanceTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const item = payload[0].payload

  return <div className="rounded-2xl border border-slate-100 bg-white/95 p-4 shadow-[0_18px_45px_rgba(31,41,55,0.16)] backdrop-blur-xl">
    <div className="mb-3 flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full" style={{ background: item.color }} /><p className="text-sm font-bold text-slate-800">{item.area}</p></div>
    <div className="space-y-2 text-xs">
      <div><p className="font-bold uppercase tracking-[.12em] text-slate-400">Cumplimiento</p><p className="mt-0.5 text-lg font-bold text-slate-900">{item.value}%</p></div>
      <div><p className="font-bold uppercase tracking-[.12em] text-slate-400">Estado</p><p className="mt-0.5 font-bold text-gen">{item.state}</p></div>
    </div>
  </div>
}

function Dashboard() {
  const [selectedLeader, setSelectedLeader] = useState(allLeadersOption)
  const navigate = useNavigate()
  const leaderOptions = [allLeadersOption, ...Array.from(new Set(indicators.map(item => item.owner)))]
  const scopedIndicators = selectedLeader === allLeadersOption ? indicators : indicators.filter(item => item.owner === selectedLeader)
  const scopedAlerts = selectedLeader === allLeadersOption ? alerts : alerts.filter(item => item.owner === selectedLeader)
  const compliance = averageProgress(scopedIndicators)
  const completedCount = scopedIndicators.filter(item => item.status === 'Cumplido').length
  const riskItems = scopedIndicators.filter(item => item.status === 'En riesgo' || item.progress < 80)
  const expiredItems = scopedIndicators.filter(item => item.status === 'Vencido')
  const dueSoonItems = scopedIndicators.filter(item => item.status === 'En seguimiento' || item.due.includes('Jun')).slice(0, 6)
  const strategicAlerts = scopedAlerts.filter(alert => alert.priority === 'Alta' || alert.tone === 'red' || alert.tone === 'amber')
  const leaderAttention = buildLeaderAttention(scopedIndicators)
  const areaIntervention = buildAreaIntervention(scopedIndicators)
  const criticalIndicators = scopedIndicators.filter(item => item.progress < 80 || item.status === 'Vencido' || item.status === 'En riesgo').slice(0, 6)

  return <>
    <PageIntro eyebrow="Visión ejecutiva" title="Estado global de la estrategia" description="Resumen directivo para identificar qué está mal, quien necesita apoyo y donde debe intervenir la Gerencia." action={<div className="flex flex-col gap-2 sm:flex-row"><select value={selectedLeader} onChange={event => setSelectedLeader(event.target.value)} className="field min-w-52 !py-3"><option>{allLeadersOption}</option>{leaderOptions.slice(1).map(leader => <option key={leader}>{leader}</option>)}</select><button className="btn-ghost"><FileText size={16} /> Exportar informe</button></div>} />
    <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
      <MetricCard label="Cumplimiento general" value={`${compliance}%`} icon={CircleGauge} tone="navy" />
      <MetricCard label="Indicadores cumplidos" value={completedCount} icon={CheckCircle2} tone="green" />
      <MetricCard label="Indicadores en riesgo" value={riskItems.length} icon={ShieldAlert} tone="amber" />
      <MetricCard label="Objetivos vencidos" value={expiredItems.length} icon={XCircle} tone="red" />
      <MetricCard label="Alertas críticas" value={strategicAlerts.length} icon={Bell} tone="red" />
      <MetricCard label="Próximos vencimientos" value={dueSoonItems.length} icon={Clock3} tone="blue" />
    </div>
    <div className="mb-6 grid gap-6 xl:grid-cols-[.78fr_1.22fr]">
      <div className="card-pad">
        <ChartHeader title="Cumplimiento general" subtitle="Estado global de la estrategia" />
        <div className="relative h-[260px]">
          <ResponsiveContainer><PieChart><Pie data={[{ value: compliance }, { value: Math.max(100 - compliance, 0) }]} dataKey="value" startAngle={210} endAngle={-30} innerRadius={88} outerRadius={108} cornerRadius={10} paddingAngle={3}><Cell fill="#818E53" /><Cell fill="#EEF0E8" /></Pie></PieChart></ResponsiveContainer>
          <div className="absolute inset-0 grid place-items-center"><div className="text-center"><p className="text-5xl font-bold tracking-[-.06em] text-slate-900">{compliance}<span className="text-2xl text-gen">%</span></p><p className="mt-2 text-xs font-semibold text-slate-400">{selectedLeader === allLeadersOption ? 'Toda la organizacion' : selectedLeader}</p></div></div>
        </div>
        <div className="grid grid-cols-3 gap-2 text-center text-xs"><div className="rounded-xl bg-green-50 p-3"><p className="font-black text-green-700">{completedCount}</p><p className="text-green-700/70">Cumplidos</p></div><div className="rounded-xl bg-amber-50 p-3"><p className="font-black text-amber-700">{riskItems.length}</p><p className="text-amber-700/70">Riesgo</p></div><div className="rounded-xl bg-red-50 p-3"><p className="font-black text-red-700">{expiredItems.length}</p><p className="text-red-700/70">Vencidos</p></div></div>
      </div>
      <div className="card-pad">
        <ChartHeader title="Lideres que requieren atención" subtitle="Priorizados por riesgo y vencimientos" />
        <div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[620px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Líder</th><th className="p-3">Cumplimiento</th><th className="p-3">Indicadores en riesgo</th><th className="p-3">Indicadores vencidos</th></tr></thead><tbody className="divide-y divide-slate-100">{leaderAttention.map(leader => <tr key={leader.name} onClick={() => navigate('/vista-lider', { state: { leader: leader.name } })} className="cursor-pointer hover:bg-slate-50"><td className="p-3"><p className="text-sm font-bold text-slate-700">{leader.name}</p><p className="text-[11px] text-slate-400">{leader.area}</p></td><td className="p-3"><div className="flex w-32 items-center gap-3"><Progress value={leader.compliance} slim color={leader.compliance < 75 ? 'bg-red-500' : leader.compliance < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{leader.compliance}%</span></div></td><td className="p-3 text-sm font-black text-amber-600">{leader.risk}</td><td className="p-3 text-sm font-black text-red-600">{leader.expired}</td></tr>)}</tbody></table></div>
      </div>
    </div>
    <div className="mb-6 grid gap-6 xl:grid-cols-[1fr_1fr]">
      <div className="card-pad"><ChartHeader title="Áreas que requieren intervención" subtitle="Concentración de indicadores en riesgo" /><div className="space-y-3">{areaIntervention.map(area => <div key={area.area} className="grid grid-cols-[1fr_auto_auto] items-center gap-3 rounded-xl border border-slate-100 p-3"><div><p className="text-sm font-bold text-slate-700">{area.area}</p><p className="text-[11px] text-slate-400">Cumplimiento promedio {area.compliance}%</p></div><StatusBadge status={area.state} /><span className="rounded-lg bg-amber-50 px-3 py-2 text-xs font-black text-amber-700">{area.risk} en riesgo</span></div>)}</div></div>
      <div className="card-pad"><ChartHeader title="Alertas Estratégicas" subtitle="Solo eventos críticos" />{strategicAlerts.length ? <div className="space-y-3">{strategicAlerts.slice(0, 5).map(alert => <div key={alert.title + alert.owner} className="flex items-center gap-3 rounded-xl border border-slate-100 p-3"><span className={`grid h-9 w-9 place-items-center rounded-lg ${alert.tone === 'red' ? 'bg-red-50 text-red-500' : 'bg-amber-50 text-amber-600'}`}><AlertCircle size={16} /></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-bold text-slate-700">{alert.title}</p><p className="text-xs text-slate-400">{alert.type} - {alert.owner}</p></div><span className="text-[10px] font-bold text-slate-400">{alert.priority}</span></div>)}</div> : <p className="text-sm text-slate-400">No hay alertas críticas en este filtro.</p>}</div>
    </div>
    <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
      <div className="card-pad"><ChartHeader title="Indicadores críticos" subtitle="Qué está mal ahora" /><div className="space-y-3">{criticalIndicators.map(item => <div key={item.name} className="grid grid-cols-[1fr_auto] gap-3 rounded-xl border border-slate-100 p-3"><div><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-xs text-slate-400">{item.area} - {item.owner}</p></div><div className="text-right"><p className="text-sm font-black text-slate-800">{item.progress}%</p><StatusBadge status={item.status} /></div></div>)}</div></div>
      <div className="card-pad"><ChartHeader title="Próximos vencimientos" subtitle="Dónde anticipar intervención" /><div className="space-y-3">{dueSoonItems.map(item => <div key={item.name} className="flex items-center gap-3 rounded-xl border border-slate-100 p-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-blue-50 text-blue-600"><Clock3 size={16} /></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-bold text-slate-700">{item.name}</p><p className="text-xs text-slate-400">{item.owner}</p></div><span className="text-xs font-bold text-slate-500">{item.due}</span></div>)}</div></div>
    </div>
  </>
}

function buildLeaderAttention(items) {
  return buildLeaderRanking(items).map(leader => {
    const owned = items.filter(item => item.owner === leader.name)
    return { ...leader, compliance: leader.value, risk: owned.filter(item => item.status === 'En riesgo' || item.progress < 80).length, expired: owned.filter(item => item.status === 'Vencido').length }
  }).filter(leader => leader.risk > 0 || leader.expired > 0 || leader.compliance < 90).sort((a, b) => (b.expired - a.expired) || (b.risk - a.risk) || (a.compliance - b.compliance))
}

function buildAreaIntervention(items) {
  return buildAreaPerformance(items).map(area => ({ ...area, compliance: area.value, risk: items.filter(item => item.area === area.area && (item.status === 'En riesgo' || item.status === 'Vencido' || item.progress < 80)).length, state: area.value < 75 ? 'Vencido' : area.value < 90 ? 'En riesgo' : 'En seguimiento' })).filter(area => area.risk > 0 || area.compliance < 90).sort((a, b) => b.risk - a.risk)
}
function LeaderAreaDashboard({ profile, items, personalAlerts }) {
  const navigate = useNavigate()
  const completed = items.filter(item => item.status === 'Cumplido').length
  const pending = items.filter(item => item.status === 'En seguimiento' || item.status === 'Pendiente').length
  const stale = personalAlerts.filter(alert => alert.type === 'Sin actualización').length
  const dueSoon = items.slice().sort((a, b) => a.due.localeCompare(b.due)).slice(0, 4)

  return <>
    <PageIntro eyebrow="Dashboard de líder" title="Mis Indicadores" description={`Indicadores asignados a ${profile.name}. Registra avances, controla vencimientos y atiende alertas personales.`} action={<button onClick={() => navigate('/seguimiento', { state: { indicatorName: items[0]?.name } })} className="btn-primary"><Plus size={16} /> Registrar avance</button>} />
    <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4"><MetricCard label="Mis indicadores" value={items.length} icon={Target} tone="navy" /><MetricCard label="Cumplidos" value={completed} icon={CheckCircle2} tone="green" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="amber" /><MetricCard label="Sin actualizar" value={stale} icon={Bell} tone="red" /></div>
    <div className="mb-6 grid gap-6 xl:grid-cols-[1.35fr_.65fr]">
      <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Indicadores asignados</h3><p className="section-kicker mt-1">Solo indicadores bajo responsabilidad del líder</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[760px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th><th className="p-4">Última actualización</th><th className="p-4" /></tr></thead><tbody className="divide-y divide-slate-100">{items.map((item, index) => <tr key={item.name} className="hover:bg-slate-50/60"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></td><td className="p-4"><div className="flex w-36 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div></td><td className="p-4"><StatusBadge status={item.status} /></td><td className="p-4 text-xs font-semibold text-slate-500">{index < 2 ? 'Hoy' : `${index + 1} Jun 2026`}</td><td className="p-4"><button onClick={() => navigate('/seguimiento', { state: { indicatorName: item.name } })} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">Registrar Avance</button></td></tr>)}</tbody></table></div></div>
      <div className="space-y-6"><div className="card-pad"><ChartHeader title="Próximos vencimientos" subtitle="Fechas críticas personales" />{dueSoon.map(item => <div key={item.name} className="flex items-center gap-3 border-b border-slate-100 py-3 last:border-0"><span className="grid h-9 w-9 place-items-center rounded-lg bg-amber-50 text-amber-600"><Clock3 size={16} /></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-bold text-slate-700">{item.name}</p><p className="text-xs text-slate-400">{item.due}</p></div></div>)}</div><div className="card-pad"><ChartHeader title="Alertas personales" subtitle="Eventos de tus indicadores" />{personalAlerts.slice(0, 4).map(alert => <div key={alert.title + alert.type} className="flex items-center gap-3 border-b border-slate-100 py-3 last:border-0"><span className={`grid h-9 w-9 place-items-center rounded-lg ${alert.tone === 'red' ? 'bg-red-50 text-red-500' : alert.tone === 'amber' ? 'bg-amber-50 text-amber-500' : alert.tone === 'green' ? 'bg-green-50 text-green-500' : 'bg-blue-50 text-blue-500'}`}><AlertCircle size={16} /></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-bold text-slate-700">{alert.title}</p><p className="text-xs text-slate-400">{alert.type}</p></div></div>)}</div></div>
    </div>
  </>
}

function IndicatorTable({ title, items = indicators, action = false, onRegister }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-100 p-5"><div><h3 className="section-title">{title}</h3><p className="section-kicker mt-1">{items.length} indicadores priorizados</p></div><button className="text-xs font-bold text-gen">Ver todos</button></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[850px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Responsable</th><th className="px-5 py-3">Estado</th><th className="px-5 py-3">Cumplimiento</th><th className="px-5 py-3">Fecha límite</th>{action && <th className="px-5 py-3" />}</tr></thead><tbody className="divide-y divide-slate-100">{items.map((item, index) => <tr key={item.name} className="group hover:bg-slate-50/60"><td className="px-5 py-4"><div className="flex items-center gap-3"><div className="grid h-9 w-9 place-items-center rounded-lg bg-gen/10 text-gen"><Target size={16} /></div><div><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></div></div></td><td className="px-5 py-4 text-xs font-medium text-slate-500">{item.owner}</td><td className="px-5 py-4"><StatusBadge status={item.status} /></td><td className="px-5 py-4"><div className="flex w-32 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div></td><td className="px-5 py-4 text-xs font-medium text-slate-500">{item.due}</td>{action && <td className="px-5 py-4"><button onClick={() => onRegister ? onRegister(item) : navigate(`/seguimiento/${index}`)} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">Registrar seguimiento</button></td>}</tr>)}</tbody></table></div></div>
}

function LeaderCriticalTable({ items }) {
  return <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Objetivos críticos</h3><p className="section-kicker mt-1">Indicadores del líder con cumplimiento menor al 80%</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[720px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Meta</th><th className="px-5 py-3">Valor actual</th><th className="px-5 py-3">Cumplimiento</th><th className="px-5 py-3">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{items.length ? items.map(item => <tr key={item.name} className="hover:bg-slate-50/60"><td className="px-5 py-4 text-sm font-bold text-slate-700">{item.name}</td><td className="px-5 py-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="px-5 py-4 text-xs font-bold text-slate-700">{item.result}</td><td className="px-5 py-4"><div className="flex w-36 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : 'bg-amber-500'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div></td><td className="px-5 py-4"><StatusBadge status={item.status} /></td></tr>) : <tr><td colSpan="5" className="px-5 py-8 text-center text-sm font-medium text-slate-400">No hay indicadores por debajo del 80%.</td></tr>}</tbody></table></div></div>
}

function ExecutiveIndicatorsBank() {
  const [leader, setLeader] = useState(allLeadersOption)
  const [area, setArea] = useState('Todas las áreas')
  const leaders = [allLeadersOption, ...Array.from(new Set(indicators.map(item => item.owner)))]
  const areas = ['Todas las áreas', ...Array.from(new Set(indicators.map(item => item.area)))]
  const shown = indicators.filter(item => (leader === allLeadersOption || item.owner === leader) && (area === 'Todas las áreas' || item.area === area))
  const compliance = averageProgress(shown)
  const risk = shown.filter(item => item.status === 'En riesgo' || item.progress < 80).length
  const expired = shown.filter(item => item.status === 'Vencido').length

  return <>
    <PageIntro eyebrow="Consulta ejecutiva" title="Indicadores Estratégicos" description="Banco de indicadores para consulta gerencial. La creación y configuración operativa corresponde a los líderes de área." action={<button className="btn-ghost"><FileText size={16} /> Exportar listado</button>} />
    <div className="card-pad mb-6 grid gap-3 md:grid-cols-[1fr_1fr_auto]">
      <select value={leader} onChange={event => setLeader(event.target.value)} className="field !py-3">{leaders.map(item => <option key={item}>{item}</option>)}</select>
      <select value={area} onChange={event => setArea(event.target.value)} className="field !py-3">{areas.map(item => <option key={item}>{item}</option>)}</select>
      <div className="grid grid-cols-3 gap-2 text-center md:min-w-[330px]"><Summary label="Cumplimiento" value={`${compliance}%`} /><Summary label="Riesgo" value={risk} /><Summary label="Vencidos" value={expired} /></div>
    </div>
    <div className="card overflow-hidden">
      <div className="flex flex-col gap-2 border-b border-slate-100 p-5 sm:flex-row sm:items-center sm:justify-between"><div><h3 className="section-title">Listado de indicadores</h3><p className="section-kicker mt-1">Vista de consulta por líder, área, estado y cumplimiento</p></div><span className="rounded-full bg-gen/10 px-3 py-1.5 text-[11px] font-bold text-gen">{shown.length} indicadores</span></div>
      <div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[920px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Líder</th><th className="p-4">Área</th><th className="p-4">Meta</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{shown.map(item => <tr key={item.name} className="hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">Vence: {item.due}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{item.owner}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.area}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="p-4 text-xs font-bold text-slate-700">{item.result}</td><td className="p-4"><div className="flex w-40 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{item.progress}%</span></div></td><td className="p-4"><StatusBadge status={item.status} /></td></tr>)}</tbody></table></div>
    </div>
  </>
}

function IndicatorsWizard() {
  const [step, setStep] = useState(1)
  const steps = ['Información general', 'Fórmula', 'Variables', 'Confirmación']
  return <>
    <PageIntro eyebrow="Configuración estratégica" title="Crear nuevo indicador" description="Define la estructura, fórmula y variables de medición del indicador." />
    <div className="mb-6 grid grid-cols-2 gap-2 rounded-2xl border border-slate-200 bg-white p-2 md:grid-cols-4">{steps.map((name, index) => <button key={name} onClick={() => setStep(index + 1)} className={`flex items-center gap-3 rounded-xl p-3 text-left transition ${step === index + 1 ? 'bg-gen text-white shadow-md shadow-gen/15' : step > index + 1 ? 'text-gen' : 'text-slate-400'}`}><span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg text-xs font-bold ${step === index + 1 ? 'bg-white/20' : step > index + 1 ? 'bg-gen/10' : 'bg-slate-100'}`}>{step > index + 1 ? <Check size={14} /> : index + 1}</span><span className="hidden text-xs font-bold sm:block">{name}</span></button>)}</div>
    <div className="grid gap-6 xl:grid-cols-[1fr_320px]">
      <div className="card-pad min-h-[500px]">
        {step === 1 && <GeneralForm />}
        {step === 2 && <FormulaForm />}
        {step === 3 && <VariablesForm />}
        {step === 4 && <Confirmation />}
        <div className="mt-8 flex justify-between border-t border-slate-100 pt-5"><button disabled={step === 1} onClick={() => setStep(step - 1)} className="btn-ghost disabled:opacity-40"><ArrowLeft size={16} /> Anterior</button><button onClick={() => setStep(Math.min(4, step + 1))} className="btn-primary">{step === 4 ? 'Guardar indicador' : 'Continuar'} {step < 4 && <ArrowRight size={16} />}</button></div>
      </div>
      <div className="space-y-5">
        <div className="card-pad bg-navy text-white"><Sparkles className="mb-4 text-[#B5C187]" size={22} /><h3 className="font-bold">Indicador de calidad</h3><p className="mt-2 text-xs leading-5 text-white/60">Un buen indicador debe ser específico, medible, alcanzable, relevante y temporal.</p><div className="mt-5 h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full w-3/4 rounded-full bg-[#B5C187]" /></div><p className="mt-2 text-[10px] font-bold uppercase tracking-wider text-white/40">Calidad de definición: Alta</p></div>
        <div className="card-pad"><h3 className="text-sm font-bold text-slate-700">Progreso de configuración</h3><div className="mt-4 space-y-3">{steps.map((item, i) => <div key={item} className="flex items-center gap-3"><span className={`grid h-6 w-6 place-items-center rounded-full ${step > i ? 'bg-gen text-white' : 'bg-slate-100 text-slate-400'}`}>{step > i ? <Check size={12} /> : <span className="h-1.5 w-1.5 rounded-full bg-current" />}</span><span className={`text-xs font-semibold ${step > i ? 'text-slate-700' : 'text-slate-400'}`}>{item}</span></div>)}</div></div>
      </div>
    </div>
  </>
}

function GeneralForm() {
  return <><ChartHeader title="Información general" subtitle="Datos principales para identificar y medir el indicador" /><div className="grid gap-5 md:grid-cols-2"><label className="md:col-span-2"><span className="label">Nombre del indicador</span><input className="field" defaultValue="Cumplimiento de ventas trimestrales" /></label><label className="md:col-span-2"><span className="label">Descripción</span><textarea className="field min-h-24 resize-none" defaultValue="Mide el porcentaje de cumplimiento de ventas reales frente a la meta definida para el trimestre." /></label><Field label="Responsable" value="Laura Torres" select /><Field label="Área" value="Comercial" select /><Field label="Meta" value="100" /><Field label="Unidad de medida" value="Porcentaje (%)" select /><Field label="Periodicidad" value="Trimestral" select /></div></>
}
function Field({ label, value, select }) { return <label><span className="label">{label}</span>{select ? <select className="field" defaultValue={value}><option>{value}</option><option>Mensual</option><option>Bimestral</option><option>Trimestral</option><option>Semestral</option><option>Anual</option></select> : <input className="field" defaultValue={value} />}</label> }
function FormulaForm() {
  return <><ChartHeader title="Fórmula del indicador" subtitle="Define cómo se calculará automáticamente el resultado" /><label><span className="label">Expresión de cálculo</span><textarea className="field min-h-36 bg-slate-900 font-mono text-sm leading-7 text-[#D7DEC0]" defaultValue="(ventas_reales / meta_ventas) * 100" /></label><div className="mt-6 rounded-2xl border border-gen/20 bg-gen/5 p-5"><p className="label text-gen">Vista previa del cálculo</p><div className="flex flex-wrap items-center gap-3 font-mono text-sm"><span className="rounded-lg bg-white px-3 py-2 text-navy shadow-sm">ventas_reales</span><span>/</span><span className="rounded-lg bg-white px-3 py-2 text-navy shadow-sm">meta_ventas</span><span>×</span><span className="rounded-lg bg-white px-3 py-2 text-navy shadow-sm">100</span><span>=</span><span className="rounded-lg bg-gen px-3 py-2 font-bold text-white">87,5%</span></div></div></>
}
function VariablesForm() {
  return <><ChartHeader title="Variables requeridas" subtitle="Datos necesarios para realizar el cálculo" action={<button className="btn-ghost !px-3 !py-2"><Plus size={14} /> Agregar variable</button>} /><div className="overflow-hidden rounded-xl border border-slate-200"><table className="w-full text-left"><thead className="bg-slate-50 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Variable</th><th className="p-3">Descripción</th><th className="p-3">Tipo</th><th /></tr></thead><tbody className="divide-y divide-slate-100 text-xs"><tr><td className="p-3 font-mono font-bold text-navy">ventas_reales</td><td className="p-3 text-slate-500">Ventas ejecutadas</td><td className="p-3"><StatusBadge status="Número" /></td><td><Pencil size={14} className="text-slate-400" /></td></tr><tr><td className="p-3 font-mono font-bold text-navy">meta_ventas</td><td className="p-3 text-slate-500">Meta definida</td><td className="p-3"><StatusBadge status="Número" /></td><td><Pencil size={14} className="text-slate-400" /></td></tr></tbody></table></div></>
}
function Confirmation() {
  return <><ChartHeader title="Confirmar indicador" subtitle="Revisa la información antes de guardar" /><div className="rounded-2xl border border-gen/20 bg-gen/5 p-5"><div className="flex items-start justify-between"><div><p className="text-xs font-bold uppercase tracking-wider text-gen">Comercial · Trimestral</p><h3 className="mt-2 text-xl font-bold text-slate-800">Cumplimiento de ventas trimestrales</h3><p className="mt-2 text-sm text-slate-500">Responsable: Laura Torres</p></div><div className="grid h-14 w-14 place-items-center rounded-2xl bg-white text-gen shadow-sm"><Target /></div></div><div className="mt-6 grid gap-3 sm:grid-cols-3"><Summary label="Meta" value="100%" /><Summary label="Variables" value="2 definidas" /><Summary label="Fórmula" value="Validada" /></div></div></>
}
function Summary({ label, value }) { return <div className="rounded-xl bg-white p-4"><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{label}</p><p className="mt-1 text-sm font-bold text-slate-700">{value}</p></div> }

function TrackingRegisterPage({ indicator, onCancel, onSave }) {
  const definition = getTrackingDefinition(indicator)
  const [values, setValues] = useState({})
  const [evidence, setEvidence] = useState(null)
  const [comments, setComments] = useState('')
  const calculated = definition.calculate(values)
  const status = getResultStatus(indicator)
  const currentResult = indicator.result || 'Sin registro'
  const targetValue = indicator.meta || 'Sin meta'
  const previousProgress = Number(indicator.progress) || 0
  const difference = calculated ? `${calculated - previousProgress >= 0 ? '+' : ''}${calculated - previousProgress} pts` : 'Sin nuevo cálculo'
  const history = [
    { period: 'Mayo 2026', result: indicator.name === 'Rotación de Personal' ? '7.2%' : `${Math.max(0, previousProgress - 4)}%`, status: 'Cumplido' },
    { period: 'Abril 2026', result: indicator.name === 'Rotación de Personal' ? '6.6%' : `${Math.max(0, previousProgress - 8)}%`, status: 'Cumplido' },
    { period: 'Marzo 2026', result: indicator.name === 'Rotación de Personal' ? '6.1%' : `${Math.max(0, previousProgress - 12)}%`, status: 'Cumplido' },
  ]

  const updateValue = (key, value) => setValues(current => ({ ...current, [key]: value }))
  const saveAndClose = () => {
    setValues({})
    setEvidence(null)
    setComments('')
    onSave()
  }

  return <>
    <button onClick={onCancel} className="mb-5 inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Seguimiento / Registrar avance</button>
    <PageIntro eyebrow="Registrar seguimiento" title={indicator.name} description={`Periodo: Junio 2026 · Responsable: ${indicator.owner} · Área: ${indicator.area}`} />
    <div className="mx-auto max-w-6xl space-y-5">
      <section className="card-pad"><ChartHeader title="Información del indicador" subtitle="Contexto del seguimiento" /><div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4"><Summary label="Responsable" value={indicator.owner} /><Summary label="Área" value={indicator.area} /><Summary label="Periodo" value="Junio 2026" /><Summary label="Periodicidad" value={definition.periodicity} /></div></section>
      <section className="card-pad"><ChartHeader title="Variables del periodo" subtitle="Datos que soportan el resultado registrado" /><div className="grid gap-4 md:grid-cols-2">{definition.variables.map(variable => <label key={variable.key}><span className="label">{variable.label}</span><input type="number" min="0" value={values[variable.key] || ''} onChange={event => updateValue(variable.key, event.target.value)} className="field" placeholder="0" /></label>)}</div><details className="mt-4 rounded-xl border border-slate-100 bg-slate-50 px-4 py-3 text-xs text-slate-500"><summary className="cursor-pointer font-bold text-slate-500">Ver fórmula</summary><p className="mt-2 font-mono text-slate-600">{definition.formula}</p></details></section>
      <section className="card-pad"><ChartHeader title="Resultado calculado" subtitle="Lectura del cumplimiento frente a la meta" /><div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4"><Summary label="Resultado actual" value={currentResult} /><Summary label="Meta" value={targetValue} /><div className={`${status.bg} rounded-xl p-4`}><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Estado</p><p className={`mt-1 text-sm font-bold ${status.color}`}>{status.label}</p></div><Summary label="Comparación" value={difference} /></div></section>
      <section className="card-pad"><ChartHeader title="Evidencias" subtitle="Soportes del seguimiento" /><label className="flex min-h-32 cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed border-gen/35 bg-gen/5 p-5 text-center transition hover:border-gen hover:bg-gen/10"><Upload className="mb-3 text-gen" size={24} /><span className="text-sm font-bold text-slate-700">{evidence?.name || 'Adjuntar evidencia'}</span><span className="mt-1 text-xs text-slate-400">PDF, Excel, PNG o JPG</span><input type="file" accept=".pdf,.xls,.xlsx,image/*" className="hidden" onChange={event => setEvidence(event.target.files?.[0] || null)} /></label></section>
      <section className="card-pad"><ChartHeader title="Comentarios" subtitle="Observaciones del periodo" /><textarea value={comments} onChange={event => setComments(event.target.value)} className="field min-h-32 resize-none" placeholder="Describe avances, desviaciones, decisiones o compromisos..." /></section>
      <section className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Histórico del indicador</h3><p className="section-kicker mt-1">Últimos seguimientos registrados</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[520px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Periodo</th><th className="p-4">Resultado</th><th className="p-4">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{history.map(item => <tr key={item.period}><td className="p-4 text-sm font-bold text-slate-700">{item.period}</td><td className="p-4 text-sm font-bold text-slate-700">{item.result}</td><td className="p-4"><StatusBadge status={item.status} /></td></tr>)}</tbody></table></div></section>
      <div className="flex flex-col-reverse gap-2 border-t border-slate-200 bg-white px-1 py-3 sm:flex-row sm:justify-end"><button onClick={onCancel} className="btn-ghost !px-4 !py-2.5">Cancelar</button><button onClick={saveAndClose} className="btn-primary !px-4 !py-2.5"><Check size={16} /> Guardar Seguimiento</button></div>
    </div>
  </>
}

function Tracking({ items = indicators }) {
  const location = useLocation()
  const [trackingIndicator, setTrackingIndicator] = useState(() => items.find(item => item.name === location.state?.indicatorName) || null)
  const completed = items.filter(item => item.status === 'Cumplido').length
  const risk = items.filter(item => item.status === 'En riesgo').length
  const pending = items.filter(item => item.status === 'En seguimiento' || item.status === 'Pendiente').length
  if (trackingIndicator) return <TrackingRegisterPage indicator={trackingIndicator} onCancel={() => setTrackingIndicator(null)} onSave={() => setTrackingIndicator(null)} />

  return <><PageIntro eyebrow="Gestión de avances" title="Seguimiento de indicadores" description="Registra avances, evidencias y comentarios sobre los indicadores asignados." action={<button onClick={() => setTrackingIndicator(items[0])} className="btn-primary"><Plus size={16} /> Nuevo seguimiento</button>} /><div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4"><MetricCard label="Mis indicadores" value={items.length} icon={Target} tone="navy" /><MetricCard label="Cumplidos" value={completed} icon={CheckCircle2} tone="green" /><MetricCard label="En riesgo" value={risk} icon={ShieldAlert} tone="amber" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="blue" /></div><IndicatorTable title="Indicadores asignados" items={items} action onRegister={setTrackingIndicator} /></>
}
function TrackingDetail() {
  const navigate = useNavigate()
  const detailIndicator = indicators.find(item => item.name === 'Eficiencia Operativa') || indicators[0]
  const [trackingIndicator, setTrackingIndicator] = useState(null)
  if (trackingIndicator) return <TrackingRegisterPage indicator={trackingIndicator} onCancel={() => setTrackingIndicator(null)} onSave={() => setTrackingIndicator(null)} />

  return <><button onClick={() => navigate('/seguimiento')} className="mb-5 inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Volver a seguimiento</button><PageIntro eyebrow="Detalle de seguimiento" title="Eficiencia Operativa" description="Periodo de medición: Junio 2026 · Responsable: María José Peña" action={<button onClick={() => setTrackingIndicator(detailIndicator)} className="btn-primary"><Plus size={16} /> Registrar avance</button>} /><div className="grid gap-6 xl:grid-cols-[1.4fr_.6fr]"><div className="space-y-6"><div className="card-pad"><ChartHeader title="Evolución del indicador" subtitle="Avance acumulado durante 2026" /><div className="h-[280px]"><ResponsiveContainer><AreaChart data={evolutionData}><defs><linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#818E53" stopOpacity={0.28}/><stop offset="95%" stopColor="#818E53" stopOpacity={0}/></linearGradient></defs><CartesianGrid vertical={false} stroke="#EEF0E8" /><XAxis dataKey="month" axisLine={false} tickLine={false} /><YAxis axisLine={false} tickLine={false} /><Tooltip /><Area type="monotone" dataKey="value" stroke="#818E53" strokeWidth={3} fill="url(#colorValue)" /></AreaChart></ResponsiveContainer></div></div><div className="card-pad"><ChartHeader title="Historial de seguimiento" subtitle="Últimos registros del indicador" />{['Avance operativo consolidado en 82%', 'Se adjuntó informe mensual de productividad', 'Meta revisada por comité estratégico'].map((text, i) => <div key={text} className="flex gap-4 border-l border-slate-200 pb-5 pl-5 last:pb-0"><span className="relative -left-[27px] mt-1 h-3 w-3 shrink-0 rounded-full border-2 border-white bg-gen ring-1 ring-gen" /><div><p className="text-sm font-bold text-slate-700">{text}</p><p className="mt-1 text-xs text-slate-400">{i + 1} de junio de 2026 · María José Peña</p></div></div>)}</div></div><div className="space-y-6"><div className="card-pad"><p className="label">Resultado calculado</p><p className="text-4xl font-bold text-slate-900">82<span className="text-xl text-gen">%</span></p><div className="mt-4"><Progress value={82} /></div><div className="mt-5 grid grid-cols-2 gap-3"><Summary label="Meta" value="90%" /><Summary label="Estado" value="En seguimiento" /></div></div><div className="card-pad"><h3 className="section-title">Variables registradas</h3><div className="mt-4 space-y-3"><Summary label="Producción real" value="8.200 und." /><Summary label="Capacidad estimada" value="10.000 und." /></div></div><div className="card-pad"><h3 className="section-title">Evidencias</h3><div className="mt-4 flex items-center gap-3 rounded-xl border border-dashed border-slate-300 p-4"><Paperclip className="text-gen" size={18} /><div><p className="text-xs font-bold text-slate-700">Informe_operativo_junio.pdf</p><p className="text-[10px] text-slate-400">2,4 MB</p></div></div></div></div></div></>
}

function Compliance({ items = indicators, isLeader = false }) {
  const cards = [{ title: 'Sin actualizar', value: items.filter(item => item.status === 'Pendiente').length, icon: Clock3, tone: 'text-slate-500 bg-slate-100' }, { title: 'Por debajo de lo esperado', value: items.filter(item => item.progress < 75).length, icon: TrendingUp, tone: 'text-amber-600 bg-amber-50' }, { title: 'Próximo a vencer', value: items.filter(item => item.status === 'En seguimiento').length, icon: Bell, tone: 'text-blue-600 bg-blue-50' }, { title: 'Objetivo alcanzado', value: items.filter(item => item.status === 'Cumplido').length, icon: CheckCircle2, tone: 'text-green-600 bg-green-50' }]
  return <><PageIntro eyebrow="Análisis de desempeño" title="Cumplimiento estratégico" description={isLeader ? 'Analiza únicamente tus indicadores asignados.' : 'Analiza los resultados y prioriza acciones para mejorar el desempeño.'} action={<button className="btn-ghost"><FileBarChart size={16} /> Generar reporte</button>} /><div className="mb-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{cards.map(item => <div key={item.title} className="card flex items-center gap-4 p-4"><span className={`grid h-11 w-11 place-items-center rounded-xl ${item.tone}`}><item.icon size={19} /></span><div><p className="text-2xl font-bold text-slate-800">{item.value}</p><p className="text-xs font-medium text-slate-400">{item.title}</p></div><ChevronRight className="ml-auto text-slate-300" size={16} /></div>)}</div><div className="card overflow-hidden"><div className="flex flex-col gap-3 border-b border-slate-100 p-5 sm:flex-row sm:items-center sm:justify-between"><div><h3 className="section-title">Matriz de cumplimiento</h3><p className="section-kicker mt-1">{isLeader ? 'Resultados de tus indicadores' : 'Resultados consolidados por indicador'}</p></div><div className="flex gap-2">{!isLeader && <button className="btn-ghost !px-3 !py-2">Todas las áreas <ChevronDown size={14} /></button>}<button className="btn-ghost !px-3 !py-2"><Search size={14} /></button></div></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[800px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Meta</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{items.map(item => <tr key={item.name} className="hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="p-4 text-xs font-bold text-slate-700">{item.result}</td><td className="p-4"><div className="flex w-44 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold">{item.progress}%</span></div></td><td className="p-4"><StatusBadge status={item.status} /></td></tr>)}</tbody></table></div></div></>
}
function Alerts({ items = alerts, isLeader = false }) {
  const filters = ['Todas', 'Sin actualización', 'Bajo cumplimiento', 'Próximo a vencer', 'Objetivo alcanzado']
  const [filter, setFilter] = useState('Todas')
  const shown = filter === 'Todas' ? items : items.filter(a => a.type === filter || a.type.normalize('NFD').replace(/[\u0300-\u036f]/g, '') === filter)
  const tone = { red: 'bg-red-50 text-red-600', amber: 'bg-amber-50 text-amber-600', blue: 'bg-blue-50 text-blue-600', green: 'bg-green-50 text-green-600' }
  return <><PageIntro eyebrow="Centro de notificaciones" title={isLeader ? 'Alertas personales' : 'Alertas estratégicas'} description={isLeader ? 'Prioriza eventos asociados únicamente a tus indicadores.' : 'Prioriza eventos que requieren atención y mantén el control de los objetivos.'} action={<button className="btn-ghost"><Settings size={16} /> Configurar alertas</button>} /><div className="mb-5 flex gap-2 overflow-x-auto pb-1">{filters.map(item => <button key={item} onClick={() => setFilter(item)} className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-xs font-bold transition ${filter === item ? 'bg-gen text-white shadow-lg shadow-gen/20' : 'border border-slate-200 bg-white text-slate-500'}`}>{item}</button>)}</div><div className="space-y-3">{shown.map(alert => <div key={alert.title + alert.type} className="card flex flex-col gap-4 p-4 transition hover:-translate-y-0.5 hover:shadow-md sm:flex-row sm:items-center"><span className={`grid h-11 w-11 shrink-0 place-items-center rounded-xl ${tone[alert.tone]}`}><AlertCircle size={19} /></span><div className="min-w-0 flex-1"><div className="flex flex-wrap items-center gap-2"><h3 className="truncate text-sm font-bold text-slate-700">{alert.title}</h3><span className={`rounded-full px-2 py-1 text-[10px] font-bold ${tone[alert.tone]}`}>{alert.type}</span></div><p className="mt-1 text-xs text-slate-400">Responsable: {alert.owner}</p></div><div className="flex items-center gap-5"><div><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Prioridad</p><p className="mt-1 text-xs font-bold text-slate-600">{alert.priority}</p></div><div><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Fecha</p><p className="mt-1 text-xs font-bold text-slate-600">{alert.date}</p></div><button className="rounded-lg p-2 text-slate-300 hover:bg-slate-50 hover:text-gen"><ChevronRight size={18} /></button></div></div>)}</div></>
}
function Reports() {
  const reports = [{ name: 'Informe Ejecutivo BSC', desc: 'Resumen general para comité directivo', icon: FileBarChart, tag: 'Mensual' }, { name: 'Cumplimiento por Áreas', desc: 'Comparativo de desempeño organizacional', icon: BarChart3, tag: 'Dinámico' }, { name: 'Detalle de Indicadores', desc: 'Resultados, metas y evidencias registradas', icon: FileText, tag: 'Completo' }, { name: 'Alertas y Riesgos', desc: 'Consolidado de desviaciones estratégicas', icon: ShieldAlert, tag: 'Semanal' }]
  return <><PageIntro eyebrow="Informes estratégicos" title="Centro de reportes" description="Genera informes claros y listos para compartir con los equipos directivos." action={<button className="btn-primary"><Plus size={16} /> Crear reporte</button>} /><div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">{reports.map(item => <div key={item.name} className="card-pad group"><div className="mb-6 flex items-start justify-between"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-gen/10 text-gen transition group-hover:bg-gen group-hover:text-white"><item.icon size={21} /></span><span className="rounded-full bg-slate-50 px-2.5 py-1 text-[10px] font-bold text-slate-400">{item.tag}</span></div><h3 className="text-sm font-bold text-slate-700">{item.name}</h3><p className="mt-2 min-h-10 text-xs leading-5 text-slate-400">{item.desc}</p><button className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 py-2.5 text-xs font-bold text-slate-500 hover:border-gen hover:text-gen"><Upload size={14} /> Generar reporte</button></div>)}</div><div className="card-pad mt-6"><ChartHeader title="Reportes recientes" subtitle="Documentos generados durante los últimos 30 días" /><div className="space-y-2">{['Informe Ejecutivo · Mayo 2026', 'Cumplimiento por Áreas · Q2 2026', 'Alertas y Riesgos · Semana 22'].map((item, i) => <div key={item} className="flex items-center gap-3 rounded-xl border border-slate-100 p-3 hover:bg-slate-50"><span className="grid h-9 w-9 place-items-center rounded-lg bg-red-50 text-red-500"><FileText size={16} /></span><div className="flex-1"><p className="text-xs font-bold text-slate-700">{item}</p><p className="mt-0.5 text-[10px] text-slate-400">Generado el {3 - i} de junio de 2026</p></div><button className="text-xs font-bold text-gen">Descargar</button></div>)}</div></div></>
}

function LeaderDashboard() {
  const location = useLocation()
  const leaders = Array.from(new Set(indicators.map(item => item.owner))).map(name => {
    const firstIndicator = indicators.find(item => item.owner === name)
    return { name, area: firstIndicator?.area || 'Sin área' }
  })
  const initialLeader = leaders.find(item => item.name === location.state?.leader)?.name || leaders[0]?.name
  const [selectedLeader, setSelectedLeader] = useState(initialLeader)
  const leader = leaders.find(item => item.name === selectedLeader) || leaders[0]
  const leaderIndicators = indicators.filter(item => item.owner === selectedLeader)
  const leaderAlerts = alerts.filter(item => item.owner === selectedLeader)
  const compliance = averageProgress(leaderIndicators)
  const completed = leaderIndicators.filter(item => item.status === 'Cumplido').length
  const pending = leaderIndicators.filter(item => item.status === 'En seguimiento' || item.status === 'Pendiente').length
  const priority = leaderIndicators.find(item => item.status === 'Vencido') || leaderIndicators.find(item => item.status === 'En riesgo') || leaderIndicators.find(item => item.status === 'En seguimiento') || leaderIndicators[0]
  const performanceData = evolutionData.map((point, index) => ({ ...point, value: Math.max(0, Math.min(100, compliance - (evolutionData.length - index - 1) * 3)) }))
  const firstName = selectedLeader?.split(' ')[0] || 'Líder'

  return <>
    <PageIntro eyebrow="Vista por Líder" title={`Hola, ${firstName}`} description="Resumen de tus indicadores y compromisos estratégicos." action={<select value={selectedLeader} onChange={event => setSelectedLeader(event.target.value)} className="field min-w-72 !py-3">{leaders.map(item => <option key={item.name} value={item.name}>{item.name} - {item.area}</option>)}</select>} />
    <div className="card-pad mb-6 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
      <div><p className="label">Líder seleccionado</p><h3 className="text-xl font-bold text-slate-900">{selectedLeader}</h3><p className="mt-1 text-sm font-medium text-slate-400">{leader.area}</p></div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4"><Summary label="Área" value={leader.area} /><Summary label="Indicadores" value={leaderIndicators.length} /><Summary label="Cumplimiento" value={`${compliance}%`} /><Summary label="Alertas" value={leaderAlerts.length} /></div>
    </div>
    <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4"><MetricCard label="Mis indicadores" value={leaderIndicators.length} icon={Target} tone="navy" /><MetricCard label="Cumplimiento promedio" value={`${compliance}%`} icon={CircleGauge} tone="green" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="amber" /><MetricCard label="Alertas" value={leaderAlerts.length} icon={Bell} tone="red" /></div>
    <div className="mb-6 grid gap-6 xl:grid-cols-[1.3fr_.7fr]"><div className="card-pad"><ChartHeader title="Desempeño del líder" subtitle={`Evolución de cumplimiento - ${leader.area}`} /><div className="h-[260px]"><ResponsiveContainer><AreaChart data={performanceData}><defs><linearGradient id="personal" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#08086B" stopOpacity={0.2}/><stop offset="95%" stopColor="#08086B" stopOpacity={0}/></linearGradient></defs><CartesianGrid vertical={false} stroke="#EEF0E8" /><XAxis dataKey="month" axisLine={false} tickLine={false} /><YAxis axisLine={false} tickLine={false} /><Tooltip /><Area dataKey="value" stroke="#08086B" strokeWidth={3} fill="url(#personal)" /></AreaChart></ResponsiveContainer></div></div><div className="card-pad bg-navy text-white"><Zap className="mb-5 text-[#B5C187]" /><p className="text-xs font-bold uppercase tracking-wider text-white/40">Próxima prioridad</p><h3 className="mt-3 text-xl font-bold">{priority?.name || 'Sin prioridad activa'}</h3><p className="mt-3 text-sm leading-6 text-white/55">{priority ? `${priority.area} · vence ${priority.due} · estado ${priority.status}` : 'No hay indicadores asignados para este líder.'}</p><div className="mt-7"><Progress value={priority?.progress || 0} color={priority?.progress < 75 ? 'bg-red-500' : priority?.progress < 90 ? 'bg-amber-500' : 'bg-[#B5C187]'} /></div></div></div>
    <IndicatorTable title={`Indicadores de ${leader.area}`} items={leaderIndicators} />
  </>
}

function Administration() {
  return <><PageIntro eyebrow="Gobierno BSC" title="Administración" description="Gestiona parámetros generales, responsables y configuración operativa de la plataforma." /><div className="grid gap-5 md:grid-cols-3"><div className="card-pad"><Users className="mb-4 text-gen" size={22} /><h3 className="section-title">Usuarios y roles</h3><p className="mt-2 text-sm leading-6 text-slate-500">Administra líderes, áreas y permisos de consulta.</p></div><div className="card-pad"><Target className="mb-4 text-gen" size={22} /><h3 className="section-title">Catálogo estratégico</h3><p className="mt-2 text-sm leading-6 text-slate-500">Mantén objetivos, indicadores y periodicidades.</p></div><div className="card-pad"><Bell className="mb-4 text-gen" size={22} /><h3 className="section-title">Reglas de alertas</h3><p className="mt-2 text-sm leading-6 text-slate-500">Configura vencimientos y umbrales de cumplimiento.</p></div></div></>
}

const splashMessages = [
  'Cargando indicadores...',
  'Preparando seguimiento...',
  'Analizando cumplimiento...',
  'Generando dashboard ejecutivo...',
]

function GenWatermark({ className = '', opacity = 'opacity-[0.08]' }) {
  return <img src={IsotipoGenBlanco} alt="" aria-hidden="true" draggable="false" className={`pointer-events-none select-none gen-watermark-filter ${opacity} ${className}`} />
}

function SplashScreen() {
  const [messageIndex, setMessageIndex] = useState(0)

  useEffect(() => {
    const interval = window.setInterval(() => {
      setMessageIndex(index => (index + 1) % splashMessages.length)
    }, 1100)

    return () => window.clearInterval(interval)
  }, [])

  return <main className="relative grid min-h-screen place-items-center overflow-hidden bg-[#F6F7F3] px-6 py-10 text-center">
    <GenWatermark opacity="opacity-[0.06]" className="absolute left-1/2 top-1/2 w-[520px] max-w-[60vw] -translate-x-1/2 -translate-y-1/2" />
    <section className="relative z-10 flex w-full max-w-xl flex-col items-center">
      <img src={LogoGenVerde} alt="GEN" className="mb-10 h-10 w-auto" />
      <p className="text-[13px] font-bold uppercase tracking-[0.22em] text-gen/75">Gestión Estratégica</p>
      <h1 className="mt-3 text-4xl font-black tracking-tight text-slate-900 sm:text-5xl">Balanced Scorecard</h1>
      <div className="mt-10 h-7 overflow-hidden">
        <p key={splashMessages[messageIndex]} className="splash-message text-sm font-semibold text-slate-500">{splashMessages[messageIndex]}</p>
      </div>
      <div className="mt-7 w-full max-w-sm">
        <div className="corporate-loader h-2 overflow-hidden rounded-full bg-[#E5E8DA]">
          <span className="block h-full rounded-full bg-gen" />
        </div>
        <div className="mt-4 flex items-center justify-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full bg-gen/35" />
          <span className="h-1.5 w-10 rounded-full bg-gen/80" />
          <span className="h-1.5 w-1.5 rounded-full bg-navy/25" />
        </div>
      </div>
    </section>
  </main>
}

function LoginScreen({ onLogin }) {
  const [credentials, setCredentials] = useState({ user: '', password: '' })

  const demoAccess = [
    { label: 'Gerencia General', user: 'gerencia.general', initials: 'GG' },
    { label: 'Líder de Área', user: 'lider.area', initials: 'LA' },
  ]

  function submit(event) {
    event.preventDefault()
    onLogin(credentials)
  }

  function useDemo(user) {
    const demoCredentials = { user, password: 'demo2026' }
    setCredentials(demoCredentials)
    window.setTimeout(() => onLogin(demoCredentials), 160)
  }

  return <main className="grid min-h-screen bg-[#F6F7F3] lg:grid-cols-[60%_40%]">
    <section className="relative isolate flex min-h-[48vh] overflow-hidden bg-gen px-6 py-10 text-white sm:px-10 lg:min-h-screen lg:px-14">
      <img src={IsotipoGenBlanco} alt="" aria-hidden="true" draggable="false" className="pointer-events-none absolute bottom-10 right-10 z-0 w-[min(520px,58vw)] max-w-none select-none opacity-[0.08]" />
      <div className="relative z-10 flex max-w-3xl flex-col justify-between">
        <img src={LogoGenBlanco} alt="GEN" className="h-10 w-fit" />
        <div className="py-12 lg:py-0">
          <p className="text-[13px] font-bold uppercase tracking-[0.22em] text-white/60">Gestión Estratégica</p>
          <h1 className="mt-4 max-w-2xl text-4xl font-black tracking-tight sm:text-5xl xl:text-6xl">Balanced Scorecard</h1>
          <p className="mt-6 max-w-2xl text-base leading-7 text-white/72 sm:text-lg">Centralice la gestion de indicadores, seguimiento y cumplimiento estrategico de toda la organizacion.</p>
          <div className="mt-10 grid max-w-2xl grid-cols-2 gap-3 sm:grid-cols-5">
            {['Indicadores', 'Seguimiento', 'Cumplimiento', 'Alertas', 'Reportes'].map(item => <div key={item} className="rounded-lg border border-white/10 bg-white/[0.08] px-3 py-3 backdrop-blur-sm">
              <Check className="mb-3 text-[#D7DEC0]" size={17} />
              <p className="text-xs font-bold text-white/85">{item}</p>
            </div>)}
          </div>
        </div>
        <p className="text-xs font-semibold text-white/40">Plataforma ejecutiva GEN</p>
      </div>
    </section>
    <section className="flex items-center justify-center px-5 py-10 sm:px-8">
      <form onSubmit={submit} className="relative w-full max-w-md overflow-hidden rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_24px_70px_rgba(31,41,55,0.12)] sm:p-8">
        <div className="absolute right-6 top-6 h-16 w-16 rounded-full bg-gen/10" />
        <div className="relative">
          <p className="text-[11px] font-bold uppercase tracking-[0.18em] text-gen">Acceso seguro</p>
          <h2 className="mt-2 text-2xl font-black text-slate-900">Ingresar al sistema</h2>
          <p className="mt-2 text-sm leading-6 text-slate-500">Seleccione un perfil demo o ingrese sus credenciales corporativas.</p>
        </div>
        <div className="relative mt-7 space-y-4">
          <label><span className="label">Usuario</span><input value={credentials.user} onChange={event => setCredentials({ ...credentials, user: event.target.value })} className="field" placeholder="usuario@gen.com" /></label>
          <label><span className="label">Contraseña</span><input type="password" value={credentials.password} onChange={event => setCredentials({ ...credentials, password: event.target.value })} className="field" placeholder="********" /></label>
          <button type="submit" className="btn-primary w-full !bg-[#818E53] !py-3.5 hover:!bg-[#738048]">Ingresar</button>
        </div>
        <div className="relative mt-7 border-t border-slate-100 pt-6">
          <p className="mb-3 text-[11px] font-bold uppercase tracking-[0.16em] text-slate-400">Acceso rápido demo</p>
          <div className="grid gap-3 sm:grid-cols-2">
            {demoAccess.map(item => <button key={item.user} type="button" onClick={() => useDemo(item.user)} className="flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-left transition hover:border-gen/40 hover:bg-gen/5">
              <span className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-navy text-xs font-black text-white">{item.initials}</span>
              <span className="min-w-0 text-xs font-bold text-slate-700">{item.label}</span>
            </button>)}
          </div>
        </div>
      </form>
    </section>
  </main>
}

export default function App() {
  const [phase, setPhase] = useState('splash')
  const [authenticated, setAuthenticated] = useState(false)
  const [profile, setProfile] = useState({ role: 'manager', name: 'Ana Martínez', title: 'Gerencia General', initials: 'AM' })
  const navigate = useNavigate()

  useEffect(() => {
    const timer = window.setTimeout(() => setPhase('login'), 3600)
    return () => window.clearTimeout(timer)
  }, [])

  function handleLogin(credentials = { user: 'ana.martinez' }) {
    const leaderOwner = indicators.find(item => item.owner.includes('Diana'))?.owner || 'Diana Gomez'
    const nextProfile = credentials.user === 'lider.area'
      ? { role: 'leader', name: leaderOwner, title: 'Líder de Área', initials: 'DG' }
      : { role: 'manager', name: 'Ana Martínez', title: 'Gerencia General', initials: 'AM' }
    window.localStorage.setItem('token', 'gen-demo-token')
    window.localStorage.setItem('user', JSON.stringify({ ...nextProfile, username: credentials.user }))
    setProfile(nextProfile)
    setAuthenticated(true)
    navigate(nextProfile.role === 'leader' ? '/mis-indicadores' : '/')
  }

  function handleLogout() {
    window.localStorage.removeItem('token')
    window.localStorage.removeItem('user')
    window.sessionStorage.removeItem('token')
    window.sessionStorage.removeItem('user')
    setAuthenticated(false)
    setPhase('login')
    navigate('/login')
  }

  if (phase === 'splash') return <SplashScreen />
  if (!authenticated) return <LoginScreen onLogin={handleLogin} />

  return <AppShell onLogout={handleLogout} profile={profile} />
}












