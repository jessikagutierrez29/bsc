import { useEffect, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation, useNavigate, useParams } from 'react-router-dom'
import {
  Activity, AlertCircle, ArrowLeft, ArrowRight, BarChart3, Bell, BookOpen, Check,
  CheckCircle2, ChevronDown, ChevronRight, CircleGauge, Clock3, FileBarChart,
  Eye, FileText, Flag, LayoutDashboard, LogOut, Menu, MoreHorizontal, Pencil,
  Plus, CirclePlus, Search, Settings, ShieldAlert, Sparkles, Target, TrendingUp, Upload,
  UserRound, Users, XCircle, Zap,
} from 'lucide-react'
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { IsotipoGenBlanco, LogoGenBlanco, LogoGenVerde } from './assets/logos'
import ProtectedRoute from './components/ProtectedRoute'
import Watermark from './components/Watermark'
import { useAuth } from './contexts/AuthContext'
import { SmartKrCreatePage, SmartKrDetailPage, SmartObjectivesPage } from './SmartConfiguration'
import { formatMeta, formatValueByType } from './utils/formatters'
import { alerts, evolutionData, indicators } from './data'
import { dismissAlert, generateAlerts, getAlerts, resolveAlert } from './services/alertService'
import { getAuditLogs } from './services/auditLogService'
import {
  createArea, createIndicatorType, createPeriodicity, createUser,
  deleteArea, deleteIndicatorType, deletePeriodicity, deleteUser,
  getCatalogs, updateArea, updateIndicatorType, updatePeriodicity, updateUser,
} from './services/catalogService'
import { getDashboardData } from './services/dashboardService'
import { getFollowupHistory, getPendingFollowups, submitFollowup } from './services/followupService'
import { createIndicator, deleteIndicator, getIndicators, updateIndicator } from './services/indicatorService'
import { createIndicatorVariable, deleteIndicatorVariable, getIndicatorVariables, updateIndicatorVariable } from './services/indicatorVariableService'
import { createKeyResult, deleteKeyResult, getKeyResults, updateKeyResult } from './services/keyResultService'
import { createObjective, deleteObjective, getObjectives, updateObjective } from './services/objectiveService'
import { createPerspective, deletePerspective, getPerspectives as getStrategicPerspectives, updatePerspective } from './services/perspectiveService'
import { createResourceGap, deleteResourceGap, getResourceGaps, updateResourceGap } from './services/resourceGapService'
import { createResource, deleteResource, getResources, updateResource } from './services/resourceService'
import { getSmartKeyResult } from './services/smartBscService'
import { createStrategicPeriod, deleteStrategicPeriod, getStrategicPeriods, updateStrategicPeriod } from './services/strategicPeriodService'
import { createStrategicAction, deleteStrategicAction, getStrategicActions, updateStrategicAction } from './services/strategicActionService'

const qualityNavItems = [
  { label: 'Configuración', icon: Settings, to: '/configuracion' },
  { label: 'Crear Objetivo SMART', icon: Plus, to: '/configuracion/objetivos-smart' },
  { label: 'Cumplimiento', icon: CheckCircle2, to: '/cumplimiento' },
  { label: 'Vista por Líder', icon: Users, to: '/resumen-lider' },
  { label: 'Reportes', icon: FileBarChart, to: '/reportes' },
]

const managementNavItems = [
  { label: 'Resumen Ejecutivo', icon: LayoutDashboard, to: '/' },
  { label: 'Cumplimiento', icon: CheckCircle2, to: '/cumplimiento' },
  { label: 'Reportes', icon: FileBarChart, to: '/reportes' },
  { label: 'Vista por Líder', icon: Users, to: '/vista-lider' },
  { label: 'Administración', icon: Settings, to: '/administracion/areas' },
]

const leaderNavItems = [
  { label: 'Mis indicadores', icon: Target, to: '/mis-indicadores' },
  { label: 'Seguimiento', icon: TrendingUp, to: '/seguimiento' },
  { label: 'Cumplimiento', icon: CheckCircle2, to: '/cumplimiento' },
  { label: 'Mi Dashboard', icon: LayoutDashboard, to: '/mi-dashboard' },
]

const defaultWizardCatalogs = {
  keyResults: [
    { id: 'KR 1', name: 'KR 1' },
    { id: 'KR 2', name: 'KR 2' },
    { id: 'KR 3', name: 'KR 3' },
    { id: 'KR 4', name: 'KR 4' },
    { id: 'KR 5', name: 'KR 5' },
  ],
  periodicities: [
    { id: 1, name: 'Mensual' },
    { id: 2, name: 'Trimestral' },
    { id: 3, name: 'Semestral' },
    { id: 4, name: 'Anual' },
  ],
  indicatorTypes: [
    { id: 1, name: 'Estratégico' },
    { id: 2, name: 'Específico' },
  ],
  targetDirections: [
    { id: 'GREATER_IS_BETTER', name: 'Mayor o igual que la meta' },
    { id: 'LESS_IS_BETTER', name: 'Menor o igual que la meta' },
    { id: 'EQUAL_TO_TARGET', name: 'Igual a la meta' },
  ],
  measurementUnits: [
    { id: 'Porcentaje', name: 'Porcentaje' },
    { id: 'Pesos', name: 'Pesos' },
    { id: 'Número', name: 'Número' },
    { id: 'Días', name: 'Días' },
    { id: 'Horas', name: 'Horas' },
    { id: 'Cantidad', name: 'Cantidad' },
  ],
}

const hiddenTechnicalPerspectiveNames = ['Perspectiva base']

const statusStyle = {
  Cumplido: 'bg-green-50 text-green-700 border-green-100',
  'En riesgo': 'bg-amber-50 text-amber-700 border-amber-100',
  'En Riesgo': 'bg-amber-50 text-amber-700 border-amber-100',
  Vencido: 'bg-red-50 text-red-700 border-red-100',
  'No Cumplido': 'bg-red-50 text-red-700 border-red-100',
  'En seguimiento': 'bg-gen/10 text-gen border-gen/20',
  CONFIGURADO: 'bg-slate-50 text-slate-600 border-slate-100',
  'EN SEGUIMIENTO': 'bg-gen/10 text-gen border-gen/20',
  FINALIZADO: 'bg-slate-100 text-slate-700 border-slate-200',
  Pendiente: 'bg-slate-50 text-slate-600 border-slate-100',
  Registrado: 'bg-sky-50 text-sky-700 border-sky-100',
  Aprobado: 'bg-green-50 text-green-700 border-green-100',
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

function getNavItemsForRole(profile) {
  if (profile?.backendRole === 'LEADER') return leaderNavItems
  if (profile?.backendRole === 'QUALITY') return qualityNavItems
  return managementNavItems
}

function OperationalEmpty({ title, description }) {
  return <><Watermark /><PageIntro eyebrow="Información operativa" title={title} description={description} /><div className="card-pad text-center"><p className="text-sm font-semibold text-slate-400">No hay información disponible.</p></div></>
}

function AppShell({ onLogout, profile }) {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [logoutOpen, setLogoutOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const isLeader = profile?.role === 'leader'
  const dashboardRoute = isLeader ? '/mis-indicadores' : '/'
  const navItems = getNavItemsForRole(profile)
  const pageName = navItems.find(item => location.pathname === item.to || location.pathname.startsWith(`${item.to}/`))?.label || 'Detalle'
  const initials = profile?.initials || 'AM'
  const hideHeaderSearch = location.pathname === '/seguimiento'

  function openProfile() {
    setUserMenuOpen(false)
    navigate(dashboardRoute)
  }

  function requestLogout() {
    setUserMenuOpen(false)
    setLogoutOpen(true)
  }

  function confirmLogout() {
    setLogoutOpen(false)
    onLogout()
  }

  return <div className="flex h-screen min-h-screen overflow-hidden bg-canvas" style={{ '--shell-sidebar-width': collapsed ? '84px' : '248px' }}>
    {mobileOpen && <button aria-label="Cerrar navegación" onClick={() => setMobileOpen(false)} className="fixed inset-0 z-30 bg-slate-900/30 lg:hidden" />}
    <aside className={`fixed inset-y-0 left-0 z-40 flex h-screen shrink-0 flex-col overflow-hidden bg-gen text-white transition-all duration-300 lg:relative lg:inset-auto lg:translate-x-0 ${collapsed ? 'w-[84px]' : 'w-[248px]'} ${mobileOpen ? 'translate-x-0' : '-translate-x-full'}`}>
      <Watermark variant="sidebar" />
      <div className={`relative z-10 flex min-h-[118px] items-center px-5 pt-2 ${collapsed ? 'justify-center' : 'justify-between gap-3'}`}>
        <SidebarHeader compact={collapsed} />
        {!collapsed && <button onClick={() => setCollapsed(true)} className="hidden shrink-0 rounded-lg p-1 text-white/35 transition hover:bg-white/10 hover:text-white/80 lg:block"><ArrowLeft size={14} /></button>}
      </div>
      <nav className="relative z-10 flex-1 space-y-1.5 overflow-hidden px-3 py-4">
        {navItems.map(item => <div key={item.to}>
          {!collapsed && item.section && <p className="mb-1 mt-4 px-3 text-[9px] font-bold uppercase tracking-[.16em] text-white/35 first:mt-0">{item.section}</p>}
          <NavLink to={item.to} end={item.to === '/configuracion'} onClick={() => setMobileOpen(false)} className={({ isActive }) => `group relative flex min-h-10 items-center gap-3 rounded-xl px-3 py-2 transition ${isActive ? 'bg-white text-gen shadow-lg shadow-black/5' : 'text-white/70 hover:bg-white/10 hover:text-white'} ${collapsed ? 'justify-center' : ''}`}>
            <item.icon size={18} strokeWidth={2.2} />
            {!collapsed && <span className="text-xs font-semibold">{item.label}</span>}
            {collapsed && <span className="pointer-events-none absolute left-[68px] z-50 hidden whitespace-nowrap rounded-lg bg-slate-900 px-3 py-1.5 text-xs text-white shadow-xl group-hover:block">{item.label}</span>}
          </NavLink>
        </div>)}
      </nav>
      <div className="relative z-10 p-3 pb-5">
        {profile?.backendRole !== 'QUALITY' && profile?.backendRole !== 'LEADER' && <NavLink to={dashboardRoute} className={`flex items-center gap-3 rounded-xl p-3 text-white/75 hover:bg-white/10 hover:text-white ${collapsed ? 'justify-center' : ''}`}>
          <UserRound size={19} />{!collapsed && <span className="text-sm font-semibold">Mi dashboard</span>}
        </NavLink>}
        {collapsed && <button onClick={() => setCollapsed(false)} className="mt-2 grid h-10 w-full place-items-center rounded-xl bg-white/10 text-white"><ArrowRight size={17} /></button>}
      </div>
    </aside>
    <div className="flex h-screen min-w-0 flex-1 flex-col overflow-hidden bg-canvas transition-all duration-300">
      <header className="workspace-header z-20 flex h-[82px] shrink-0 items-center justify-between px-4 backdrop-blur-xl sm:px-7">
        <div className="flex items-center gap-3">
          <button onClick={() => setMobileOpen(true)} className="rounded-xl border border-slate-200 p-2.5 text-slate-500 lg:hidden"><Menu size={18} /></button>
          <div><img src={LogoGenVerde} alt="GEN" className="mb-1 h-5 w-auto" /><h1 className="text-lg font-bold text-slate-800">{pageName}</h1></div>
        </div>
        <div className="flex items-center gap-2 sm:gap-4">
          {!hideHeaderSearch && <div className="relative hidden md:block"><Search className="absolute left-3 top-2.5 text-slate-400" size={17} /><input className="w-56 rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-9 pr-4 text-sm outline-none focus:border-gen" placeholder={profile?.backendRole === 'QUALITY' ? 'Buscar objetivo SMART...' : 'Buscar indicador...'} /></div>}
          {!hideHeaderSearch && <div className="hidden h-8 w-px bg-slate-200 sm:block" />}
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
                  <button onClick={() => { setUserMenuOpen(false); navigate(profile?.backendRole === 'QUALITY' ? '/configuracion' : (isLeader ? '/mis-indicadores' : '/administracion/areas')) }} className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-bold text-slate-600 transition hover:bg-gen/5 hover:text-gen"><Settings size={17} /> Configuración</button>
                </div>
                <div className="border-t border-slate-100 p-2">
                  <button onClick={requestLogout} className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-bold text-red-600 transition hover:bg-red-50"><LogOut size={17} /> Cerrar Sesión</button>
                </div>
              </div>
            </>}
          </div>
        </div>
      </header>
      <main className="workspace-main relative isolate -mt-px min-h-0 flex-1 overflow-y-auto overflow-x-hidden">
        <div className="workspace-content mx-auto box-border w-full max-w-[1600px] min-w-0 px-4 sm:px-7">
        <Routes>
          <Route path="/" element={profile?.backendRole === 'LEADER' ? <Navigate to="/mis-indicadores" replace /> : <><Watermark /><Dashboard profile={profile} /></>} />
          <Route path="/mis-indicadores" element={<><Watermark />{profile?.backendRole === 'LEADER' ? <LeaderIndicatorsPage profile={profile} /> : <ExecutiveIndicatorsBank profile={profile} />}</>} />
          <Route path="/mi-dashboard" element={<><Watermark /><Dashboard profile={profile} /></>} />
          <Route path="/indicadores" element={profile?.backendRole === 'MANAGEMENT' ? <Navigate to="/cumplimiento" replace /> : <ExecutiveIndicatorsBank profile={profile} />} />
          <Route path="/seguimiento" element={<Tracking profile={profile} />} />
          <Route path="/seguimiento/:id" element={<Navigate to={`/indicadores/${location.pathname.split('/').pop()}`} replace />} />
          <Route path="/cumplimiento" element={<><Watermark />{profile?.backendRole === 'LEADER' ? <LeaderCompliancePage profile={profile} /> : <ExecutiveIndicatorsBank profile={profile} />}</>} />
          <Route path="/indicadores/:indicatorId" element={<IndicatorDetailPage profile={profile} />} />
          <Route path="/reportes" element={profile?.backendRole === 'LEADER' ? <Navigate to="/mis-indicadores" replace /> : <><Watermark /><Reports profile={profile} /></>} />
          <Route path="/vista-lider" element={profile?.backendRole === 'LEADER' ? <Navigate to="/mis-indicadores" replace /> : <><Watermark /><LeaderDashboard profile={profile} /></>} />
          <Route path="/configuracion" element={<Administration profile={profile} initialModule="areas" title="Configuración" />} />
          <Route path="/configuracion/" element={<Administration profile={profile} initialModule="areas" title="Configuración" />} />
          {profile?.backendRole === 'MANAGEMENT' && <>
            <Route path="/administracion" element={<Navigate to="/administracion/areas" replace />} />
            <Route path="/administracion/areas" element={<Administration profile={profile} initialModule="areas" title="Administración" />} />
            <Route path="/administracion/usuarios" element={<Administration profile={profile} initialModule="users" title="Administración" />} />
            <Route path="/administracion/catalogos" element={<Administration profile={profile} initialModule="objectives" title="Administración" />} />
          </>}
          {profile?.backendRole === 'QUALITY' && <>
            <Route path="/configuracion/objetivos-smart" element={<SmartObjectivesPage />} />
            <Route path="/configuracion/objetivos-smart/:id" element={<SmartObjectivesPage mode="detail" />} />
            <Route path="/configuracion/objetivos-smart/:id/kr/nuevo" element={<SmartKrCreatePage />} />
            <Route path="/configuracion/objetivos-smart/:id/kr/:krId" element={<SmartKrDetailPage />} />
            <Route path="/configuracion/areas" element={<Administration profile={profile} initialModule="areas" title="Áreas" />} />
            <Route path="/configuracion/lideres" element={<Administration profile={profile} initialModule="users" title="Líderes" />} />
            <Route path="/configuracion/reglas-seguimiento" element={<Navigate to="/configuracion" replace />} />
            <Route path="/configuracion/periodos" element={<Navigate to="/configuracion" replace />} />
            <Route path="/configuracion/perspectivas" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/configuracion/objetivos" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/configuracion/kr" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/indicadores/configurar" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/indicadores/configurar/:indicatorId" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/indicadores/crear" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/indicadores/variables" element={<Navigate to="/configuracion/objetivos-smart" replace />} />
            <Route path="/seguimientos/lideres" element={<Tracking profile={profile} />} />
            <Route path="/seguimientos/evidencias" element={<EvidenceLibrary />} />
            <Route path="/resumen-lider" element={<><Watermark /><LeaderDashboard profile={profile} /></>} />
            <Route path="/seguimientos/pendientes" element={<Navigate to="/seguimientos/lideres" replace />} />
            <Route path="/seguimientos/reportados" element={<Navigate to="/seguimientos/lideres" replace />} />
            <Route path="/operacion/recursos" element={<Navigate to="/" replace />} />
            <Route path="/operacion/brechas" element={<Navigate to="/" replace />} />
            <Route path="/operacion/acciones" element={<Navigate to="/" replace />} />
            <Route path="/auditoria" element={<Navigate to="/seguimientos/lideres" replace />} />
            <Route path="/administracion" element={<Navigate to="/administracion/areas" replace />} />
            <Route path="/administracion/areas" element={<Navigate to="/configuracion/areas" replace />} />
            <Route path="/administracion/usuarios" element={<Navigate to="/configuracion/lideres" replace />} />
            <Route path="/administracion/catalogos" element={<Navigate to="/configuracion/areas" replace />} />
          </>}
          <Route path="*" element={<Navigate to={isLeader ? '/mis-indicadores' : '/'} replace />} />
        </Routes>
        </div>
      </main>
    </div>
    {logoutOpen && <div className="fixed inset-0 z-[70] grid place-items-center bg-slate-900/35 px-4">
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
    <div><p className="mb-1 text-[11px] font-bold uppercase tracking-[.16em] text-gen">{eyebrow}</p><h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-[28px]">{title}</h2>{description && <p className="mt-2 max-w-3xl text-sm font-medium leading-6 text-slate-500">{description}</p>}</div>{action}
  </div>
}

function MetricCard({ label, value, icon: Icon, tone = 'gen', trend, compact = false }) {
  const tones = { gen: 'bg-gen/10 text-gen', green: 'bg-green-50 text-green-600', amber: 'bg-amber-50 text-amber-600', red: 'bg-red-50 text-red-600', blue: 'bg-slate-50 text-slate-600', navy: 'bg-slate-50 text-slate-700' }
  return <div className={`card transition hover:-translate-y-0.5 hover:shadow-lg ${compact ? 'p-2.5' : 'p-4'}`}>
    <div className={`flex items-start justify-between ${compact ? 'mb-2' : 'mb-4'}`}><span className={`grid place-items-center rounded-xl ${tones[tone]} ${compact ? 'h-7 w-7' : 'h-9 w-9'}`}><Icon size={compact ? 14 : 17} /></span>{trend && <span className="rounded-full bg-green-50 px-2 py-1 text-[10px] font-bold text-green-600">{trend}</span>}</div>
    <p className={`${compact ? 'text-xl' : 'text-2xl'} font-bold tracking-tight text-slate-900`}>{value}</p><p className={`${compact ? 'mt-0.5 text-[11px]' : 'mt-1 text-xs'} font-medium text-slate-400`}>{label}</p>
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

function OverachievementBadge({ compact = false }) {
  return <span className={`inline-flex items-center gap-1 rounded-full border border-amber-200 bg-amber-50 text-[10px] font-bold text-amber-700 ${compact ? 'px-2 py-0.5' : 'px-2.5 py-1'}`}><Sparkles size={11} /> Sobrecumplido</span>
}

const allLeadersOption = 'Todos los líderes'
const defaultKrTitles = ['KR 1', 'KR 2', 'KR 3', 'KR 4', 'KR 5']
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
  const measured = items.filter(item => item.progress !== null && item.progress !== undefined && Number.isFinite(Number(item.progress)))
  if (!measured.length) return 0
  return Math.round(measured.reduce((sum, item) => sum + Number(item.progress), 0) / measured.length)
}

function getDefaultKeyResults(rows = []) {
  return defaultKrTitles
    .map(title => rows.find(item => item.title === title))
    .filter(Boolean)
}

function buildLeaderRanking(items) {
  const measuredItems = items.filter(item => item.progress !== null && item.progress !== undefined && Number.isFinite(Number(item.progress)))
  const grouped = measuredItems.reduce((acc, item) => {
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
  const measuredItems = items.filter(item => item.progress !== null && item.progress !== undefined && Number.isFinite(Number(item.progress)))
  const grouped = measuredItems.reduce((acc, item) => {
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
  const measuredItems = items.filter(item => item.progress !== null && item.progress !== undefined && Number.isFinite(Number(item.progress)))
  const grouped = measuredItems.reduce((acc, item) => {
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

function Dashboard({ profile }) {
  const [selectedLeader, setSelectedLeader] = useState(allLeadersOption)
  const [selectedArea, setSelectedArea] = useState('Todas las áreas')
  const [selectedType, setSelectedType] = useState('Todos')
  const [state, setState] = useState({ loading: true, error: '', indicators: [], catalogs: null, keyResults: [], pending: [], histories: {} })
  const navigate = useNavigate()
  const isLeader = profile?.backendRole === 'LEADER' || profile?.role === 'leader'
  const canFilter = !isLeader

  useEffect(() => {
    let active = true

    async function loadDashboard() {
      setState(current => ({ ...current, loading: true, error: '' }))
      try {
        const [indicatorRows, catalogs, keyResults, pendingRows] = await Promise.all([getIndicators(), getCatalogs(), getKeyResults(), getPendingFollowups()])
        const histories = {}
        await Promise.all(indicatorRows.map(async indicator => {
          try {
            histories[indicator.id] = await getFollowupHistory(indicator.id)
          } catch {
            histories[indicator.id] = []
          }
        }))
        if (active) setState({ loading: false, error: '', indicators: indicatorRows, catalogs, keyResults, pending: pendingRows, histories })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar el dashboard.' }))
      }
    }

    loadDashboard()
    return () => { active = false }
  }, [])

  const mappedIndicators = state.indicators.map(indicator => {
    const mapped = mapIndicatorForBank(indicator, state.catalogs, state.keyResults, state.histories[indicator.id] || [])
    const pendingFollowup = state.pending.find(item => String(item.indicator_id) === String(indicator.id) || (sameName(item.indicator_name, indicator.name) && sameName(item.leader_name, mapped.owner)))
    return { ...mapped, pendingFollowup, pendingDueDate: pendingFollowup?.due_date }
  })
  const visibleByRole = isLeader ? mappedIndicators.filter(item => sameName(item.owner, profile?.name) || String(state.indicators.find(row => row.id === item.id)?.assigned_user_id) === String(profile?.id)) : mappedIndicators
  const leaderOptions = [allLeadersOption, ...Array.from(new Set(visibleByRole.map(item => item.owner).filter(Boolean)))]
  const areaOptions = ['Todas las áreas', ...Array.from(new Set(visibleByRole.map(item => item.area).filter(Boolean)))]
  const typeOptions = [{ value: 'Todos', label: 'Todos' }, { value: 'Estratégico', label: 'Estratégicos' }, { value: 'Específico', label: 'Específicos' }]
  const filteredIndicators = visibleByRole.filter(item =>
    (isLeader || selectedLeader === allLeadersOption || item.owner === selectedLeader)
    && (selectedArea === 'Todas las áreas' || item.area === selectedArea)
    && (selectedType === 'Todos' || item.objectiveType === selectedType)
  )
  const indicatorIds = new Set(filteredIndicators.map(item => String(item.id)))
  const filteredPending = state.pending.filter(item => indicatorIds.has(String(item.indicator_id)) || filteredIndicators.some(indicator => sameName(indicator.name, item.indicator_name) && sameName(indicator.owner, item.leader_name)))
  const compliance = averageProgress(filteredIndicators)
  const completedCount = filteredIndicators.filter(item => item.measurement && (item.measurementStatus === 'Cumplido' || Number(item.progress) >= 100)).length
  const overachievedCount = filteredIndicators.filter(item => item.isOverachieved).length
  const riskCount = filteredIndicators.filter(item => item.measurement && (item.measurementStatus === 'En riesgo' || Number(item.progress) < 80)).length
  const expiredCount = filteredIndicators.filter(item => item.status === 'FINALIZADO').length + filteredPending.filter(item => Number(item.days_overdue || 0) > 0).length
  const upcomingCount = filteredPending.filter(item => Number(item.days_overdue || 0) <= 0).length
  const leaderRows = buildExecutiveLeaderRows(filteredIndicators, filteredPending)
  const areaRows = buildExecutiveAreaRows(filteredIndicators)
  const podiumRows = buildExecutivePodiumRows(filteredIndicators)
  const overachievedPercentage = filteredIndicators.length ? Math.round((overachievedCount / filteredIndicators.length) * 100) : 0
  const chartData = [
    { name: 'Cumplidos', value: completedCount, color: '#16A34A' },
    { name: 'En riesgo', value: riskCount, color: '#D97706' },
    { name: 'Vencidos', value: expiredCount, color: '#DC2626' },
  ].filter(item => item.value > 0)
  const hasDashboardData = filteredIndicators.length > 0 || filteredPending.length > 0

  return <>
    <PageIntro eyebrow={isLeader ? 'Mi Dashboard' : 'Visión ejecutiva'} title="Estado global de la estrategia" action={canFilter ? <div className="grid gap-2 sm:grid-cols-3"><select value={selectedType} onChange={event => setSelectedType(event.target.value)} className="field min-w-44 !py-3">{typeOptions.map(item => <option key={item.value} value={item.value}>{item.label}</option>)}</select><select value={selectedLeader} onChange={event => setSelectedLeader(event.target.value)} className="field min-w-52 !py-3">{leaderOptions.map(leader => <option key={leader}>{leader}</option>)}</select><select value={selectedArea} onChange={event => setSelectedArea(event.target.value)} className="field min-w-44 !py-3">{areaOptions.map(area => <option key={area}>{area}</option>)}</select></div> : null} />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && !hasDashboardData && <DashboardEmpty />}
    {!state.loading && !state.error && hasDashboardData && <>
      <div className="mb-5 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <MetricCard label="Cumplimiento general" value={`${compliance}%`} icon={CircleGauge} tone="green" />
        <MetricCard label="Indicadores cumplidos" value={completedCount} icon={CheckCircle2} tone="green" />
        <MetricCard label="Sobrecumplidos" value={overachievedCount} icon={Sparkles} tone="amber" />
        <MetricCard label="Indicadores en riesgo" value={riskCount} icon={ShieldAlert} tone="amber" />
        <MetricCard label="Objetivos vencidos" value={expiredCount} icon={XCircle} tone="red" />
        <MetricCard label="Próximos vencimientos" value={upcomingCount} icon={Clock3} tone="blue" />
      </div>
      <div className="mb-5 grid gap-5 xl:grid-cols-[.95fr_1.05fr]">
        <div className="card-pad">
          <ChartHeader title="Cumplimiento General" subtitle="Distribución por estado de cumplimiento" />
          <div className="grid min-h-[280px] gap-4 md:grid-cols-[.9fr_1.1fr]">
            <div className="grid place-items-center">
              {chartData.length ? <ResponsiveContainer width="100%" height={220}><PieChart><Pie data={chartData} innerRadius={62} outerRadius={92} dataKey="value" paddingAngle={3}>{chartData.map(item => <Cell key={item.name} fill={item.color} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer> : <div className="grid h-52 w-full place-items-center rounded-2xl bg-slate-50 text-sm font-semibold text-slate-400">Sin mediciones</div>}
            </div>
            <div className="flex flex-col justify-center">
              <p className="text-5xl font-black tracking-[-.05em] text-slate-900">{compliance}<span className="text-2xl text-gen">%</span></p>
              <p className="mt-1 text-xs font-bold uppercase tracking-wider text-slate-400">Cumplimiento general</p>
              <div className="mt-5 grid gap-2">
                <div className="rounded-xl bg-green-50 px-4 py-3 text-sm font-bold text-green-700">Cumplidos: {completedCount}</div>
                <div className="rounded-xl bg-amber-50 px-4 py-3 text-sm font-bold text-amber-700">Sobrecumplidos: {overachievedCount} · {overachievedPercentage}%</div>
                <div className="rounded-xl bg-amber-50 px-4 py-3 text-sm font-bold text-amber-700">En riesgo: {riskCount}</div>
                <div className="rounded-xl bg-red-50 px-4 py-3 text-sm font-bold text-red-700">Vencidos: {expiredCount}</div>
              </div>
            </div>
          </div>
        </div>
        <ExecutiveLeadersAttention rows={leaderRows} />
      </div>
      <div className="grid gap-5 xl:grid-cols-[1fr]"><ExecutivePodium rows={podiumRows} /><ExecutiveAreasIntervention rows={areaRows} /></div>
    </>}
  </>
}

function buildExecutiveLeaderRows(indicators, pendingRows = []) {
  const grouped = indicators.reduce((acc, item) => {
    if (!acc[item.owner]) acc[item.owner] = { leader_name: item.owner, area_name: item.area, items: [], risk: 0, expired: 0 }
    acc[item.owner].items.push(item)
    if (item.measurement && (item.measurementStatus === 'En riesgo' || Number(item.progress) < 80)) acc[item.owner].risk += 1
    if (item.status === 'FINALIZADO') acc[item.owner].expired += 1
    return acc
  }, {})
  pendingRows.forEach(row => {
    const leaderName = row.leader_name || 'Sin líder'
    if (!grouped[leaderName]) grouped[leaderName] = { leader_name: leaderName, area_name: 'Sin área', items: [], risk: 0, expired: 0 }
    if (Number(row.days_overdue || 0) > 0) grouped[leaderName].expired += 1
  })
  return Object.values(grouped).map(item => {
    const compliance = averageProgress(item.items)
    const riskScore = (100 - compliance) + item.risk * 12 + item.expired * 18
    return { ...item, compliance, riskScore }
  }).sort((left, right) => right.riskScore - left.riskScore)
}

function buildExecutiveAreaRows(indicators) {
  const grouped = indicators.reduce((acc, item) => {
    const areaName = item.area || 'Sin área'
    if (!acc[areaName]) acc[areaName] = { area: areaName, items: [], risk: 0 }
    acc[areaName].items.push(item)
    if (item.measurement && (item.measurementStatus === 'En riesgo' || Number(item.progress) < 80)) acc[areaName].risk += 1
    return acc
  }, {})

  return Object.values(grouped).map(item => {
    const compliance = averageProgress(item.items)
    const priority = (100 - compliance) + item.risk * 15
    return {
      ...item,
      compliance,
      priority,
      indicators: item.items.length,
      status: item.risk > 0 || compliance < 90 ? 'En riesgo' : 'Cumpliendo',
    }
  }).sort((left, right) => right.priority - left.priority)
}

function buildExecutivePodiumRows(indicators) {
  return [...indicators]
    .filter(item => item.measurement && item.progress !== null)
    .sort((left, right) => {
      if (right.progress !== left.progress) return right.progress - left.progress
      if (Number(right.isOverachieved) !== Number(left.isOverachieved)) return Number(right.isOverachieved) - Number(left.isOverachieved)
      return String(left.name).localeCompare(String(right.name))
    })
    .slice(0, 3)
}

function ExecutiveLeadersAttention({ rows }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5"><ChartHeader title="Líderes que requieren atención" subtitle="Priorizados por riesgo y vencimientos" /></div>
    <div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[720px] table-fixed text-left">
      <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Líder</th><th className="p-3">Cumplimiento</th><th className="p-3">Indicadores en riesgo</th><th className="p-3">Indicadores vencidos</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 8).map(item => <tr key={item.leader_name} onClick={() => navigate('/vista-lider', { state: { leader: item.leader_name } })} className="cursor-pointer hover:bg-slate-50"><td className="p-3"><p className="truncate text-sm font-bold text-slate-700">{item.leader_name}</p><p className="text-[11px] text-slate-400">{item.area_name || 'Sin área'}</p></td><td className="p-3"><div className="flex items-center gap-2"><Progress value={item.compliance} slim color={item.compliance < 75 ? 'bg-red-500' : item.compliance < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="w-9 text-xs font-bold text-slate-700">{item.compliance}%</span></div></td><td className="p-3 text-sm font-black text-amber-600">{item.risk}</td><td className="p-3 text-sm font-black text-red-600">{item.expired}</td></tr>) : <tr><td colSpan="4" className="p-8 text-center text-sm font-medium text-slate-400">No hay líderes priorizados.</td></tr>}</tbody>
    </table></div>
  </div>
}

function buildExecutiveCriticalRows(riskItems, dueSoonItems) {
  const dueByIndicator = new Map(dueSoonItems.map(item => [String(item.indicator_id), item]))

  return [...riskItems].map(item => {
    const due = dueByIndicator.get(String(item.indicator_id))
    const compliance = normalizePercent(item.average_compliance)
    const priority = Number(item.overdue_followups || 0) * 20 + (item.below_target ? 10 : 0) + (100 - compliance)

    return {
      ...item,
      compliance,
      priority,
      dueDate: due?.due_date,
      status: item.overdue_followups ? 'Vencido' : item.below_target ? 'En riesgo' : 'Pendiente',
    }
  }).sort((left, right) => right.priority - left.priority)
}

function ExecutiveAreasIntervention({ rows }) {
  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5"><ChartHeader title="Áreas que requieren intervención" subtitle="Priorizadas por cumplimiento, pendientes y vencimientos" /></div>
    <table className="w-full table-fixed text-left">
      <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Área</th><th className="p-3">Cumplimiento</th><th className="hidden p-3 md:table-cell">Indicadores</th><th className="p-3">Indicadores en riesgo</th><th className="p-3">Estado</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 7).map(item => <tr key={item.area} className="hover:bg-slate-50"><td className="p-3"><p className="truncate text-sm font-bold text-slate-700">{item.area}</p><p className="text-[11px] text-slate-400 md:hidden">{item.indicators} indicadores</p></td><td className="p-3"><div className="flex items-center gap-2"><Progress value={item.compliance} slim color={item.compliance < 75 ? 'bg-red-500' : item.compliance < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="w-9 text-xs font-bold text-slate-700">{item.compliance}%</span></div></td><td className="hidden p-3 text-sm font-black text-slate-700 md:table-cell">{item.indicators}</td><td className="p-3 text-sm font-black text-amber-600">{item.risk}</td><td className="p-3"><StatusBadge status={item.status} /></td></tr>) : <tr><td colSpan="5" className="p-8 text-center text-sm font-medium text-slate-400">No hay áreas priorizadas.</td></tr>}</tbody>
    </table>
  </div>
}

function ExecutivePodium({ rows }) {
  const labels = ['Primer lugar', 'Segundo lugar', 'Tercer lugar']
  const tones = ['bg-[#F5E7A1] text-[#8A6A00]', 'bg-slate-100 text-slate-700', 'bg-[#E9D7C3] text-[#8A5A2B]']

  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5">
      <ChartHeader title="Podio de Indicadores" subtitle="Mejor desempeño consolidado por cumplimiento." />
    </div>
    <div className="grid gap-4 p-5 lg:grid-cols-3">
      {rows.length ? rows.map((item, index) => <article key={item.id} className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex items-start justify-between gap-3">
          <div>
            <span className={`inline-flex rounded-full px-2.5 py-1 text-[10px] font-bold ${tones[index] || tones[2]}`}>{labels[index] || `Top ${index + 1}`}</span>
            <h3 className="mt-3 text-base font-bold text-slate-900">{item.keyResult}</h3>
            <p className="mt-1 text-sm font-medium text-slate-500">{item.objectiveTitle}</p>
          </div>
          {item.isOverachieved && <OverachievementBadge compact />}
        </div>
        <div className="mt-5 grid gap-3">
          <CompactFact label="Área" value={item.area} />
          <CompactFact label="Líder" value={item.owner} />
          <CompactFact label="Período" value={item.latestPeriodName || 'Sin período'} />
          <CompactFact label="Cumplimiento" value={`${item.progress}%`} />
        </div>
      </article>) : <div className="rounded-2xl border border-dashed border-slate-200 p-6 text-sm font-medium text-slate-400 lg:col-span-3">Todavía no hay indicadores con medición suficiente para construir el podio.</div>}
    </div>
  </div>
}

function buildExecutiveUpcomingRows(items) {
  return [...items].sort((left, right) => new Date(left.due_date || 0) - new Date(right.due_date || 0))
}

function ExecutiveCriticalIndicators({ rows }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5"><ChartHeader title="Indicadores que requieren atención" subtitle="Ordenados por prioridad" /></div>
    <table className="w-full table-fixed text-left">
      <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Indicador</th><th className="hidden p-3 md:table-cell">Responsable</th><th className="p-3">Estado</th><th className="p-3">Cumplimiento</th><th className="hidden p-3 lg:table-cell">Fecha límite</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 7).map(item => <tr key={item.indicator_id || item.indicator_name} onClick={() => item.indicator_id && navigate(`/indicadores/${item.indicator_id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-3"><p className="truncate text-sm font-bold text-slate-700">{item.indicator_name}</p><p className="text-[11px] text-slate-400 md:hidden">{item.leader_name}</p></td><td className="hidden p-3 text-xs font-semibold text-slate-500 md:table-cell">{item.leader_name}</td><td className="p-3"><StatusBadge status={item.status} /></td><td className="p-3"><div className="flex items-center gap-2"><Progress value={item.compliance} slim color={item.compliance < 75 ? 'bg-red-500' : item.compliance < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="w-9 text-xs font-bold text-slate-700">{item.compliance}%</span></div></td><td className="hidden p-3 text-xs font-semibold text-slate-500 lg:table-cell">{formatDashboardDate(item.dueDate)}</td></tr>) : <tr><td colSpan="5" className="p-8 text-center text-sm font-medium text-slate-400">No hay indicadores críticos.</td></tr>}</tbody>
    </table>
  </div>
}

function ExecutiveRecentFollowups({ rows }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5"><ChartHeader title="Últimos seguimientos registrados" subtitle="Actividad reciente reportada por líderes" /></div>
    <table className="w-full table-fixed text-left">
      <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Periodo</th><th className="p-3">Indicador</th><th className="hidden p-3 md:table-cell">Responsable</th><th className="p-3">Resultado</th><th className="hidden p-3 lg:table-cell">Fecha</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 7).map(item => <tr key={`${item.indicator_id}-${item.followup_id}-${item.submitted_at}`} onClick={() => item.indicator_id && navigate(`/indicadores/${item.indicator_id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-3 text-xs font-bold text-slate-600">{item.period_name || 'Sin periodo'}</td><td className="p-3"><p className="truncate text-sm font-bold text-slate-700">{item.indicator_name}</p><p className="text-[11px] text-slate-400 md:hidden">{item.leader_name}</p></td><td className="hidden p-3 text-xs font-semibold text-slate-500 md:table-cell">{item.leader_name}</td><td className="p-3 text-xs font-bold text-slate-700">{item.result ?? 'Sin dato'}</td><td className="hidden p-3 text-xs font-semibold text-slate-500 lg:table-cell">{formatDashboardDate(item.submitted_at)}</td></tr>) : <tr><td colSpan="5" className="p-8 text-center text-sm font-medium text-slate-400">No hay seguimientos registrados disponibles.</td></tr>}</tbody>
    </table>
  </div>
}

function ExecutiveUpcomingDue({ rows }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden">
    <div className="border-b border-slate-100 p-5"><ChartHeader title="Próximos vencimientos" subtitle="Seguimientos pendientes ordenados por fecha más cercana" /></div>
    <table className="w-full table-fixed text-left">
      <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Indicador</th><th className="p-3">Responsable</th><th className="p-3">Fecha límite</th><th className="p-3">Días restantes</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 8).map(item => <tr key={item.followup_id || `${item.indicator_name}-${item.period_name}`} onClick={() => item.indicator_id && navigate(`/indicadores/${item.indicator_id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-3"><p className="truncate text-sm font-bold text-slate-700">{item.indicator_name}</p><p className="text-[11px] text-slate-400">{item.period_name}</p></td><td className="p-3 text-xs font-semibold text-slate-500">{item.leader_name}</td><td className="p-3 text-xs font-semibold text-slate-500">{formatDashboardDate(item.due_date)}</td><td className="p-3"><span className={`rounded-full px-2 py-1 text-[10px] font-bold ${Number(item.days_overdue || 0) > 0 ? 'bg-red-50 text-red-600' : 'bg-slate-50 text-slate-600'}`}>{Number(item.days_overdue || 0) > 0 ? `${item.days_overdue} vencido(s)` : 'Vigente'}</span></td></tr>) : <tr><td colSpan="4" className="p-8 text-center text-sm font-medium text-slate-400">No hay vencimientos pendientes.</td></tr>}</tbody>
    </table>
  </div>
}

function DashboardLoading() {
  return <div className="space-y-6">
    <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
      {Array.from({ length: 6 }).map((_, index) => <div key={index} className="card p-4">
        <div className="mb-4 h-9 w-9 animate-pulse rounded-xl bg-slate-100" />
        <div className="h-7 w-16 animate-pulse rounded-lg bg-slate-100" />
        <div className="mt-2 h-3 w-24 animate-pulse rounded bg-slate-100" />
      </div>)}
    </div>
    <div className="grid gap-6 xl:grid-cols-[.78fr_1.22fr]">
      <div className="card-pad"><div className="h-[260px] animate-pulse rounded-2xl bg-slate-100" /></div>
      <div className="card-pad"><div className="space-y-3">{Array.from({ length: 5 }).map((_, index) => <div key={index} className="h-12 animate-pulse rounded-xl bg-slate-100" />)}</div></div>
    </div>
  </div>
}

function DashboardError({ message }) {
  return <div className="card-pad border-red-100 bg-red-50/60">
    <div className="flex items-start gap-3">
      <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-red-100 text-red-600"><AlertCircle size={18} /></span>
      <div>
        <h3 className="text-sm font-bold text-red-700">No fue posible cargar el dashboard</h3>
        <p className="mt-1 text-sm leading-6 text-red-600/80">{message}</p>
      </div>
    </div>
  </div>
}

function DashboardEmpty() {
  return <div className="card-pad text-center">
    <p className="text-sm font-semibold text-slate-400">No hay información disponible.</p>
  </div>
}

function PerspectiveTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const item = payload[0].payload

  return <div className="rounded-2xl border border-slate-100 bg-white/95 p-4 shadow-[0_18px_45px_rgba(31,41,55,0.16)] backdrop-blur-xl">
    <div className="mb-3 flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full" style={{ background: item.color }} /><p className="text-sm font-bold text-slate-800">{item.name}</p></div>
    <div className="space-y-2 text-xs">
      <div><p className="font-bold uppercase tracking-[.12em] text-slate-400">Cumplimiento</p><p className="mt-0.5 text-lg font-bold text-slate-900">{item.value}%</p></div>
      <div><p className="font-bold uppercase tracking-[.12em] text-slate-400">Estado</p><p className="mt-0.5 font-bold text-gen">{item.status}</p></div>
    </div>
  </div>
}

function normalizePercent(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return 0
  return Math.max(0, Math.min(100, Math.round(number)))
}

function filterDashboardLeaders(leaders, selectedLeader, profile, isLeader) {
  if (isLeader) {
    return leaders.filter(item => sameName(item.leader_name, profile?.name))
  }

  if (selectedLeader === allLeadersOption) return leaders
  return leaders.filter(item => item.leader_name === selectedLeader)
}

function filterByLeaderName(items, selectedLeader, profile, isLeader) {
  if (isLeader) {
    return items.filter(item => sameName(item.leader_name, profile?.name))
  }

  if (selectedLeader === allLeadersOption) return items
  return items.filter(item => item.leader_name === selectedLeader)
}

function sameName(left, right) {
  return normalizeText(left) === normalizeText(right)
}

function normalizeText(value) {
  return String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim().toLowerCase()
}

function mapPerspectiveDashboard(perspectives) {
  return perspectives.map((item, index) => ({
    name: item.perspective_name,
    value: normalizePercent(item.average_compliance),
    color: perspectiveColors[item.perspective_name] || Object.values(perspectiveColors)[index % Object.values(perspectiveColors).length],
    status: item.general_status || 'SIN_DATOS',
  }))
}

function getRiskReason(item) {
  if (item.overdue_followups) return `${item.overdue_followups} vencido(s)`
  if (item.below_target) return 'Bajo cumplimiento'
  if (item.without_recent_reports) return 'Sin reportes recientes'
  return 'Requiere atención'
}

function formatDashboardDate(value) {
  if (!value) return 'Sin fecha'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' })
}

function formatTargetValue(value, valueType = 'NUMBER', valueTypeLabel = null) {
  return value === null || value === undefined ? 'Sin meta' : formatValueByType(value, valueType, valueTypeLabel)
}

function getEvaluatedMetaLabel(resultRow, fallbackTargetValue, valueType = 'NUMBER', valueTypeLabel = null) {
  const evaluatedTarget = resultRow?.target_value_used ?? fallbackTargetValue
  return formatTargetValue(evaluatedTarget, valueType, valueTypeLabel)
}

function mapIndicatorForUi(item, catalogs, keyResults = [], objectives = []) {
  const user = catalogs?.users?.find(candidate => candidate.id === item.assigned_user_id)
  const keyResult = keyResults.find(candidate => candidate.id === item.key_result_id)
  const objective = objectives.find(candidate => candidate.id === keyResult?.objective_id)
  const area = catalogs?.areas?.find(candidate => candidate.id === user?.area_id)
    || catalogs?.areas?.find(candidate => candidate.id === objective?.area_id)
  const periodicity = catalogs?.periodicities?.find(candidate => candidate.id === item.periodicity_id)
  const indicatorType = catalogs?.indicatorTypes?.find(candidate => String(candidate.id) === String(item.indicator_type_id))
    || defaultWizardCatalogs.indicatorTypes.find(candidate => String(candidate.id) === String(item.indicator_type_id))
  const valueType = item.value_type || 'NUMBER'
  const valueTypeLabel = item.value_type === 'CUSTOM' ? (item.value_type_label || 'Personalizado') : ({
    NUMBER: 'Número',
    PERCENTAGE: 'Porcentaje',
    CURRENCY: 'Moneda',
    HOURS: 'Horas',
    DAYS: 'Días',
    UNITS: 'Unidades',
    PEOPLE: 'Personas',
    DOCUMENTS: 'Documentos',
  }[item.value_type] || 'Número')
  const target = formatTargetValue(item.target_value, valueType, item.value_type_label)
  const objectiveType = normalizeObjectiveType(indicatorType?.name || item.tipo_objetivo || item.objective_type || item.indicator_type_name || item.type || (String(item.indicator_type_id) === '1' ? 'Estratégico' : String(item.indicator_type_id) === '2' ? 'Específico' : ''))

  return {
    id: item.id,
    name: item.name,
    owner: user?.name || `Usuario #${item.assigned_user_id}`,
    area: area?.name || 'Sin área',
    keyResult: keyResult?.title || keyResult?.name || `KR #${item.key_result_id}`,
    objectiveTitle: objective?.title || 'Sin objetivo SMART',
    objectiveType,
    valueType,
    valueTypeLabel,
    periodicity: periodicity?.name || `Periodicidad #${item.periodicity_id}`,
    generalMeta: target,
    meta: target,
    result: null,
    progress: null,
    status: item.is_active ? 'CONFIGURADO' : 'FINALIZADO',
    due: item.end_date || 'Sin fecha',
  }
}

function normalizeObjectiveType(value) {
  const normalized = String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .toUpperCase()
  if (normalized.includes('ESPECIFICO')) return 'Específico'
  if (normalized.includes('ESTRATEGICO')) return 'Estratégico'
  return 'Sin tipo'
}

function mapIndicatorForBank(item, catalogs, keyResults = [], history = [], objectives = []) {
  const mapped = mapIndicatorForUi(item, catalogs, keyResults, objectives)
  const latest = history[0]
  const lifecycleStatus = getIndicatorLifecycleStatus(item, history)

  if (!latest) {
    return {
      ...mapped,
      formula: item.formula_expression || 'Sin fórmula',
      measurement: null,
      result: null,
      progress: null,
      status: lifecycleStatus,
      lastUpdate: 'Sin fecha',
      history,
      evidences: [],
    }
  }

  return {
    ...mapped,
    formula: item.formula_expression || 'Sin fórmula',
    measurement: latest,
    meta: getEvaluatedMetaLabel(latest, item.target_value, mapped.valueType, mapped.valueTypeLabel),
    result: latest?.result !== null && latest?.result !== undefined ? formatValueByType(latest.result, mapped.valueType, item.value_type_label) : 'Sin dato',
    progress: normalizePercent(latest.compliance),
    status: lifecycleStatus,
    measurementStatus: mapResultStatus(latest.status),
    targetValueUsed: latest.target_value_used ?? item.target_value,
    isOverachieved: latest.is_overachieved === true,
    latestPeriodName: latest.period_name || '',
    lastUpdate: formatDashboardDate(latest.submitted_at),
    history,
    evidences: history.filter(row => row.evidence).map(row => ({ ...row.evidence, submitted_at: row.submitted_at })),
  }
}

function getIndicatorAlertType(indicator, pendingFollowup) {
  if (!indicator.history?.length) return ''
  if (indicator.progress >= 100 || indicator.measurementStatus === 'Cumplido') return 'Objetivo alcanzado'
  if (indicator.progress < 75) return 'Bajo cumplimiento'
  if (pendingFollowup) return 'Próximo a vencer'
  return ''
}

function getIndicatorLifecycleStatus(indicator, history = []) {
  const today = new Date()
  const endDate = indicator.end_date ? new Date(indicator.end_date) : null
  if (endDate && !Number.isNaN(endDate.getTime()) && endDate < today) return 'FINALIZADO'
  return history.length ? 'EN SEGUIMIENTO' : 'CONFIGURADO'
}

function mapAlertForUi(item) {
  const typeMap = {
    FOLLOWUP_OVERDUE: 'Sin actualización',
    FOLLOWUP_PENDING: 'Próximo a vencer',
    INDICATOR_EXPIRED: 'Próximo a vencer',
    TARGET_NOT_MET: 'Bajo cumplimiento',
    STRATEGIC_ACTION_OVERDUE: 'Próximo a vencer',
    GAP_WITHOUT_ACTION: 'Sin actualización',
  }
  const toneMap = {
    CRITICAL: 'red',
    HIGH: 'red',
    MEDIUM: 'amber',
    LOW: 'blue',
  }

  return {
    id: item.id,
    title: item.title,
    owner: item.assigned_user_id ? `Usuario #${item.assigned_user_id}` : 'Sin responsable',
    type: typeMap[item.alert_type] || item.alert_type,
    priority: item.severity || 'MEDIUM',
    date: formatDashboardDate(item.generated_at),
    tone: toneMap[item.severity] || 'amber',
  }
}

function buildLeaderAttention(items) {
  return buildLeaderRanking(items).map(leader => {
    const owned = items.filter(item => item.owner === leader.name)
    return { ...leader, compliance: leader.value, risk: owned.filter(item => item.measurement && (item.measurementStatus === 'En riesgo' || item.progress < 80)).length, expired: owned.filter(item => item.status === 'FINALIZADO').length }
  }).filter(leader => leader.risk > 0 || leader.expired > 0 || leader.compliance < 90).sort((a, b) => (b.expired - a.expired) || (b.risk - a.risk) || (a.compliance - b.compliance))
}

function buildAreaIntervention(items) {
  return buildAreaPerformance(items).map(area => ({ ...area, compliance: area.value, risk: items.filter(item => item.area === area.area && item.measurement && (item.measurementStatus === 'En riesgo' || item.progress < 80)).length, state: area.value < 75 ? 'Vencido' : area.value < 90 ? 'En riesgo' : 'En seguimiento' })).filter(area => area.risk > 0 || area.compliance < 90).sort((a, b) => b.risk - a.risk)
}
function LeaderAreaDashboard({ profile, items, personalAlerts }) {
  const navigate = useNavigate()
  const completed = items.filter(item => item.status === 'Cumplido').length
  const pending = items.filter(item => item.status === 'En seguimiento' || item.status === 'Pendiente').length
  const stale = personalAlerts.filter(alert => alert.type === 'Sin actualización').length
  const dueSoon = items.slice().sort((a, b) => a.due.localeCompare(b.due)).slice(0, 4)

  return <>
    <PageIntro eyebrow="Dashboard de líder" title="Mis indicadores" description={`Indicadores asignados a ${profile.name}. Registra avances y controla vencimientos.`} action={<button onClick={() => navigate('/seguimiento', { state: { indicatorName: items[0]?.name } })} className="btn-primary"><Plus size={16} /> Registrar avance</button>} />
    <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4"><MetricCard label="Mis indicadores" value={items.length} icon={Target} tone="navy" /><MetricCard label="Cumplidos" value={completed} icon={CheckCircle2} tone="green" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="amber" /><MetricCard label="Sin actualizar" value={stale} icon={Bell} tone="red" /></div>
    <div className="mb-6 grid gap-6 xl:grid-cols-[1.35fr_.65fr]">
      <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Indicadores asignados</h3><p className="section-kicker mt-1">Solo indicadores bajo responsabilidad del líder</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[760px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th><th className="p-4">Última actualización</th><th className="p-4" /></tr></thead><tbody className="divide-y divide-slate-100">{items.map((item, index) => <tr key={item.name} className="hover:bg-slate-50/60"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></td><td className="p-4"><div className="flex w-36 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div></td><td className="p-4"><StatusBadge status={item.status} /></td><td className="p-4 text-xs font-semibold text-slate-500">{index < 2 ? 'Hoy' : `${index + 1} Jun 2026`}</td><td className="p-4"><button onClick={() => navigate('/seguimiento', { state: { indicatorName: item.name } })} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">Registrar Avance</button></td></tr>)}</tbody></table></div></div>
      <div className="card-pad"><ChartHeader title="Próximos vencimientos" subtitle="Fechas críticas personales" />{dueSoon.map(item => <div key={item.name} className="flex items-center gap-3 border-b border-slate-100 py-3 last:border-0"><span className="grid h-9 w-9 place-items-center rounded-lg bg-amber-50 text-amber-600"><Clock3 size={16} /></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-bold text-slate-700">{item.name}</p><p className="text-xs text-slate-400">{item.due}</p></div></div>)}</div>
    </div>
  </>
}

function IndicatorTable({ title, items = indicators, action = false, onRegister }) {
  const navigate = useNavigate()
  return <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-100 p-5"><div><h3 className="section-title">{title}</h3><p className="section-kicker mt-1">{items.length} indicadores priorizados</p></div><button className="text-xs font-bold text-gen">Ver todos</button></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[920px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Responsable</th><th className="px-5 py-3">Estado</th><th className="px-5 py-3">Cumplimiento</th><th className="px-5 py-3">Fecha límite</th><th className="px-5 py-3">Acción</th></tr></thead><tbody className="divide-y divide-slate-100">{items.map((item, index) => {
    const hasProgress = item.progress !== null && item.progress !== undefined && Number.isFinite(Number(item.progress))
    return <tr key={item.name} onClick={() => item.id && navigate(`/indicadores/${item.id}`)} className="group cursor-pointer hover:bg-slate-50/60"><td className="px-5 py-4"><div className="flex items-center gap-3"><div className="grid h-9 w-9 place-items-center rounded-lg bg-gen/10 text-gen"><Target size={16} /></div><div><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></div></div></td><td className="px-5 py-4 text-xs font-medium text-slate-500">{item.owner}</td><td className="px-5 py-4"><StatusBadge status={item.status} /></td><td className="px-5 py-4">{hasProgress ? <div className="flex w-32 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div> : <span className="text-xs font-semibold text-slate-400">Pendiente de primera medición</span>}</td><td className="px-5 py-4 text-xs font-medium text-slate-500">{item.due}</td><td className="px-5 py-4"><button onClick={event => { event.stopPropagation(); action && onRegister ? onRegister(item) : item.id ? navigate(`/indicadores/${item.id}`) : navigate(`/seguimiento/${index}`) }} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">{action ? 'Registrar seguimiento' : 'Ver detalle'}</button></td></tr>
  })}</tbody></table></div></div>
}

function LeaderCriticalTable({ items }) {
  return <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Objetivos críticos</h3><p className="section-kicker mt-1">Indicadores del líder con cumplimiento menor al 80%</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[720px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Meta</th><th className="px-5 py-3">Valor actual</th><th className="px-5 py-3">Cumplimiento</th><th className="px-5 py-3">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{items.length ? items.map(item => <tr key={item.name} className="hover:bg-slate-50/60"><td className="px-5 py-4 text-sm font-bold text-slate-700">{item.name}</td><td className="px-5 py-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="px-5 py-4 text-xs font-bold text-slate-700">{item.result}</td><td className="px-5 py-4"><div className="flex w-36 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : 'bg-amber-500'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div></td><td className="px-5 py-4"><StatusBadge status={item.status} /></td></tr>) : <tr><td colSpan="5" className="px-5 py-8 text-center text-sm font-medium text-slate-400">No hay indicadores por debajo del 80%.</td></tr>}</tbody></table></div></div>
}

function ExecutiveIndicatorsBank({ profile }) {
  const navigate = useNavigate()
  const [objectiveType, setObjectiveType] = useState('Todos')
  const [leader, setLeader] = useState(allLeadersOption)
  const [area, setArea] = useState('Todas las áreas')
  const [state, setState] = useState({ loading: true, error: '', indicators: [], catalogs: null, keyResults: [], histories: {} })

  useEffect(() => {
    let active = true

    async function loadIndicators() {
      try {
        const [indicatorRows, catalogs, keyResults] = await Promise.all([getIndicators(), getCatalogs(), getKeyResults()])
        const histories = {}
        await Promise.all(indicatorRows.map(async indicator => {
          try {
            histories[indicator.id] = await getFollowupHistory(indicator.id)
          } catch {
            histories[indicator.id] = []
          }
        }))
        if (active) setState({ loading: false, error: '', indicators: indicatorRows, catalogs, keyResults, histories })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar indicadores.' }))
      }
    }

    loadIndicators()

    return () => {
      active = false
    }
  }, [])

  const mapped = state.indicators.map(item => mapIndicatorForBank(item, state.catalogs, state.keyResults, state.histories[item.id] || []))
  const objectiveTypes = [
    { value: 'Todos', label: 'Todos' },
    { value: 'Estratégico', label: 'Estratégicos' },
    { value: 'Específico', label: 'Específicos' },
  ]
  const leaders = [allLeadersOption, ...Array.from(new Set(mapped.map(item => item.owner).filter(Boolean)))]
  const areas = ['Todas las áreas', ...Array.from(new Set(mapped.map(item => item.area).filter(Boolean)))]
  const shown = mapped.filter(item =>
    (objectiveType === 'Todos' || item.objectiveType === objectiveType)
    && (leader === allLeadersOption || item.owner === leader)
    && (area === 'Todas las áreas' || item.area === area)
  )
  const compliance = averageProgress(shown)
  const risk = shown.filter(item => item.measurement && item.progress < 80).length
  const expired = shown.filter(item => item.status === 'FINALIZADO').length

  return <>
    <PageIntro eyebrow={profile?.backendRole === 'QUALITY' ? 'Consulta funcional' : 'Consulta ejecutiva'} title="Cumplimiento" />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <>
    <div className="card-pad mb-6 grid gap-3 lg:grid-cols-[1fr_1fr_1fr_auto]">
      <label><span className="label">Tipo de indicador</span><select value={objectiveType} onChange={event => setObjectiveType(event.target.value)} className="field !py-3">{objectiveTypes.map(item => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
      <label><span className="label">Líder</span><select value={leader} onChange={event => setLeader(event.target.value)} className="field !py-3">{leaders.map(item => <option key={item}>{item}</option>)}</select></label>
      <label><span className="label">Área</span><select value={area} onChange={event => setArea(event.target.value)} className="field !py-3">{areas.map(item => <option key={item}>{item}</option>)}</select></label>
      <div className="grid grid-cols-2 gap-2 text-center sm:grid-cols-4 lg:min-w-[430px]"><Summary label="Indicadores" value={shown.length} /><Summary label="Cumplimiento" value={`${compliance}%`} /><Summary label="Riesgo" value={risk} /><Summary label="Vencidos" value={expired} /></div>
    </div>
    <div className="card overflow-hidden">
      <div className="flex flex-col gap-2 border-b border-slate-100 p-5 sm:flex-row sm:items-center sm:justify-between"><div><h3 className="section-title">Listado de indicadores</h3><p className="section-kicker mt-1">Vista de consulta por líder, área, estado y cumplimiento</p></div><span className="rounded-full bg-gen/10 px-3 py-1.5 text-[11px] font-bold text-gen">{shown.length} indicadores</span></div>
      <div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[1260px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Responsable</th><th className="p-4">KR</th><th className="p-4">Meta</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th><th className="p-4">Última actualización</th><th className="p-4">Acciones</th></tr></thead><tbody className="divide-y divide-slate-100">{shown.length ? shown.map(item => <tr key={item.id || item.name} onClick={() => navigate(`/indicadores/${item.id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area} · {item.objectiveType}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{item.owner}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.keyResult}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="p-4 text-xs font-bold text-slate-700">{item.measurement ? item.result : 'Pendiente de medición'}</td><td className="p-4">{item.measurement ? <div className="flex w-40 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{item.progress}%</span></div> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td><td className="p-4"><StatusBadge status={item.measurementStatus || item.status} /></td><td className="p-4 text-xs font-semibold text-slate-500">{item.measurement ? item.lastUpdate : 'Pendiente'}</td><td className="p-4 align-middle"><div className="flex min-w-max items-center gap-2"><button type="button" title="Ver detalle" aria-label="Ver detalle" onClick={event => { event.stopPropagation(); navigate(`/indicadores/${item.id}`) }} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 bg-white text-slate-600 transition duration-200 hover:scale-105 hover:border-slate-300 hover:bg-slate-50"><Eye size={16} /></button></div></td></tr>) : <tr><td colSpan="9" className="p-8 text-center text-sm font-medium text-slate-400">No hay información disponible.</td></tr>}</tbody></table></div>
    </div>
    </>}
  </>
}

function IndicatorDetailPage({ profile }) {
  const { indicatorId } = useParams()
  const navigate = useNavigate()
  const [state, setState] = useState({ loading: true, error: '', indicator: null, catalogs: null, keyResults: [], variables: [], history: [] })

  useEffect(() => {
    let active = true
    async function loadIndicatorDetail() {
      try {
        const [indicatorRows, catalogs, keyResults, variableRows, history] = await Promise.all([
          getIndicators(),
          getCatalogs(),
          getKeyResults(),
          getIndicatorVariables(),
          getFollowupHistory(indicatorId).catch(() => []),
        ])
        const indicator = indicatorRows.find(item => String(item.id) === String(indicatorId))
        const variables = variableRows.filter(item => String(item.indicator_id) === String(indicatorId)).map(variable => ({
          ...variable,
          displayName: friendlyVariableName(variable),
          typeName: findById(catalogs?.variableTypes || [], variable.variable_type_id)?.name || 'Sin tipo',
        }))
        if (active) setState({ loading: false, error: indicator ? '' : 'No fue posible encontrar el indicador seleccionado.', indicator, catalogs, keyResults, variables, history })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar el detalle del indicador.' }))
      }
    }
    loadIndicatorDetail()
    return () => { active = false }
  }, [indicatorId])

  const detail = state.indicator ? { ...mapIndicatorForBank(state.indicator, state.catalogs, state.keyResults, state.history), variables: state.variables } : null

  return <>
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && detail && <IndicatorDetailContent indicator={detail} onBack={() => navigate(-1)} onEdit={profile?.backendRole === 'QUALITY' ? () => navigate(`/indicadores/configurar/${detail.id}`) : null} />}
  </>
}

function IndicatorDetailContent({ indicator, onBack, onEdit }) {
  return <section className="mx-auto w-full max-w-6xl rounded-2xl border border-slate-200 bg-white shadow-[0_8px_30px_rgba(31,41,55,0.04)]">
      <div className="border-b border-slate-100 px-6 py-5"><div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between"><div className="min-w-0"><p className="label text-gen">Detalle del Indicador</p><h2 className="mt-1 break-words text-xl font-black leading-tight text-slate-900">{indicator.name}</h2></div><button onClick={onBack} className="btn-ghost shrink-0"><ArrowLeft size={16} /> Volver</button></div></div>
      <div className="space-y-4 p-5">
        <section className="card-pad !p-4"><ChartHeader title="Información del indicador" subtitle="Configuración funcional definida por QUALITY" /><div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4"><Summary label="Tipo de indicador" value={indicator.objectiveType} /><Summary label="Responsable" value={indicator.owner} /><Summary label="KR" value={indicator.keyResult} /><Summary label="Periodicidad" value={indicator.periodicity} /><Summary label="Meta" value={indicator.generalMeta || indicator.meta} /><Summary label="Área" value={indicator.area} /><Summary label="Vigencia" value={indicator.due} /><Summary label="Estado indicador" value={indicator.status} /></div></section>
        <section className="rounded-xl border border-slate-100 bg-slate-50 p-3"><p className="label">Fórmula</p><p className="mt-1 break-words font-mono text-sm font-semibold text-slate-600">{indicator.formula || 'Sin fórmula'}</p></section>
        <section className="card-pad !p-4"><h3 className="section-title mb-3">Variables</h3><div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">{indicator.variables?.length ? indicator.variables.map(variable => <div key={variable.id || variable.code} className="rounded-xl border border-slate-100 bg-white px-3 py-2"><p className="text-sm font-bold text-slate-700">{variable.displayName}</p><p className="mt-0.5 text-[11px] font-semibold text-slate-400">{variable.typeName || 'Sin tipo'}</p></div>) : <p className="rounded-xl border border-slate-100 bg-slate-50 px-4 py-3 text-sm font-semibold text-slate-500">No hay variables configuradas.</p>}</div></section>
        <section className="card-pad !p-4"><ChartHeader title="Última medición" subtitle="Datos del último seguimiento registrado por el líder" />{indicator.measurement ? <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5"><Summary label="Último periodo" value={indicator.measurement.period_name} /><Summary label="Resultado" value={indicator.result} /><Summary label="Cumplimiento" value={`${indicator.progress}%`} /><Summary label="Estado" value={indicator.measurementStatus} /><Summary label="Fecha" value={indicator.lastUpdate} /></div> : <p className="rounded-xl border border-slate-100 bg-slate-50 px-4 py-3 text-sm font-semibold text-slate-500">Aún no se ha registrado el primer seguimiento para este indicador.</p>}</section>
        <section className="card overflow-hidden"><div className="border-b border-slate-100 p-4"><h3 className="section-title">Histórico</h3></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[860px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Periodo</th><th className="p-3">Meta evaluada</th><th className="p-3">Resultado</th><th className="p-3">Cumplimiento</th><th className="p-3">Estado</th><th className="p-3">Fecha de registro</th></tr></thead><tbody className="divide-y divide-slate-100">{indicator.history?.length ? indicator.history.map(item => <tr key={`${item.followup_id}-${item.submitted_at || item.period_name}`}><td className="p-3 text-sm font-bold text-slate-700">{item.period_name}</td><td className="p-3 text-xs font-semibold text-slate-500">{item.target_value_used !== null && item.target_value_used !== undefined ? formatValueByType(item.target_value_used, indicator.valueType, indicator.valueTypeLabel) : (indicator.generalMeta || indicator.meta)}</td><td className="p-3 text-xs font-semibold text-slate-500">{item.result !== null && item.result !== undefined ? formatValueByType(item.result, indicator.valueType, indicator.valueTypeLabel) : 'Sin dato'}</td><td className="p-3 text-xs font-semibold text-slate-500">{formatPercentValue(item.compliance)}</td><td className="p-3"><div className="flex items-center gap-2"><StatusBadge status={mapResultStatus(item.status)} />{item.is_overachieved && <OverachievementBadge compact />}</div></td><td className="p-3 text-xs font-semibold text-slate-500">{formatDashboardDate(item.submitted_at)}</td></tr>) : <tr><td colSpan="6" className="p-6 text-center text-sm font-medium text-slate-400">No existen seguimientos registrados todavía.</td></tr>}</tbody></table></div></section>
        <section className="card overflow-hidden"><div className="border-b border-slate-100 p-4"><h3 className="section-title">Evidencias</h3></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[560px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Archivo</th><th className="p-3">Fecha</th><th className="p-3">Descargar</th></tr></thead><tbody className="divide-y divide-slate-100">{indicator.evidences?.length ? indicator.evidences.map(evidence => <tr key={evidence.id || evidence.file_name}><td className="p-3 text-sm font-bold text-slate-700">{evidence.file_name || 'Evidencia sin nombre'}</td><td className="p-3 text-xs font-semibold text-slate-500">{formatDashboardDate(evidence.submitted_at)}</td><td className="p-3">{evidence.file_path ? <a href={evidence.file_path} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen">Descargar</a> : <button disabled className="rounded-lg bg-slate-100 px-3 py-2 text-[11px] font-bold text-slate-400">Descargar</button>}</td></tr>) : <tr><td colSpan="3" className="p-6 text-center text-sm font-medium text-slate-400">No hay evidencias registradas.</td></tr>}</tbody></table></div></section>
      </div>
      <div className="flex justify-end gap-2 border-t border-slate-100 px-6 py-4">{onEdit && <button onClick={onEdit} className="btn-primary"><Pencil size={16} /> Editar indicador</button>}</div>
    </section>
}

function LeaderIndicatorsPage({ profile }) {
  const [state, setState] = useState({ loading: true, error: '', indicators: [], catalogs: null, keyResults: [], objectives: [], variables: [], pending: [], histories: {} })
  const navigate = useNavigate()

  useEffect(() => {
    let active = true
    async function loadLeaderIndicators() {
      try {
        const [indicatorRows, catalogs, keyResults, objectives, variableRows, pendingRows] = await Promise.all([getIndicators(), getCatalogs(), getKeyResults(), getObjectives(), getIndicatorVariables(), getPendingFollowups()])
        const leaderIndicators = indicatorRows.filter(item => String(item.assigned_user_id) === String(profile.id))
        const histories = {}
        await Promise.all(leaderIndicators.map(async item => {
          histories[item.id] = await getFollowupHistory(item.id)
        }))
        if (active) setState({ loading: false, error: '', indicators: leaderIndicators, catalogs, keyResults, objectives, variables: variableRows, pending: pendingRows, histories })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar tus indicadores.' }))
      }
    }
    loadLeaderIndicators()
    return () => { active = false }
  }, [profile.id])

  const rows = buildLeaderIndicatorRows(state, profile)
  const completed = rows.filter(item => item.measurementStatus === 'Cumplido').length
  const overachieved = rows.filter(item => item.isOverachieved).length
  const pending = rows.filter(item => item.pendingFollowup).length
  const stale = rows.filter(item => !item.measurement).length
  const dueSoon = [...rows]
    .filter(item => item.pendingFollowup || item.due)
    .sort((a, b) => new Date(a.pendingFollowup?.due_date || a.due || '2999-12-31') - new Date(b.pendingFollowup?.due_date || b.due || '2999-12-31'))
    .slice(0, 6)

  return <>
    <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div>
        <p className="mb-1 text-[11px] font-bold uppercase tracking-[.16em] text-gen">Perfil líder</p>
        <h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-[28px]">Mis indicadores</h2>
        <p className="mt-2 max-w-3xl text-sm font-medium leading-6 text-slate-500">Indicadores asignados al líder. Registra avances, controla vencimientos y consulta el detalle de cada indicador.</p>
      </div>
      <button onClick={() => navigate('/seguimiento')} className="btn-primary shrink-0"><Plus size={16} /> Registrar avance</button>
    </div>
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <>
      <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-5"><MetricCard label="Mis indicadores" value={rows.length} icon={Target} tone="navy" /><MetricCard label="Cumplidos" value={completed} icon={CheckCircle2} tone="green" /><MetricCard label="Sobrecumplidos" value={overachieved} icon={Sparkles} tone="amber" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="amber" /><MetricCard label="Sin actualizar" value={stale} icon={Bell} tone="blue" /></div>
      <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-100 p-5"><div><h3 className="section-title">Indicadores asignados</h3><p className="section-kicker mt-1">Solo indicadores bajo responsabilidad del líder</p></div></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[1180px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Meta</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th><th className="p-4">Última actualización</th><th className="p-4">Acciones</th></tr></thead><tbody className="divide-y divide-slate-100">{rows.length ? rows.map(row => <tr key={row.id} className="hover:bg-slate-50"><td className="p-4"><button type="button" onClick={() => navigate(`/indicadores/${row.id}`)} className="text-left"><p className="text-sm font-bold text-slate-700">{row.name}</p><p className="text-[11px] text-slate-400">{row.keyResult} · {row.periodicity}</p></button></td><td className="p-4 text-xs font-semibold text-slate-500">{row.meta}</td><td className="p-4 text-xs font-bold text-slate-700">{row.measurement ? row.result : 'Pendiente de medición'}</td><td className="p-4">{row.measurement ? <div className="flex w-40 items-center gap-3"><Progress value={row.progress} slim color={row.progress < 75 ? 'bg-red-500' : row.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{row.progress}%</span></div> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td><td className="p-4"><div className="flex items-center gap-2"><StatusBadge status={row.measurementStatus || row.status} />{row.isOverachieved && <OverachievementBadge compact />}</div></td><td className="p-4 text-xs font-semibold text-slate-500">{row.measurement ? row.lastUpdate : 'Pendiente'}</td><td className="p-4 align-middle"><div className="flex min-w-max items-center gap-2"><button type="button" title="Ver detalle" aria-label="Ver detalle" onClick={() => navigate(`/indicadores/${row.id}`)} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 bg-white text-slate-600 transition duration-200 hover:scale-105 hover:border-slate-300 hover:bg-slate-50"><Eye size={16} /></button><button type="button" title="Ver seguimiento" aria-label="Ver seguimiento" onClick={() => navigate(`/indicadores/${row.id}`)} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 bg-white text-navy transition duration-200 hover:scale-105 hover:border-slate-300 hover:bg-slate-50"><FileText size={16} /></button><button type="button" title={row.pendingFollowup ? 'Registrar seguimiento' : 'El seguimiento para este período ya fue registrado.'} aria-label={row.pendingFollowup ? 'Registrar seguimiento' : 'El seguimiento para este período ya fue registrado.'} onClick={() => row.pendingFollowup && navigate('/seguimiento', { state: { indicatorId: row.id } })} disabled={!row.pendingFollowup} className={`grid h-9 w-9 place-items-center rounded-lg transition duration-200 ${row.pendingFollowup ? 'bg-gen/10 text-gen hover:scale-105 hover:bg-gen hover:text-white' : 'cursor-not-allowed bg-slate-100 text-slate-400'}`}><CirclePlus size={17} /></button></div></td></tr>) : <tr><td colSpan="7" className="p-8 text-center text-sm font-medium text-slate-400">No tienes indicadores asignados.</td></tr>}</tbody></table></div></div>
      <div className="card mt-6 overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Próximos vencimientos</h3><p className="section-kicker mt-1">Indicadores con fecha límite próxima</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[760px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Fecha límite</th><th className="p-4">Estado</th><th className="p-4">Acción</th></tr></thead><tbody className="divide-y divide-slate-100">{dueSoon.length ? dueSoon.map(row => <tr key={`due-${row.id}`} className="hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{row.name}</p><p className="text-[11px] text-slate-400">{row.pendingFollowup?.period_name || 'Vigencia del indicador'}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{formatDashboardDate(row.pendingFollowup?.due_date || row.due)}</td><td className="p-4"><StatusBadge status={row.pendingFollowup ? row.status : row.measurementStatus || row.status} /></td><td className="p-4"><button onClick={() => navigate(`/indicadores/${row.id}`)} className="rounded-lg bg-slate-100 px-3 py-2 text-[11px] font-bold text-slate-600 hover:bg-slate-200">Ver detalle</button></td></tr>) : <tr><td colSpan="4" className="p-8 text-center text-sm font-medium text-slate-400">No hay próximos vencimientos.</td></tr>}</tbody></table></div></div>
    </>}
  </>
}

function CompactFact({ label, value, wide = false }) {
  return <div className={`rounded-xl bg-slate-50 px-3 py-2 ${wide ? 'md:col-span-2 xl:col-span-1' : ''}`}><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{label}</p><p className="mt-1 whitespace-pre-line break-words text-xs font-bold leading-5 text-slate-700">{value || 'Sin dato'}</p></div>
}

function LeaderCompliancePage({ profile }) {
  const navigate = useNavigate()
  const [state, setState] = useState({ loading: true, error: '', indicators: [], catalogs: null, keyResults: [], objectives: [], variables: [], pending: [], histories: {} })

  useEffect(() => {
    let active = true
    async function loadCompliance() {
      try {
        const [indicatorRows, catalogs, keyResults, objectives, variableRows, pendingRows] = await Promise.all([getIndicators(), getCatalogs(), getKeyResults(), getObjectives(), getIndicatorVariables(), getPendingFollowups()])
        const leaderIndicators = indicatorRows.filter(item => String(item.assigned_user_id) === String(profile.id))
        const histories = {}
        await Promise.all(leaderIndicators.map(async item => {
          histories[item.id] = await getFollowupHistory(item.id)
        }))
        if (active) setState({ loading: false, error: '', indicators: leaderIndicators, catalogs, keyResults, objectives, variables: variableRows, pending: pendingRows, histories })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar cumplimiento.' }))
      }
    }
    loadCompliance()
    return () => { active = false }
  }, [profile.id])

  const rows = buildLeaderIndicatorRows(state, profile)
  const completed = rows.filter(item => item.measurementStatus === 'Cumplido').length
  const overachieved = rows.filter(item => item.isOverachieved).length
  const risk = rows.filter(item => item.measurementStatus === 'En riesgo').length
  const pending = rows.filter(item => !item.measurement).length
  const expired = state.pending.filter(item => String(item.leader_id) === String(profile.id) && Number(item.days_overdue || 0) > 0).length
  const average = averageProgress(rows)
  const chartRows = rows.filter(item => item.measurement).map(item => ({ name: item.name.length > 18 ? `${item.name.slice(0, 18)}...` : item.name, value: item.progress }))

  return <>
    <PageIntro eyebrow="Cumplimiento" title="Cumplimiento" description="Resumen de desempeño de tus indicadores asignados. Esta vista es solo consulta." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <><div className="mb-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-6"><MetricCard label="Cumplidos" value={completed} icon={CheckCircle2} tone="green" /><MetricCard label="Sobrecumplidos" value={overachieved} icon={Sparkles} tone="amber" /><MetricCard label="En riesgo" value={risk} icon={ShieldAlert} tone="amber" /><MetricCard label="Sin medición" value={pending} icon={Clock3} tone="blue" /><MetricCard label="Vencidos" value={expired} icon={AlertCircle} tone="red" /><MetricCard label="Promedio" value={`${average}%`} icon={CircleGauge} tone="navy" /></div><div className="grid gap-6 xl:grid-cols-[.9fr_1.1fr]"><div className="card-pad"><ChartHeader title="Promedio de cumplimiento" subtitle="Distribución por indicadores medidos" /><div className="h-[280px]">{chartRows.length ? <ResponsiveContainer><BarChart data={chartRows}><CartesianGrid vertical={false} stroke="#EEF0E8" /><XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 10 }} /><YAxis axisLine={false} tickLine={false} /><Tooltip /><Bar dataKey="value" radius={[8, 8, 0, 0]} fill="#818E53" /></BarChart></ResponsiveContainer> : <div className="grid h-full place-items-center text-sm font-semibold text-slate-400">No existen seguimientos registrados todavía.</div>}</div></div><div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Indicadores</h3><p className="section-kicker mt-1">Resumen sin edición ni registro</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[760px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Meta</th><th className="p-4">Último seguimiento</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado indicador</th></tr></thead><tbody className="divide-y divide-slate-100">{rows.length ? rows.map(item => <tr key={item.id} onClick={() => navigate(`/indicadores/${item.id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-4 text-sm font-bold text-slate-700">{item.name}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.measurement ? item.result : 'Pendiente de primera medición'}</td><td className="p-4">{item.measurement ? <div className="flex w-40 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{item.progress}%</span></div> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td><td className="p-4"><div className="flex items-center gap-2"><StatusBadge status={item.status} />{item.isOverachieved && <OverachievementBadge compact />}</div></td></tr>) : <tr><td colSpan="5" className="p-8 text-center text-sm font-medium text-slate-400">No hay indicadores asignados.</td></tr>}</tbody></table></div></div></div></>}
  </>
}

function LeaderHistoryTable({ row }) {
  return <section className="card overflow-hidden"><div className="flex flex-col gap-2 border-b border-slate-100 p-4 sm:flex-row sm:items-center sm:justify-between"><h3 className="section-title">Histórico</h3><button onClick={() => downloadHistory(row)} className="btn-ghost !px-3 !py-2"><FileBarChart size={14} /> Descargar histórico en Excel</button></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[920px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Periodo</th><th className="p-3">Meta evaluada</th><th className="p-3">Resultado</th><th className="p-3">Cumplimiento</th><th className="p-3">Estado</th><th className="p-3">Fecha de registro</th><th className="p-3">Evidencia</th></tr></thead><tbody className="divide-y divide-slate-100">{row.history.length ? row.history.map(item => <tr key={`${item.followup_id}-${item.submitted_at || item.period_name}`}><td className="p-3 text-sm font-bold text-slate-700">{item.period_name}</td><td className="p-3 text-xs font-semibold text-slate-500">{item.target_value_used !== null && item.target_value_used !== undefined ? formatValueByType(item.target_value_used, row.valueType, row.valueTypeLabel) : (row.generalMeta || row.meta)}</td><td className="p-3 text-xs font-semibold text-slate-500">{item.result !== null && item.result !== undefined ? formatValueByType(item.result, row.valueType, row.valueTypeLabel) : 'Sin dato'}</td><td className="p-3 text-xs font-semibold text-slate-500">{formatPercentValue(item.compliance)}</td><td className="p-3"><div className="flex items-center gap-2"><StatusBadge status={mapResultStatus(item.status)} />{item.is_overachieved && <OverachievementBadge compact />}</div></td><td className="p-3 text-xs font-semibold text-slate-500">{formatDashboardDate(item.submitted_at)}</td><td className="p-3 text-xs font-semibold text-slate-500">{item.evidence?.file_name || 'Sin evidencia'}</td></tr>) : <tr><td colSpan="7" className="p-6 text-center text-sm font-medium text-slate-400">No hay histórico reportado.</td></tr>}</tbody></table></div></section>
}

function LeaderEvidenceList({ row }) {
  return <section className="card overflow-hidden"><div className="border-b border-slate-100 p-4"><h3 className="section-title">Evidencias</h3></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[700px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-3">Archivo</th><th className="p-3">Fecha</th><th className="p-3">Usuario</th><th className="p-3">Descargar</th></tr></thead><tbody className="divide-y divide-slate-100">{row.evidences.length ? row.evidences.map(evidence => <tr key={evidence.id || evidence.file_name}><td className="p-3 text-sm font-bold text-slate-700">{evidence.file_name || 'Evidencia sin nombre'}</td><td className="p-3 text-xs font-semibold text-slate-500">{formatDashboardDate(evidence.submitted_at)}</td><td className="p-3 text-xs font-semibold text-slate-500">{row.owner}</td><td className="p-3">{evidence.file_path ? <a href={evidence.file_path} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen">Descargar</a> : <button disabled className="rounded-lg bg-slate-100 px-3 py-2 text-[11px] font-bold text-slate-400">Descargar</button>}</td></tr>) : <tr><td colSpan="4" className="p-6 text-center text-sm font-medium text-slate-400">No hay evidencias registradas.</td></tr>}</tbody></table></div></section>
}

function buildLeaderIndicatorRows(state, profile) {
  return state.indicators.map(indicator => {
    const mapped = mapIndicatorForUi(indicator, state.catalogs, state.keyResults, state.objectives)
    const keyResult = state.keyResults.find(item => item.id === indicator.key_result_id)
    const objective = state.objectives.find(item => item.id === keyResult?.objective_id)
    const history = state.histories[indicator.id] || []
    const latest = history[0]
    const pending = state.pending.find(item => String(item.indicator_id) === String(indicator.id) && String(item.leader_id) === String(profile.id))
    const variables = state.variables.filter(item => item.indicator_id === indicator.id).map(variable => ({
      ...variable,
      displayName: friendlyVariableName(variable),
      typeName: findById(state.catalogs?.variableTypes || [], variable.variable_type_id)?.name || 'Sin tipo',
    }))
    const progress = latest ? normalizePercent(latest.compliance) : null
    const status = getIndicatorLifecycleStatus(indicator, history)
    return {
      ...mapped,
      formula: indicator.formula_expression || 'Sin fórmula',
      friendlyFormula: formatFriendlyFormula(indicator.formula_expression, variables),
      objective: objective?.title || 'Sin objetivo',
      owner: profile.name,
      measurement: latest || null,
      meta: getEvaluatedMetaLabel(latest, indicator.target_value, mapped.valueType, mapped.valueTypeLabel),
      result: latest?.result !== null && latest?.result !== undefined ? formatValueByType(latest.result, mapped.valueType, indicator.value_type_label) : null,
      progress,
      status,
      measurementStatus: latest ? mapResultStatus(latest.status) : null,
      targetValueUsed: latest?.target_value_used ?? indicator.target_value,
      isOverachieved: latest?.is_overachieved === true,
      nextFollowup: pending ? `${pending.period_name} · vence ${formatDashboardDate(pending.due_date)}` : '',
      pendingFollowup: pending,
      variables,
      history,
      evidences: history.filter(item => item.evidence).map(item => ({ ...item.evidence, submitted_at: item.submitted_at })),
    }
  })
}

function buildLeaderTrackingRows(state, profile, visibleFollowups) {
  return state.indicators
    .filter(indicator => String(indicator.assigned_user_id) === String(profile?.id))
    .map(indicator => {
      const mapped = mapIndicatorForUi(indicator, state.catalogs, state.keyResults, state.objectives)
      const keyResult = state.keyResults.find(item => String(item.id) === String(indicator.key_result_id))
      const objective = state.objectives.find(item => String(item.id) === String(keyResult?.objective_id))
      const history = state.histories[indicator.id] || []
      const latestHistory = history[0]
      const pendingFollowup = visibleFollowups.find(item => String(item.indicator_id) === String(indicator.id))
      const progress = latestHistory ? normalizePercent(latestHistory.compliance) : null
      const hasOverduePending = Number(pendingFollowup?.days_overdue || 0) > 0

      return {
        ...mapped,
        id: indicator.id,
        name: indicator.name,
        objectiveId: objective?.id || null,
        objectiveTitle: objective?.title || 'Sin objetivo SMART',
        keyResultTitle: keyResult?.title || mapped.keyResult,
        meta: getEvaluatedMetaLabel(latestHistory, indicator.target_value, mapped.valueType, mapped.valueTypeLabel),
        result: latestHistory?.result !== null && latestHistory?.result !== undefined ? formatValueByType(latestHistory.result, mapped.valueType, indicator.value_type_label) : null,
        progress,
        status: pendingFollowup ? (hasOverduePending ? 'Vencido' : 'Pendiente') : getIndicatorLifecycleStatus(indicator, history),
        dueDate: pendingFollowup?.due_date || indicator.end_date,
        latestHistory,
        pendingFollowup,
      }
    })
}

function groupLeaderTrackingRowsByObjective(rows) {
  const grouped = rows.reduce((acc, row) => {
    const groupKey = row.objectiveId || row.objectiveTitle || 'Sin objetivo SMART'
    if (!acc.has(groupKey)) {
      acc.set(groupKey, {
        id: groupKey,
        title: row.objectiveTitle || 'Sin objetivo SMART',
        items: [],
      })
    }
    acc.get(groupKey).items.push(row)
    return acc
  }, new Map())

  return Array.from(grouped.values())
    .map(group => ({
      ...group,
      items: group.items.sort((left, right) => String(left.keyResultTitle || left.name).localeCompare(String(right.keyResultTitle || right.name))),
    }))
    .sort((left, right) => left.title.localeCompare(right.title))
}

function buildConsultTrackingRows(state, followups) {
  return followups.map(followup => {
    const indicator = state.indicators.find(item => String(item.id) === String(followup.indicator_id)) || state.indicators.find(item => sameName(item.name, followup.indicator_name))
    const mapped = indicator ? mapIndicatorForUi(indicator, state.catalogs, state.keyResults, state.objectives) : {
      id: followup.indicator_id,
      name: followup.indicator_name,
      owner: followup.leader_name,
      meta: 'Sin meta',
    }
    const history = indicator ? state.histories[indicator.id] || [] : []
    const latestHistory = history[0]
    const progress = latestHistory ? normalizePercent(latestHistory.compliance) : null
    const overdue = Number(followup.days_overdue || 0) > 0

    return {
      ...mapped,
      id: indicator?.id || followup.indicator_id,
      name: followup.indicator_name || mapped.name,
      owner: followup.leader_name || mapped.owner,
      meta: getEvaluatedMetaLabel(latestHistory, indicator?.target_value, mapped.valueType, mapped.valueTypeLabel),
      result: latestHistory?.result !== null && latestHistory?.result !== undefined ? formatValueByType(latestHistory.result, mapped.valueType, indicator?.value_type_label) : null,
      progress,
      status: overdue ? 'Vencido' : 'Pendiente',
      dueDate: followup.due_date,
      latestHistory,
      pendingFollowup: followup,
    }
  })
}

function TrackingTable({ rows, role, onRegister }) {
  const navigate = useNavigate()
  const canRegister = role === 'LEADER'

  return <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-100 p-5"><div><h3 className="section-title">Seguimiento de indicadores</h3><p className="section-kicker mt-1">{rows.length} registros según filtros aplicados</p></div></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[1240px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Responsable</th><th className="px-5 py-3">Estado</th><th className="px-5 py-3">Meta</th><th className="px-5 py-3">Resultado</th><th className="px-5 py-3">Cumplimiento</th><th className="px-5 py-3">Fecha límite</th><th className="px-5 py-3">Acciones</th></tr></thead><tbody className="divide-y divide-slate-100">{rows.length ? rows.map(item => <tr key={`${item.id}-${item.pendingFollowup?.followup_id || item.latestHistory?.followup_id || 'row'}`} className="group hover:bg-slate-50/60"><td className="px-5 py-4"><button type="button" onClick={() => navigate(`/indicadores/${item.id}`)} className="flex items-center gap-3 text-left"><div className="grid h-9 w-9 place-items-center rounded-lg bg-gen/10 text-gen"><Target size={16} /></div><div><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.pendingFollowup?.period_name || item.latestHistory?.period_name || 'Sin periodo pendiente'}</p></div></button></td><td className="px-5 py-4 text-xs font-medium text-slate-500">{item.owner}</td><td className="px-5 py-4"><StatusBadge status={item.status || 'Pendiente'} /></td><td className="px-5 py-4 text-xs font-semibold text-slate-500">{item.meta || 'Sin meta'}</td><td className="px-5 py-4 text-xs font-bold text-slate-700">{item.latestHistory ? item.result : 'Pendiente de medición'}</td><td className="px-5 py-4">{item.latestHistory ? <div className="flex w-36 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-600">{item.progress}%</span></div> : <span className="text-xs font-semibold text-slate-400">Pendiente</span>}</td><td className="px-5 py-4 text-xs font-medium text-slate-500">{formatDashboardDate(item.dueDate)}</td><td className="px-5 py-4 align-middle"><div className="flex min-w-max items-center gap-2"><button type="button" title="Ver detalle" aria-label="Ver detalle" onClick={() => navigate(`/indicadores/${item.id}`)} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 bg-white text-slate-600 transition duration-200 hover:scale-105 hover:border-slate-300 hover:bg-slate-50"><Eye size={16} /></button><button type="button" title="Ver seguimiento" aria-label="Ver seguimiento" onClick={() => navigate(`/indicadores/${item.id}`)} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 bg-white text-navy transition duration-200 hover:scale-105 hover:border-slate-300 hover:bg-slate-50"><FileText size={16} /></button>{canRegister && <button type="button" title={item.pendingFollowup ? 'Registrar seguimiento' : 'El seguimiento para este período ya fue registrado.'} aria-label={item.pendingFollowup ? 'Registrar seguimiento' : 'El seguimiento para este período ya fue registrado.'} onClick={() => item.pendingFollowup && onRegister(item.pendingFollowup)} disabled={!item.pendingFollowup} className={`grid h-9 w-9 place-items-center rounded-lg transition duration-200 ${item.pendingFollowup ? 'bg-gen/10 text-gen hover:scale-105 hover:bg-gen hover:text-white' : 'cursor-not-allowed bg-slate-100 text-slate-400'}`}><CirclePlus size={17} /></button>}</div></td></tr>) : <tr><td colSpan="8" className="px-5 py-8 text-center text-sm font-medium text-slate-400">No hay información disponible.</td></tr>}</tbody></table></div></div>
}

function LeaderTrackingByObjective({ rows, onRegister }) {
  const navigate = useNavigate()
  const groupedObjectives = groupLeaderTrackingRowsByObjective(rows)
  const [selectedObjectiveId, setSelectedObjectiveId] = useState(null)

  const selectedObjective = groupedObjectives.find(objective => String(objective.id) === String(selectedObjectiveId)) || null

  function buildObjectiveSummary(objective) {
    const pending = objective.items.filter(item => item.pendingFollowup).length
    const overdue = objective.items.filter(item => item.pendingFollowup && Number(item.pendingFollowup.days_overdue || 0) > 0).length
    const reported = objective.items.filter(item => item.latestHistory).length
    const measured = objective.items.filter(item => item.progress !== null && item.progress !== undefined)
    const compliance = measured.length ? Math.round(measured.reduce((sum, item) => sum + item.progress, 0) / measured.length) : null

    return {
      total: objective.items.length,
      pending,
      overdue,
      reported,
      compliance,
    }
  }

  if (selectedObjective) {
    return <div className="space-y-5">
      <button type="button" onClick={() => setSelectedObjectiveId(null)} className="inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-gen"><ArrowLeft size={15} /> Volver al listado de objetivos</button>
      <section className="card overflow-hidden">
        <div className="border-b border-slate-100 p-5">
          <p className="text-[10px] font-bold uppercase tracking-[.14em] text-gen">Objetivo SMART</p>
          <h3 className="mt-1 text-lg font-bold text-slate-900">{selectedObjective.title}</h3>
          <p className="section-kicker mt-1">{selectedObjective.items.length} KR / Indicador{selectedObjective.items.length === 1 ? '' : 'es'} asociado{selectedObjective.items.length === 1 ? '' : 's'}</p>
        </div>
        <div className="divide-y divide-slate-100">
          {selectedObjective.items.map(item => <div key={`${item.id}-${item.pendingFollowup?.followup_id || item.latestHistory?.followup_id || 'row'}`} className="p-5">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div className="min-w-0">
                <p className="text-base font-bold text-slate-800">{item.keyResultTitle || item.name}</p>
                <p className="mt-1 text-sm font-medium text-slate-500">{item.name}</p>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                <button type="button" onClick={() => navigate(`/indicadores/${item.id}`)} className="btn-ghost !px-3 !py-2"><Eye size={14} /> Ver detalle</button>
                <button type="button" onClick={() => item.pendingFollowup && onRegister(item.pendingFollowup)} disabled={!item.pendingFollowup} className={`btn-primary !px-3 !py-2 ${item.pendingFollowup ? '' : 'cursor-not-allowed opacity-50'}`}><CirclePlus size={14} /> Registrar seguimiento</button>
              </div>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
              <CompactFact label="Periodo" value={item.pendingFollowup?.period_name || item.latestHistory?.period_name || 'Sin periodo'} />
              <CompactFact label="Fecha límite" value={formatDashboardDate(item.dueDate)} />
              <CompactFact label="Meta" value={item.meta || 'Sin meta'} />
              <CompactFact label="Resultado" value={item.latestHistory ? item.result : 'Pendiente de medición'} />
              <CompactFact label="Cumplimiento" value={item.latestHistory ? formatPercentValue(item.progress) : 'Pendiente'} />
              <div className="rounded-xl bg-slate-50 px-3 py-2"><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Estado</p><div className="mt-1"><StatusBadge status={item.status || 'Pendiente'} /></div></div>
            </div>
          </div>)}
        </div>
      </section>
    </div>
  }

  return <div className="space-y-5">
    {groupedObjectives.length ? <div className="card overflow-hidden">
      <div className="border-b border-slate-100 p-5">
        <h3 className="section-title">Objetivos SMART asignados</h3>
        <p className="section-kicker mt-1">Selecciona un objetivo para ver sus KR / Indicadores y registrar seguimiento.</p>
      </div>
      <div className="thin-scrollbar overflow-x-auto">
        <table className="w-full min-w-[980px] text-left">
          <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400">
            <tr>
              <th className="px-5 py-3">Objetivo SMART</th>
              <th className="px-5 py-3">KR / Indicadores</th>
              <th className="px-5 py-3">Pendientes</th>
              <th className="px-5 py-3">Vencidos</th>
              <th className="px-5 py-3">Reportados</th>
              <th className="px-5 py-3">Cumplimiento general</th>
              <th className="px-5 py-3 text-right"> </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {groupedObjectives.map(objective => {
              const summary = buildObjectiveSummary(objective)
              return <tr key={objective.id} onClick={() => setSelectedObjectiveId(objective.id)} className="cursor-pointer transition-colors hover:bg-slate-50/70">
                <td className="px-5 py-4">
                  <p className="text-sm font-bold text-slate-800">{objective.title}</p>
                </td>
                <td className="px-5 py-4 text-xs font-semibold text-slate-500">{summary.total}</td>
                <td className="px-5 py-4 text-xs font-semibold text-slate-500">{summary.pending}</td>
                <td className="px-5 py-4 text-xs font-semibold text-slate-500">{summary.overdue}</td>
                <td className="px-5 py-4 text-xs font-semibold text-slate-500">{summary.reported}</td>
                <td className="px-5 py-4 text-xs font-semibold text-slate-500">{summary.compliance !== null ? formatPercentValue(summary.compliance) : 'Sin dato'}</td>
                <td className="px-5 py-4 text-right text-slate-300"><ChevronRight size={16} /></td>
              </tr>
            })}
          </tbody>
        </table>
      </div>
    </div> : <div className="card-pad text-center"><p className="text-sm font-medium text-slate-400">No tienes Objetivos SMART disponibles para seguimiento.</p></div>}
  </div>
}

function formatFriendlyFormula(formula, variables = []) {
  if (!formula) return 'Sin fórmula'
  return variables.reduce((current, variable) => {
    const visibleName = variable.displayName || friendlyVariableName(variable)
    if (!variable.code || !visibleName) return current
    return current.replace(new RegExp(`\\b${escapeRegExp(variable.code)}\\b`, 'g'), visibleName)
  }, formula).replace(/\*/g, '×').replace(/\s*\/\s*/g, '\n/ ')
}

function friendlyVariableName(variable) {
  const rawName = String(variable?.name || '').trim()
  const code = String(variable?.code || '').trim()
  if (rawName && rawName !== code && !rawName.includes('_')) return rawName
  return humanizeIdentifier(rawName || code)
}

function humanizeIdentifier(value) {
  return String(value || '').replace(/_/g, ' ').replace(/\s+/g, ' ').trim().replace(/\b\w/g, character => character.toUpperCase())
}

function escapeRegExp(value) {
  return String(value).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function formatPercentValue(value) {
  return value === null || value === undefined ? 'Sin dato' : `${normalizePercent(value)}%`
}

function mapFollowupWorkflowStatus(status) {
  if (status === 'COMPLETED') return 'Registrado'
  if (status === 'OVERDUE') return 'Vencido'
  if (status === 'IN_PROGRESS') return 'En seguimiento'
  return 'Pendiente'
}

function isEditableFollowupStatus(status) {
  return status === 'PENDING' || status === 'IN_PROGRESS' || status === 'OVERDUE'
}

function resolveFollowupStateLabel(followup) {
  if (!followup) return 'Pendiente'
  return mapFollowupWorkflowStatus(followup.status)
}

function getFollowupEvidenceList(followup, historyRow = null) {
  if (Array.isArray(followup?.evidences) && followup.evidences.length) return followup.evidences
  if (historyRow?.evidence) return [historyRow.evidence]
  return []
}

function formatEvidenceTypeLabel(evidence) {
  const rawType = evidence?.mime_type || evidence?.type || ''
  const fileName = evidence?.file_name || evidence?.name || ''
  const extension = fileName.includes('.') ? fileName.split('.').pop()?.toLowerCase() : ''

  if (rawType.includes('pdf') || extension === 'pdf') return 'PDF'
  if (rawType.includes('sheet') || rawType.includes('excel') || extension === 'xls' || extension === 'xlsx') return 'Excel'
  if (rawType.includes('png') || extension === 'png') return 'PNG'
  if (rawType.includes('jpeg') || rawType.includes('jpg') || extension === 'jpg' || extension === 'jpeg') return 'JPG'
  if (rawType.includes('image')) return 'Imagen'
  return extension ? extension.toUpperCase() : 'Archivo'
}

function formatEvidenceSize(fileSize) {
  if (!fileSize || Number(fileSize) <= 0) return null
  const size = Number(fileSize)
  if (size >= 1024 * 1024) return `${(size / (1024 * 1024)).toFixed(1)} MB`
  if (size >= 1024) return `${Math.round(size / 1024)} KB`
  return `${size} B`
}

function mapResultStatus(status) {
  if (status === 'SUCCESS') return 'Cumplido'
  if (status === 'DANGER') return 'En riesgo'
  return 'Pendiente'
}

function downloadHistory(row) {
  const headers = ['Periodo', 'Resultado', 'Cumplimiento', 'Estado', 'Fecha de registro', 'Evidencia']
  const lines = row.history.map(item => [item.period_name, item.result ?? '', item.compliance ?? '', mapResultStatus(item.status), formatDashboardDate(item.submitted_at), item.evidence?.file_name || ''].map(value => `"${String(value).replace(/"/g, '""')}"`).join(','))
  const blob = new Blob([[headers.join(','), ...lines].join('\n')], { type: 'application/vnd.ms-excel;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `historico-${normalizeVariableCode(row.name || 'indicador')}.xls`
  link.click()
  URL.revokeObjectURL(url)
}

function IndicatorsWizard() {
  const navigate = useNavigate()
  const { indicatorId } = useParams()
  const isEditing = Boolean(indicatorId)
  const [step, setStep] = useState(1)
  const [catalogs, setCatalogs] = useState(null)
  const [keyResults, setKeyResults] = useState(defaultWizardCatalogs.keyResults)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [created, setCreated] = useState(null)
  const [originalVariableIds, setOriginalVariableIds] = useState([])
  const [indicator, setIndicator] = useState({
    name: '', description: '', objective_type_id: '', perspective_id: '', objective_title: '', area_id: '',
    key_result_id: '', kr_title: 'KR 1', kr_description: '', assigned_user_id: '', periodicity_id: '',
    indicator_type_id: '', target_value: '', start_date: '', end_date: '',
    formula_expression: '', target_direction: 'GREATER_IS_BETTER', measurement_unit: 'Porcentaje', allow_multiple_submissions: true,
    strategic_actions: '', resources_current: '', gaps: '', budget_required: '', plan_start_date: '', plan_end_date: '',
  })
  const [variables, setVariables] = useState([newIndicatorVariable()])
  const steps = ['Información General', 'KR', 'Medición', 'Plan estratégico', 'Confirmación']

  useEffect(() => {
    let active = true
    Promise.all([getCatalogs(), getKeyResults(), getIndicators(), getIndicatorVariables(), getStrategicPerspectives(), getObjectives()])
      .then(([catalogData, keyResultRows, indicatorRows, variableRows, perspectiveRows, objectiveRows]) => {
        if (!active) return
        const mergedCatalogs = mergeWizardCatalogDefaults({ ...catalogData, perspectives: perspectiveRows, objectives: objectiveRows })
        setCatalogs(mergedCatalogs)
        setKeyResults(defaultWizardCatalogs.keyResults)
        if (indicatorId) {
          const currentIndicator = indicatorRows.find(item => String(item.id) === String(indicatorId))
          if (!currentIndicator) {
            setError('No se encontró el indicador solicitado.')
            setLoading(false)
            return
          }
          const currentVariables = variableRows.filter(item => String(item.indicator_id) === String(indicatorId))
          setIndicator(mapIndicatorForWizard(currentIndicator, keyResultRows, objectiveRows))
          setVariables(currentVariables.length ? currentVariables.map(mapVariableForWizard) : [newIndicatorVariable()])
          setOriginalVariableIds(currentVariables.map(item => item.id))
        } else {
          setIndicator(current => ({ ...current, perspective_id: getInternalPerspectiveId(mergedCatalogs) }))
        }
        setLoading(false)
      })
      .catch(requestError => {
        if (active) {
          setError(requestError.message || 'No fue posible cargar los catálogos del indicador.')
          setLoading(false)
        }
      })
    return () => { active = false }
  }, [indicatorId])

  function updateIndicator(field, value) {
    setIndicator(current => ({ ...current, [field]: value }))
    setError('')
  }

  function updateVariable(index, field, value) {
    setVariables(current => current.map((item, itemIndex) => itemIndex === index ? { ...item, [field]: value } : item))
    setError('')
  }

  function addVariable() {
    setVariables(current => [...current, newIndicatorVariable()])
  }

  function removeVariable(index) {
    setVariables(current => current.filter((_, itemIndex) => itemIndex !== index))
  }

  function goToStep(nextStep) {
    const validation = validateIndicatorWizard(nextStep - 1, indicator, variables)
    if (validation) {
      setError(validation)
      return
    }
    setError('')
    setStep(nextStep)
  }

  async function saveIndicator() {
    const validation = validateIndicatorWizard(4, indicator, variables)
    if (validation) {
      setError(validation)
      return
    }
    const catalogValidation = validateIndicatorCatalogSelections(indicator, variables, catalogs, keyResults)
    if (catalogValidation) {
      setError(catalogValidation)
      return
    }

    setSaving(true)
    setError('')
    let indicatorRow = null
    let objectiveRow = null
    let keyResultRow = null
    let resourceRow = null
    const createdVariables = []
    try {
      if (!isEditing) {
        objectiveRow = await createObjective({
          perspective_id: getInternalPerspectiveId(catalogs),
          title: indicator.objective_title.trim(),
          description: indicator.objective_type_id ? `Tipo de objetivo: ${findById(catalogs.indicatorTypes, indicator.objective_type_id)?.name || indicator.objective_type_id}` : null,
        })
        if (!objectiveRow?.id) throw new Error('El backend no devolvió el objetivo SMART creado.')
        keyResultRow = await createKeyResult({
          objective_id: objectiveRow.id,
          title: indicator.kr_title,
          description: indicator.kr_description?.trim() || null,
          target_date: indicator.plan_end_date || indicator.end_date || null,
        })
        if (!keyResultRow?.id) throw new Error('El backend no devolvió el KR creado.')
      }
      const effectiveKeyResultId = isEditing ? indicator.key_result_id : keyResultRow.id
      const indicatorPayload = toIndicatorPayload({ ...indicator, key_result_id: effectiveKeyResultId, indicator_type_id: indicator.objective_type_id || indicator.indicator_type_id, start_date: indicator.plan_start_date || indicator.start_date, end_date: indicator.plan_end_date || indicator.end_date }, variables)
      console.info('[IndicatorsWizard] POST /indicators payload', indicatorPayload)
      if (isEditing) {
        indicatorRow = await updateIndicator(Number(indicatorId), indicatorPayload)
        if (!indicatorRow?.id) throw new Error('El backend no devolvió el indicador guardado.')
        for (const variable of variables) {
          const variablePayload = toVariablePayload(variable, indicatorRow.id)
          console.info('[IndicatorsWizard] indicator-variable payload', variablePayload)
          if (variable.id) {
            const savedVariable = await updateIndicatorVariable(variable.id, variablePayload)
            if (!savedVariable?.id) throw new Error(`El backend no devolvió la variable ${variable.name} guardada.`)
            createdVariables.push(savedVariable)
          } else {
            const savedVariable = await createIndicatorVariable(variablePayload)
            if (!savedVariable?.id) throw new Error(`El backend no devolvió la variable ${variable.name} guardada.`)
            createdVariables.push(savedVariable)
          }
        }
        const activeIds = variables.map(variable => variable.id).filter(Boolean)
        for (const removedId of originalVariableIds.filter(id => !activeIds.includes(id))) {
          await deleteIndicatorVariable(removedId)
        }
      } else {
        indicatorRow = await createIndicator(indicatorPayload)
        if (!indicatorRow?.id) throw new Error('El backend no devolvió el indicador creado.')
        for (const variable of variables) {
          const variablePayload = toVariablePayload(variable, indicatorRow.id)
          console.info('[IndicatorsWizard] POST /indicator-variables payload', variablePayload)
          const savedVariable = await createIndicatorVariable(variablePayload)
          if (!savedVariable?.id) throw new Error(`El backend no devolvió la variable ${variable.name} creada.`)
          createdVariables.push(savedVariable)
        }
        if (indicator.resources_current?.trim()) {
          resourceRow = await createResource({
            key_result_id: effectiveKeyResultId,
            responsible_user_id: indicator.assigned_user_id,
            name: indicator.resources_current.trim().slice(0, 255),
            description: indicator.resources_current.trim(),
            resource_type: 'Actual',
            status: 'ACTIVE',
          })
        }
        if (indicator.gaps?.trim()) {
          const gapResource = resourceRow || await createResource({
            key_result_id: effectiveKeyResultId,
            responsible_user_id: indicator.assigned_user_id,
            name: 'Recurso por definir',
            description: 'Recurso creado automáticamente para registrar brechas del indicador.',
            resource_type: 'Pendiente',
            status: 'ACTIVE',
          })
          await createResourceGap({
            resource_id: gapResource.id,
            title: indicator.gaps.trim().slice(0, 255),
            description: indicator.gaps.trim(),
            impact: 'Impacta el cumplimiento del indicador.',
            priority: 'MEDIUM',
            status: 'OPEN',
          })
        }
        if (indicator.strategic_actions?.trim()) {
          await createStrategicAction({
            title: indicator.strategic_actions.trim().slice(0, 255),
            description: [indicator.strategic_actions.trim(), indicator.budget_required ? `Presupuesto requerido: ${indicator.budget_required}` : ''].filter(Boolean).join('\n'),
            origin_type: 'KEY_RESULT',
            key_result_id: effectiveKeyResultId,
            resource_gap_id: null,
            responsible_user_id: indicator.assigned_user_id,
            start_date: indicator.plan_start_date || indicator.start_date || null,
            due_date: indicator.plan_end_date || indicator.end_date || null,
            status: 'PENDING',
            priority: 'MEDIUM',
            progress_percentage: 0,
          })
        }
      }
      setCreated({ indicator: indicatorRow, variables: createdVariables })
    } catch (requestError) {
      if (!isEditing) {
        for (const variable of createdVariables.reverse()) {
          if (variable?.id) {
            try { await deleteIndicatorVariable(variable.id) } catch { /* compensación best effort */ }
          }
        }
        if (indicatorRow?.id) {
          try { await deleteIndicator(indicatorRow.id) } catch { /* compensación best effort */ }
        }
      }
      setError(requestError.message || 'No fue posible guardar el indicador y sus variables.')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <DashboardLoading />
  if (!catalogs) return <DashboardError message={error || 'No fue posible cargar la configuración.'} />

  return <>
    <PageIntro eyebrow="Configuración estratégica" title="Configurar Indicador" description={isEditing ? 'Edita la estructura, fórmula y variables de medición del indicador en un solo flujo funcional.' : 'Define la estructura, fórmula y variables de medición del indicador en un solo flujo funcional.'} />
    <div className="mb-6 grid grid-cols-2 gap-2 rounded-2xl border border-slate-200 bg-white p-2 md:grid-cols-5">{steps.map((name, index) => <button key={name} disabled={saving || created} onClick={() => index + 1 <= step && setStep(index + 1)} className={`flex items-center gap-3 rounded-xl p-3 text-left transition ${step === index + 1 ? 'bg-gen text-white shadow-md shadow-gen/15' : step > index + 1 ? 'text-gen' : 'text-slate-400'}`}><span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg text-xs font-bold ${step === index + 1 ? 'bg-white/20' : step > index + 1 ? 'bg-gen/10' : 'bg-slate-100'}`}>{step > index + 1 ? <Check size={14} /> : index + 1}</span><span className="hidden text-xs font-bold sm:block">{name}</span></button>)}</div>
    <div className="grid gap-6 xl:grid-cols-[1fr_320px]">
      <div className="card-pad min-h-[500px]">
        {step === 1 && <IndicatorBasicStep indicator={indicator} catalogs={catalogs} onChange={updateIndicator} />}
        {step === 2 && <IndicatorKrStep indicator={indicator} keyResults={keyResults} onChange={updateIndicator} />}
        {step === 3 && <IndicatorMeasurementStep indicator={indicator} variables={variables} catalogs={catalogs} onIndicatorChange={updateIndicator} onVariableChange={updateVariable} onAdd={addVariable} onRemove={removeVariable} />}
        {step === 4 && <IndicatorStrategicPlanStep indicator={indicator} onChange={updateIndicator} />}
        {step === 5 && <IndicatorConfirmation indicator={indicator} variables={variables} catalogs={catalogs} keyResults={keyResults} created={created} />}
        {error && <div className="mt-5 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">{error}</div>}
        <div className="mt-8 flex justify-between border-t border-slate-100 pt-5">
          <button disabled={step === 1 || saving || created} onClick={() => setStep(step - 1)} className="btn-ghost disabled:opacity-40"><ArrowLeft size={16} /> Anterior</button>
          {created ? <button onClick={() => navigate('/indicadores')} className="btn-primary">Ir a Mis indicadores <ArrowRight size={16} /></button> : step === 5 ? <button disabled={saving} onClick={saveIndicator} className="btn-primary disabled:opacity-50">{saving ? 'Guardando indicador y variables...' : isEditing ? 'Guardar configuración' : 'Guardar indicador completo'}</button> : <button onClick={() => goToStep(step + 1)} className="btn-primary">Continuar <ArrowRight size={16} /></button>}
        </div>
      </div>
      <div className="space-y-5">
        <div className="card-pad"><Sparkles className="mb-4 text-gen" size={22} /><h3 className="font-bold text-slate-800">Parametrización integral</h3><p className="mt-2 text-xs leading-5 text-slate-500">El indicador y sus variables se guardarán como una sola operación funcional.</p><div className="mt-5 h-1.5 overflow-hidden rounded-full bg-slate-100"><div className="h-full rounded-full bg-gen" style={{ width: `${step * 20}%` }} /></div><p className="mt-2 text-[10px] font-bold uppercase tracking-wider text-slate-400">Progreso: {step * 20}%</p></div>
        <div className="card-pad"><h3 className="text-sm font-bold text-slate-700">Progreso de configuración</h3><div className="mt-4 space-y-3">{steps.map((item, i) => <div key={item} className="flex items-center gap-3"><span className={`grid h-6 w-6 place-items-center rounded-full ${step > i ? 'bg-gen text-white' : 'bg-slate-100 text-slate-400'}`}>{step > i ? <Check size={12} /> : <span className="h-1.5 w-1.5 rounded-full bg-current" />}</span><span className={`text-xs font-semibold ${step > i ? 'text-slate-700' : 'text-slate-400'}`}>{item}</span></div>)}</div></div>
      </div>
    </div>
  </>
}

function IndicatorBasicStep({ indicator, catalogs, onChange }) {
  const areaUsers = indicator.area_id ? catalogs.users.filter(user => String(user.area_id) === String(indicator.area_id)) : catalogs.users
  return <><ChartHeader title="Información General" subtitle="Contexto estratégico y responsable del indicador" /><div className="grid gap-5 md:grid-cols-2"><WizardSelect label="Tipo de objetivo *" value={indicator.objective_type_id} options={catalogs.indicatorTypes} onChange={value => onChange('objective_type_id', value)} /><label><span className="label">Objetivo SMART *</span><input className="field" value={indicator.objective_title} onChange={event => onChange('objective_title', event.target.value)} placeholder="Cumplir presupuesto de ingresos de clientes nuevos en 2026" /></label><WizardSelect label="Área *" value={indicator.area_id} options={catalogs.areas} onChange={value => { onChange('area_id', value); onChange('assigned_user_id', '') }} /><WizardSelect label="Responsable *" value={indicator.assigned_user_id} options={areaUsers} onChange={value => onChange('assigned_user_id', value)} /></div></>
}

function IndicatorKrStep({ indicator, keyResults, onChange }) {
  return <><ChartHeader title="KR" subtitle="Cada indicador representa un único KR medible" /><div className="grid gap-5 md:grid-cols-2"><WizardSelect label="KR *" value={indicator.kr_title} options={keyResults} onChange={value => onChange('kr_title', value)} numeric={false} /><label className="md:col-span-2"><span className="label">Descripción del KR *</span><textarea className="field min-h-28 resize-none" value={indicator.kr_description} onChange={event => onChange('kr_description', event.target.value)} placeholder="Describe el resultado clave que se medirá con este indicador." /></label></div></>
}

function IndicatorMeasurementStep({ indicator, variables, catalogs, onIndicatorChange, onVariableChange, onAdd, onRemove }) {
  return <div className="space-y-6"><section><ChartHeader title="Indicador OKR / fórmula" subtitle="Define el indicador, variables, fórmula, meta y regla de evaluación" /><div className="grid gap-5 md:grid-cols-2"><label className="md:col-span-2"><span className="label">Indicador OKR *</span><input className="field" value={indicator.name} onChange={event => onIndicatorChange('name', event.target.value)} placeholder="Cumplimiento del presupuesto de ventas" /></label><label><span className="label">Meta</span><input type="number" step="any" className="field" value={indicator.target_value} onChange={event => onIndicatorChange('target_value', event.target.value)} /></label><WizardSelect label="Unidad de medida" value={indicator.measurement_unit} options={catalogs.measurementUnits} onChange={value => onIndicatorChange('measurement_unit', value)} numeric={false} /><WizardSelect label="Periodicidad de seguimiento *" value={indicator.periodicity_id} options={catalogs.periodicities} onChange={value => onIndicatorChange('periodicity_id', value)} /><WizardSelect label="Regla de evaluación" value={indicator.target_direction} options={catalogs.targetDirections} onChange={value => onIndicatorChange('target_direction', value)} numeric={false} /></div></section><IndicatorVariablesStep variables={variables} catalogs={catalogs} onVariableChange={onVariableChange} onAdd={onAdd} onRemove={onRemove} /><IndicatorFormulaStep indicator={indicator} variables={variables} onIndicatorChange={onIndicatorChange} /></div>
}

function IndicatorStrategicPlanStep({ indicator, onChange }) {
  return <><ChartHeader title="Plan estratégico" subtitle="Acciones, recursos y brechas asociadas al KR" /><div className="grid gap-5 md:grid-cols-2"><label className="md:col-span-2"><span className="label">Acciones estratégicas</span><textarea className="field min-h-24 resize-none" value={indicator.strategic_actions} onChange={event => onChange('strategic_actions', event.target.value)} placeholder="Acciones necesarias para cumplir el KR." /></label><label><span className="label">Recursos actuales</span><textarea className="field min-h-24 resize-none" value={indicator.resources_current} onChange={event => onChange('resources_current', event.target.value)} /></label><label><span className="label">Brechas</span><textarea className="field min-h-24 resize-none" value={indicator.gaps} onChange={event => onChange('gaps', event.target.value)} /></label><label><span className="label">Presupuesto requerido</span><input className="field" value={indicator.budget_required} onChange={event => onChange('budget_required', event.target.value)} placeholder="$ 0" /></label><label><span className="label">Plazo inicio</span><input type="date" className="field" value={indicator.plan_start_date} onChange={event => onChange('plan_start_date', event.target.value)} /></label><label><span className="label">Plazo fin</span><input type="date" className="field" value={indicator.plan_end_date} onChange={event => onChange('plan_end_date', event.target.value)} /></label></div></>
}

function IndicatorVariablesStep({ variables, catalogs, onVariableChange, onAdd, onRemove }) {
  return <><ChartHeader title="Variables" subtitle="Define los datos que alimentarán la fórmula" action={<button type="button" onClick={onAdd} className="btn-ghost !px-3 !py-2"><Plus size={14} /> Agregar variable</button>} /><div className="space-y-4">{variables.map((variable, index) => <div key={variable.localId} className="rounded-xl border border-slate-200 p-4"><div className="mb-4 flex items-center justify-between"><p className="text-xs font-bold uppercase tracking-wider text-slate-500">Variable {index + 1}</p>{variables.length > 1 && <button type="button" onClick={() => onRemove(index)} className="text-xs font-bold text-red-600">Eliminar</button>}</div><div className="grid gap-4 md:grid-cols-2"><label><span className="label">Nombre de la variable *</span><input className="field" value={variable.name} onChange={event => onVariableChange(index, 'name', event.target.value)} placeholder="Ingresos Reales" /></label><WizardSelect label="Tipo de Variable *" value={variable.variable_type_id} options={catalogs.variableTypes} onChange={value => onVariableChange(index, 'variable_type_id', value)} /></div></div>)}</div></>
}

function IndicatorFormulaStep({ indicator, variables, onIndicatorChange }) {
  const normalizedFormula = normalizeFormulaExpression(indicator.formula_expression, variables)
  const formulaValidation = validateFormulaVariables(normalizedFormula, variables)
  const availableVariables = variables.map(variable => ({ ...variable, code: variableCode(variable) })).filter(variable => variable.code)

  function insertVariable(variable) {
    const current = indicator.formula_expression || ''
    const needsSpace = current && !/[\s(*/+-]$/.test(current)
    onIndicatorChange('formula_expression', `${current}${needsSpace ? ' ' : ''}${variable.name}`)
  }

  return <><ChartHeader title="Fórmula" subtitle="Construye la fórmula usando las variables creadas en el paso anterior" /><div className="mb-4 flex flex-wrap gap-2">{availableVariables.map(variable => <button key={variable.localId} type="button" onClick={() => insertVariable(variable)} className="rounded-full border border-gen/20 bg-gen/5 px-3 py-1.5 text-xs font-bold text-gen transition hover:bg-gen hover:text-white">{variable.name}</button>)}</div><label><span className="label">Fórmula *</span><textarea className="field min-h-28 bg-slate-900 font-mono text-sm leading-7 text-[#D7DEC0]" value={indicator.formula_expression} onChange={event => onIndicatorChange('formula_expression', event.target.value)} placeholder="(Ingresos Reales * 100) / Presupuesto" /></label><p className="mt-2 text-xs font-semibold text-slate-400">Usa las variables disponibles para construir la fórmula.</p><div className={`mt-4 rounded-xl border px-4 py-3 text-xs font-semibold ${formulaValidation ? 'border-amber-100 bg-amber-50 text-amber-700' : 'border-green-100 bg-green-50 text-green-700'}`}>{formulaValidation || 'La fórmula utiliza únicamente las variables definidas.'}</div><div className="mt-6 rounded-2xl border border-gen/20 bg-gen/5 p-5"><p className="label text-gen">Vista previa de fórmula</p><p className="break-words text-sm font-semibold text-navy">{indicator.formula_expression || 'La fórmula aparecerá aquí.'}</p><p className="label mt-4 text-gen">Fórmula técnica normalizada</p><p className="break-words font-mono text-sm text-navy">{normalizedFormula || 'La fórmula técnica aparecerá aquí.'}</p></div></>
}

function IndicatorTargetStep({ indicator, catalogs, onChange }) {
  return <><ChartHeader title="Meta y Seguimiento" subtitle="Parametriza periodicidad, tipo, meta, regla de evaluación y vigencia" /><div className="grid gap-5 md:grid-cols-2"><WizardSelect label="Periodicidad *" value={indicator.periodicity_id} options={catalogs.periodicities} onChange={value => onChange('periodicity_id', value)} /><WizardSelect label="Tipo de indicador *" value={indicator.indicator_type_id} options={catalogs.indicatorTypes} onChange={value => onChange('indicator_type_id', value)} /><label><span className="label">Meta</span><input type="number" step="any" className="field" value={indicator.target_value} onChange={event => onChange('target_value', event.target.value)} /></label><WizardSelect label="Regla de evaluación" value={indicator.target_direction} options={catalogs.targetDirections} onChange={value => onChange('target_direction', value)} numeric={false} /><label><span className="label">Fecha inicio</span><input type="date" className="field" value={indicator.start_date} onChange={event => onChange('start_date', event.target.value)} /></label><label><span className="label">Fecha fin</span><input type="date" className="field" value={indicator.end_date} onChange={event => onChange('end_date', event.target.value)} /></label><WizardSelect label="Unidad de medida" value={indicator.measurement_unit} options={catalogs.measurementUnits} onChange={value => onChange('measurement_unit', value)} numeric={false} /></div></>
}

function IndicatorConfirmation({ indicator, variables, catalogs, keyResults, created }) {
  const find = (items, id) => items.find(item => String(item.id) === String(id))?.name || 'Sin dato'
  const user = catalogs.users.find(item => String(item.id) === String(indicator.assigned_user_id))
  return <><ChartHeader title={created ? 'Indicador creado' : 'Confirmar indicador'} subtitle={created ? 'El indicador completo fue guardado correctamente.' : 'Revisa la parametrización completa antes de guardar'} /><div className={`rounded-2xl border p-5 ${created ? 'border-green-200 bg-green-50' : 'border-gen/20 bg-gen/5'}`}><div className="flex items-start justify-between"><div><p className="text-xs font-bold uppercase tracking-wider text-gen">{indicator.kr_title || 'KR sin nombre'} · {find(catalogs.periodicities, indicator.periodicity_id)}</p><h3 className="mt-2 text-xl font-bold text-slate-800">{indicator.name}</h3><p className="mt-2 text-sm text-slate-500">Objetivo SMART: {indicator.objective_title || 'Sin dato'}</p><p className="mt-1 text-sm text-slate-500">Responsable: {user?.name || 'Sin dato'}</p></div><div className="grid h-14 w-14 place-items-center rounded-2xl bg-white text-gen shadow-sm">{created ? <CheckCircle2 /> : <Target />}</div></div><div className="mt-6 grid gap-3 sm:grid-cols-4"><Summary label="Meta" value={indicator.target_value || 'Sin meta'} /><Summary label="Variables" value={`${variables.length} definidas`} /><Summary label="Presupuesto" value={indicator.budget_required || 'Sin dato'} /><Summary label="Plazo" value={indicator.plan_end_date || 'Sin fecha'} /></div><div className="mt-5 rounded-xl bg-white p-4"><p className="label">Fórmula</p><p className="break-words font-mono text-sm text-navy">{indicator.formula_expression}</p></div></div></>
}

function WizardSelect({ label, value, options, onChange, numeric = true }) {
  return <label><span className="label">{label}</span><select className="field" value={value} onChange={event => onChange(event.target.value ? numeric ? Number(event.target.value) : event.target.value : '')}><option value="">Seleccione...</option>{options.map(option => <option key={option.id} value={option.id}>{wizardOptionLabel(option)}</option>)}</select></label>
}

function wizardOptionLabel(option) {
  const label = option.title || option.name || `#${option.id}`
  return option.description ? `${label} - ${option.description}` : label
}

function mergeWizardCatalogDefaults(catalogs = {}) {
  return {
    ...catalogs,
    internalPerspectives: catalogs.perspectives || [],
    perspectives: filterFunctionalPerspectives(catalogs.perspectives || []),
    periodicities: catalogs.periodicities?.length ? catalogs.periodicities : defaultWizardCatalogs.periodicities,
    indicatorTypes: catalogs.indicatorTypes?.length ? catalogs.indicatorTypes : defaultWizardCatalogs.indicatorTypes,
    targetDirections: defaultWizardCatalogs.targetDirections,
    measurementUnits: defaultWizardCatalogs.measurementUnits,
  }
}

function filterFunctionalPerspectives(perspectives = []) {
  return perspectives.filter(item => !hiddenTechnicalPerspectiveNames.some(name => sameName(item.name, name)))
}

function getInternalPerspectiveId(catalogs = {}) {
  return (catalogs.perspectives?.[0] || catalogs.internalPerspectives?.[0])?.id || ''
}

function newIndicatorVariable(overrides = {}) {
  return { localId: `${Date.now()}-${Math.random()}`, code: '', name: '', description: '', variable_type_id: '', default_value: '', is_required: true, ...overrides }
}

function mapIndicatorForWizard(item, keyResults = [], objectives = []) {
  const keyResult = keyResults.find(row => String(row.id) === String(item.key_result_id))
  const objective = objectives.find(row => String(row.id) === String(keyResult?.objective_id))
  return {
    name: item.name || '',
    description: item.description || '',
    objective_type_id: item.indicator_type_id || '',
    perspective_id: objective?.perspective_id || '',
    objective_title: objective?.title || '',
    area_id: '',
    key_result_id: item.key_result_id || '',
    kr_title: keyResult?.title || 'KR 1',
    kr_description: keyResult?.description || '',
    assigned_user_id: item.assigned_user_id || '',
    periodicity_id: item.periodicity_id || '',
    indicator_type_id: item.indicator_type_id || '',
    target_value: item.target_value ?? '',
    start_date: item.start_date || '',
    end_date: item.end_date || '',
    formula_expression: item.formula_expression || '',
    target_direction: item.target_direction || 'GREATER_IS_BETTER',
    measurement_unit: item.measurement_unit || 'Porcentaje',
    allow_multiple_submissions: item.allow_multiple_submissions ?? true,
    strategic_actions: '',
    resources_current: '',
    gaps: '',
    budget_required: '',
    plan_start_date: item.start_date || '',
    plan_end_date: item.end_date || '',
  }
}

function mapVariableForWizard(item) {
  return newIndicatorVariable({
    id: item.id,
    code: item.code || '',
    name: item.name || '',
    description: item.description || '',
    variable_type_id: item.variable_type_id || '',
    default_value: item.default_value || '',
    is_required: item.is_required ?? true,
  })
}

function normalizeVariableCode(value) {
  return value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9_]/g, '_').replace(/_+/g, '_').replace(/^_+|_+$/g, '').replace(/^\d+/, '')
}

function variableCode(variable) {
  return normalizeVariableCode(variable.name || variable.code || '')
}

function normalizeFormulaExpression(formula, variables) {
  if (!formula) return ''
  const variableByCode = new Map(variables.map(variable => [variableCode(variable), variable]).filter(([code]) => code))
  return formula.split(/([()+\-*/])/).map(part => {
    if (/^[()+\-*/]$/.test(part)) return part
    const trimmed = part.trim()
    if (!trimmed) return part
    const normalized = normalizeVariableCode(trimmed)
    if (variableByCode.has(normalized)) {
      return part.replace(trimmed, normalized)
    }
    return part
  }).join('')
}

function validateFormulaVariables(formula, variables) {
  if (!formula.trim()) return 'La fórmula es obligatoria.'
  const codes = variables.map(variableCode).filter(Boolean)
  const duplicate = codes.find((code, index) => codes.indexOf(code) !== index)
  if (duplicate) return `El código ${duplicate} está repetido.`
  const identifiers = formula.match(/[A-Za-z_][A-Za-z0-9_]*/g) || []
  const undefinedCode = identifiers.find(identifier => !codes.includes(identifier))
  if (undefinedCode) return `La fórmula usa la variable no definida: ${undefinedCode}.`
  const unusedCode = codes.find(code => !identifiers.includes(code))
  if (unusedCode) return `La variable ${unusedCode} no se usa en la fórmula.`
  return ''
}

function validateIndicatorWizard(completedStep, indicator, variables) {
  if (completedStep >= 1) {
    if (!indicator.objective_type_id) return 'Seleccione el tipo de objetivo.'
    if (!indicator.objective_title.trim()) return 'El objetivo SMART es obligatorio.'
    if (!indicator.area_id) return 'Seleccione el área.'
    if (!indicator.assigned_user_id) return 'Seleccione el responsable.'
  }
  if (completedStep >= 2) {
    if (!indicator.kr_title) return 'Seleccione el KR.'
    if (!indicator.kr_description.trim()) return 'La descripción del KR es obligatoria.'
  }
  if (completedStep >= 3) {
    if (!indicator.name.trim()) return 'El indicador OKR es obligatorio.'
    if (!variables.length) return 'Defina al menos una variable.'
    const incomplete = variables.find(item => !item.name.trim() || !item.variable_type_id)
    if (incomplete) return 'Complete el nombre y tipo de todas las variables.'
    const invalidCode = variables.find(item => !variableCode(item))
    if (invalidCode) return 'El nombre de cada variable debe permitir generar un código válido.'
    const codes = variables.map(variableCode)
    const duplicate = codes.find((code, index) => codes.indexOf(code) !== index)
    if (duplicate) return 'Hay variables con nombres que generan el mismo código.'
    const formulaError = validateFormulaVariables(normalizeFormulaExpression(indicator.formula_expression, variables), variables)
    if (formulaError) return formulaError
    if (!indicator.periodicity_id) return 'Seleccione la periodicidad.'
  }
  if (completedStep >= 4) {
    if (indicator.plan_start_date && indicator.plan_end_date && indicator.plan_end_date < indicator.plan_start_date) return 'El plazo fin no puede ser anterior al plazo inicio.'
  }
  return ''
}

function validateIndicatorCatalogSelections(indicator, variables, catalogs, keyResults) {
  if (!findById(catalogs.indicatorTypes, indicator.objective_type_id)) return 'Seleccione un tipo de objetivo válido.'
  if (!getInternalPerspectiveId(catalogs)) return 'No existe configuración interna disponible para guardar el objetivo.'
  if (!findById(catalogs.areas, indicator.area_id)) return 'Seleccione un área válida.'
  if (!findById(keyResults, indicator.kr_title)) return 'Seleccione un KR válido.'
  if (!findById(catalogs.users, indicator.assigned_user_id)) return 'Seleccione un responsable válido.'
  if (!findById(catalogs.periodicities, indicator.periodicity_id)) return 'Seleccione una periodicidad válida.'

  const invalidVariable = variables.find(variable => !findById(catalogs.variableTypes, variable.variable_type_id))
  if (invalidVariable) return `Seleccione un tipo de variable válido para ${invalidVariable.name || 'la variable'}.`

  return ''
}

function findById(items = [], id) {
  return items.find(item => String(item.id) === String(id))
}

function toIndicatorPayload(indicator, variables = []) {
  return {
    key_result_id: indicator.key_result_id,
    assigned_user_id: indicator.assigned_user_id,
    name: indicator.name.trim(),
    indicator_type_id: indicator.indicator_type_id,
    periodicity_id: indicator.periodicity_id,
    allow_multiple_submissions: indicator.allow_multiple_submissions,
    formula_expression: normalizeFormulaExpression(indicator.formula_expression, variables),
    target_direction: indicator.target_direction,
    description: indicator.description?.trim() || `Unidad de medida: ${indicator.measurement_unit || 'Sin dato'}`,
    target_value: indicator.target_value === '' ? null : Number(indicator.target_value),
    start_date: indicator.start_date || null,
    end_date: indicator.end_date || null,
    is_active: true,
  }
}

function toVariablePayload(variable, indicatorId) {
  return {
    indicator_id: indicatorId,
    code: variableCode(variable),
    name: variable.name.trim(),
    description: null,
    variable_type_id: variable.variable_type_id,
    default_value: null,
    is_required: true,
  }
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

function Tracking({ profile }) {
  const navigate = useNavigate()
  const location = useLocation()
  const [state, setState] = useState({ loading: true, error: '', success: '', followups: [], indicators: [], variables: [], histories: {}, catalogs: null, keyResults: [], objectives: [] })
  const [trackingFollowup, setTrackingFollowup] = useState(null)

  async function loadTracking() {
    setState(current => ({ ...current, loading: true, error: '', success: '' }))
    try {
      const [followups, indicatorRows, variableRows, catalogs, keyResults, objectives] = await Promise.all([getPendingFollowups(), getIndicators(), getIndicatorVariables(), getCatalogs(), getKeyResults(), getObjectives()])
      const leaderIndicators = profile?.backendRole === 'LEADER'
        ? indicatorRows.filter(item => String(item.assigned_user_id) === String(profile.id))
        : indicatorRows
      const histories = {}
      await Promise.all(leaderIndicators.map(async indicator => {
        histories[indicator.id] = await getFollowupHistory(indicator.id)
      }))
      setState({ loading: false, error: '', success: '', followups, indicators: indicatorRows, variables: variableRows, histories, catalogs, keyResults, objectives })
    } catch (requestError) {
      setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar seguimientos.', success: '' }))
    }
  }

  useEffect(() => {
    loadTracking()
  }, [])

  useEffect(() => {
    if (state.loading || trackingFollowup || !location.state?.indicatorId) return
    const pending = state.followups.find(item => String(item.indicator_id) === String(location.state.indicatorId) && (profile?.backendRole !== 'LEADER' || String(item.leader_id) === String(profile.id)))
    if (pending) setTrackingFollowup(pending)
  }, [state.loading, state.followups, trackingFollowup, location.state, profile?.backendRole, profile?.id])

  async function saveFollowup(followup, values, options = {}) {
    await submitFollowup(followup.followup_id, values, profile?.id || 1, options)
    setTrackingFollowup(null)
    await loadTracking()
    setState(current => ({ ...current, success: 'Seguimiento registrado correctamente.' }))
  }

  const visibleFollowups = profile?.backendRole === 'LEADER'
    ? state.followups.filter(item => item.leader_id ? String(item.leader_id) === String(profile.id) : sameName(item.leader_name, profile.name))
    : state.followups
  const leaderTrackingRows = profile?.backendRole === 'LEADER' ? buildLeaderTrackingRows(state, profile, visibleFollowups) : []
  const overdue = profile?.backendRole === 'LEADER'
    ? leaderTrackingRows.filter(item => item.pendingFollowup && Number(item.pendingFollowup.days_overdue || 0) > 0).length
    : visibleFollowups.filter(item => Number(item.days_overdue || 0) > 0).length
  const reported = profile?.backendRole === 'LEADER' ? leaderTrackingRows.filter(item => item.latestHistory).length : 0
  const pendingCount = profile?.backendRole === 'LEADER' ? leaderTrackingRows.filter(item => item.pendingFollowup).length : visibleFollowups.length

  if (profile?.backendRole === 'QUALITY') {
    return <QualityTrackingReadOnly state={state} followups={visibleFollowups} />
  }

  if (trackingFollowup) {
    const indicator = state.indicators.find(item => sameName(item.name, trackingFollowup.indicator_name))
    const variables = state.variables.filter(item => item.indicator_id === indicator?.id)
    return <OperationalTrackingRegister followup={trackingFollowup} indicator={indicator} variables={variables} history={state.histories[indicator?.id] || []} catalogs={state.catalogs} onCancel={() => setTrackingFollowup(null)} onSave={(activeFollowup, values, options) => saveFollowup(activeFollowup, values, options)} />
  }

  return <>
    <PageIntro eyebrow="Gestión de avances" title="Seguimiento de indicadores" description="Consulta tus Objetivos SMART y registra el seguimiento de cada KR / Indicador pendiente." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && state.success && <div className="mb-5 rounded-xl border border-green-100 bg-green-50 px-4 py-3 text-sm font-semibold text-green-700">{state.success}</div>}
    {!state.loading && !state.error && <>
      <div className="mb-4 grid grid-cols-4 gap-2"><MetricCard compact label="Indicadores" value={leaderTrackingRows.length} icon={Target} tone="navy" /><MetricCard compact label="Reportados" value={reported} icon={CheckCircle2} tone="green" /><MetricCard compact label="Vencidos" value={overdue} icon={ShieldAlert} tone="amber" /><MetricCard compact label="Pendientes" value={pendingCount} icon={Clock3} tone="blue" /></div>
      <LeaderTrackingByObjective rows={leaderTrackingRows} onRegister={setTrackingFollowup} />
    </>}
  </>
}

function QualityTrackingReadOnly({ state, followups }) {
  const trackingFilters = ['Todas', 'Sin actualización', 'Bajo cumplimiento', 'Próximo a vencer', 'Objetivo alcanzado']
  const [trackingFilter, setTrackingFilter] = useState('Todas')
  const shown = followups.filter(item => matchesTrackingFilter(item, trackingFilter))
  const rows = buildConsultTrackingRows(state, shown)

  return <>
    <PageIntro eyebrow="Seguimiento" title="Seguimiento" description="Consulta de seguimientos asignados a líderes. QUALITY puede revisar, filtrar y entrar al detalle, sin registrar ni modificar avances." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <>
      <div className="mb-5 flex gap-2 overflow-x-auto pb-1">{trackingFilters.map(item => <button key={item} onClick={() => setTrackingFilter(item)} className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-xs font-bold transition ${trackingFilter === item ? 'bg-gen text-white shadow-lg shadow-gen/20' : 'border border-slate-200 bg-white text-slate-500'}`}>{item}</button>)}</div>
      <TrackingTable rows={rows} role="QUALITY" />
    </>}
  </>
}

function matchesTrackingFilter(followup, filter) {
  if (filter === 'Todas') return true
  const daysOverdue = Number(followup.days_overdue || 0)
  if (filter === 'Sin actualización') return daysOverdue > 0
  if (filter === 'Próximo a vencer') return daysOverdue <= 0
  return false
}

function OperationalTrackingRegister({ followup, indicator, variables, history = [], catalogs = null, onCancel, onSave }) {
  const [values, setValues] = useState({})
  const [comments, setComments] = useState('')
  const [evidence, setEvidence] = useState(null)
  const [isDraggingEvidence, setIsDraggingEvidence] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [detailsLoading, setDetailsLoading] = useState(Boolean(indicator?.key_result_id))
  const [detailsError, setDetailsError] = useState('')
  const [smartKeyResult, setSmartKeyResult] = useState(null)
  const [selectedFollowupId, setSelectedFollowupId] = useState(String(followup.followup_id))

  useEffect(() => {
    let active = true

    async function loadSmartDetail() {
      if (!indicator?.key_result_id) {
        setSmartKeyResult(null)
        setDetailsLoading(false)
        setDetailsError('')
        return
      }

      setDetailsLoading(true)
      setDetailsError('')
      try {
        const response = await getSmartKeyResult(indicator.key_result_id)
        if (!active) return
        setSmartKeyResult(response)
      } catch (requestError) {
        if (!active) return
        setSmartKeyResult(null)
        setDetailsError(requestError.message || 'No fue posible cargar los periodos del indicador.')
      } finally {
        if (active) setDetailsLoading(false)
      }
    }

    loadSmartDetail()
    return () => { active = false }
  }, [indicator?.key_result_id])

  useEffect(() => {
    setSelectedFollowupId(String(followup.followup_id))
    setValues({})
    setComments('')
    setEvidence(null)
    setIsDraggingEvidence(false)
    setError('')
  }, [followup.followup_id])

  const smartMeasurement = smartKeyResult?.measurement || null
  const periodicityName = smartMeasurement
    ? (catalogs?.periodicities?.find(item => String(item.id) === String(smartMeasurement.periodicity_id))?.name || indicator?.periodicity || 'Sin dato')
    : (indicator?.periodicity || 'Sin dato')
  const availableFollowups = smartMeasurement?.followups?.length
    ? smartMeasurement.followups
    : [{
      followup_id: followup.followup_id,
      period_name: followup.period_name,
      due_date: followup.due_date,
      period_target_value: followup.period_target_value,
      status: Number(followup.days_overdue || 0) > 0 ? 'OVERDUE' : 'PENDING',
      latest_submission_id: null,
      submitted_at: null,
      result: null,
      compliance: null,
      is_overachieved: false,
      result_status: null,
      evidences: [],
    }]
  const selectedFollowup = availableFollowups.find(item => String(item.followup_id) === String(selectedFollowupId)) || availableFollowups[0]
  const selectedHistoryRow = history.find(item => String(item.followup_id) === String(selectedFollowup?.followup_id)) || null
  const selectedStateLabel = resolveFollowupStateLabel(selectedFollowup)
  const editablePeriod = isEditableFollowupStatus(selectedFollowup?.status)
  const resultStatus = selectedFollowup?.result_status ? mapResultStatus(selectedFollowup.result_status) : selectedStateLabel
  const selectedTargetValue = selectedFollowup?.target_value_used ?? selectedFollowup?.period_target_value ?? smartMeasurement?.target_value ?? indicator?.target_value
  const selectedResultValue = selectedFollowup?.result ?? selectedHistoryRow?.result ?? null
  const selectedComplianceValue = selectedFollowup?.compliance ?? selectedHistoryRow?.compliance ?? null
  const periodEvidences = getFollowupEvidenceList(selectedFollowup, selectedHistoryRow)
  const visibleEvidences = [
    ...periodEvidences.map(item => ({ ...item, _source: 'saved' })),
    ...(evidence ? [{
      id: `draft-${evidence.name}-${evidence.size || 0}`,
      file_name: evidence.name,
      mime_type: evidence.type || null,
      file_size: evidence.size || null,
      _source: 'draft',
    }] : []),
  ]
  const fields = smartMeasurement?.variables?.length ? smartMeasurement.variables : (variables.length ? variables : [{ code: 'valor', name: 'Valor reportado', is_required: true }])
  const timelineFollowups = [...availableFollowups].sort((left, right) => new Date(left.period_start || 0) - new Date(right.period_start || 0))
  const hasDraftChanges = Boolean(
    Object.values(values).some(value => value !== '' && value !== null && value !== undefined)
    || comments.trim()
    || evidence
  )

  function resetDraft() {
    setValues({})
    setComments('')
    setEvidence(null)
    setIsDraggingEvidence(false)
    setError('')
  }

  function selectEvidenceFile(file) {
    if (!file) return
    setEvidence(file)
  }

  function handleEvidenceInputChange(event) {
    selectEvidenceFile(event.target.files?.[0] || null)
  }

  function clearDraftEvidence() {
    setEvidence(null)
  }

  function handleEvidenceDragOver(event) {
    if (!editablePeriod) return
    event.preventDefault()
    setIsDraggingEvidence(true)
  }

  function handleEvidenceDragLeave(event) {
    if (!editablePeriod) return
    if (event.currentTarget.contains(event.relatedTarget)) return
    setIsDraggingEvidence(false)
  }

  function handleEvidenceDrop(event) {
    if (!editablePeriod) return
    event.preventDefault()
    setIsDraggingEvidence(false)
    selectEvidenceFile(event.dataTransfer?.files?.[0] || null)
  }

  function changePeriod(nextFollowupId) {
    if (!nextFollowupId || String(nextFollowupId) === String(selectedFollowup?.followup_id)) return
    if (hasDraftChanges && !window.confirm('Tienes cambios sin guardar. ¿Deseas cambiar de período y descartarlos?')) return
    setSelectedFollowupId(String(nextFollowupId))
    resetDraft()
  }

  function handleCancel() {
    if (hasDraftChanges && !window.confirm('Tienes cambios sin guardar. ¿Deseas salir del registro?')) return
    onCancel()
  }

  async function submit(event) {
    event.preventDefault()
    if (!editablePeriod) return
    const missing = fields.find(variable => variable.is_required && !values[variable.code])
    if (missing) {
      setError(`El campo ${missing.name} es obligatorio.`)
      return
    }

    setSaving(true)
    setError('')
    try {
      await onSave(selectedFollowup, values, {
        comments,
        evidence: evidence ? { file_name: evidence.name, mime_type: evidence.type || null, file_size: evidence.size || null } : null,
      })
    } catch (requestError) {
      setError(requestError.message || 'No fue posible registrar el seguimiento.')
    } finally {
      setSaving(false)
    }
  }

  return <>
    <div className="mb-4 flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.14em] text-slate-400">
      <button onClick={handleCancel} className="inline-flex items-center gap-2 text-slate-400 transition hover:text-gen"><ArrowLeft size={14} /> Seguimiento</button>
      <ChevronRight size={13} className="text-slate-300" />
      <span className="text-slate-500">Registrar avance</span>
    </div>
    <form onSubmit={submit} className="mx-auto max-w-[1260px] space-y-4">
      <section className="mb-1">
        <p className="text-[11px] font-bold uppercase tracking-[0.16em] text-gen">Registrar seguimiento</p>
        <h2 className="mt-1 text-[28px] font-black tracking-tight text-slate-900">{indicator?.keyResult || followup.indicator_name}</h2>
        {indicator?.name && indicator?.name !== indicator?.keyResult && <p className="mt-1 text-sm font-semibold text-slate-500">{indicator.name}</p>}
        <p className="mt-2 text-sm font-medium text-slate-500">
          {indicator?.area || 'Sin área'} <span className="text-slate-300">•</span> Responsable: {followup.leader_name} <span className="text-slate-300">•</span> Período: {selectedFollowup?.period_name}
        </p>
      </section>

      <section className="card overflow-hidden">
        <div className="border-b border-slate-100 px-4 py-3 sm:px-5">
          <div>
            <h3 className="section-title">Detalle del seguimiento</h3>
            <p className="section-kicker mt-1">Vista compacta del período, meta, estado y vencimiento.</p>
          </div>
        </div>
        <div className="grid gap-3 px-4 py-4 sm:grid-cols-2 lg:grid-cols-6 lg:px-5">
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Responsable</p>
            <p className="mt-1 text-sm font-bold text-slate-700">{followup.leader_name}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 sm:col-span-2 lg:col-span-2">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Período</p>
            <div className="mt-1 flex items-center gap-2">
              <select value={String(selectedFollowup?.followup_id || '')} onChange={event => changePeriod(event.target.value)} className="field !min-h-0 !rounded-xl !border-slate-200 !bg-white !py-2 !text-sm !font-semibold">
                {availableFollowups.map(item => <option key={item.followup_id} value={item.followup_id}>{item.period_name} - {resolveFollowupStateLabel(item)}</option>)}
              </select>
              <StatusBadge status={selectedStateLabel} />
            </div>
            {detailsLoading && <p className="mt-1 text-[11px] font-medium text-slate-400">Cargando períodos...</p>}
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Meta</p>
            <p className="mt-1 text-sm font-bold text-slate-700">{formatTargetValue(selectedTargetValue, smartMeasurement?.value_type || indicator?.value_type || 'NUMBER', smartMeasurement?.value_type_label || indicator?.value_type_label)}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Periodicidad</p>
            <p className="mt-1 text-sm font-bold text-slate-700">{periodicityName}</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Fecha límite</p>
            <p className="mt-1 text-sm font-bold text-slate-700">{formatDashboardDate(selectedFollowup?.due_date)}</p>
          </div>
        </div>
      </section>

      <div className="space-y-4">
        <section className="card overflow-hidden">
          <div className="border-b border-slate-100 px-4 py-3 sm:px-5">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <h3 className="section-title">Variables del período</h3>
                <p className="section-kicker mt-1">Espacio de trabajo compacto para capturar los valores de la fórmula.</p>
              </div>
              {!editablePeriod && <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-[10px] font-bold text-slate-500">Solo consulta</span>}
            </div>
          </div>
          <div className="px-4 py-4 sm:px-5">
            <div className="grid gap-3 md:grid-cols-2">
              {fields.map(variable => <label key={variable.code} className="rounded-xl border border-slate-200 bg-white px-3 py-2.5">
                <div className="mb-2 flex items-center justify-between gap-3">
                  <span className="text-[11px] font-bold text-slate-700">{variable.name}</span>
                  <span className="text-[10px] font-medium uppercase tracking-wider text-slate-400">{variable.code}</span>
                </div>
                <input
                  type="number"
                  min="0"
                  value={values[variable.code] || ''}
                  onChange={event => setValues(current => ({ ...current, [variable.code]: event.target.value }))}
                  disabled={!editablePeriod}
                  className="field !min-h-0 !rounded-xl !border-slate-200 !bg-slate-50 !px-3 !py-2.5 !text-sm disabled:cursor-not-allowed disabled:opacity-70"
                  placeholder={variable.default_value || '0'}
                />
              </label>)}
            </div>
            {(smartMeasurement?.formula_expression || indicator?.formula_expression) && <details className="mt-3 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-xs text-slate-500">
              <summary className="cursor-pointer font-bold text-slate-600">Ver fórmula</summary>
              <p className="mt-2 whitespace-pre-line break-words font-mono text-[12px] text-slate-700">{formatFriendlyFormula(smartMeasurement?.formula_expression || indicator?.formula_expression, fields)}</p>
            </details>}
          </div>
        </section>

        <section className="card overflow-hidden">
          <div className="border-b border-slate-100 px-4 py-3 sm:px-5">
            <h3 className="section-title">Vista previa del resultado</h3>
            <p className="section-kicker mt-1">Resumen inmediato del período seleccionado antes de guardar.</p>
          </div>
          <div className="px-4 py-4 sm:px-5">
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Resultado</p>
                <p className="mt-1 text-sm font-bold text-slate-800">{selectedResultValue !== null && selectedResultValue !== undefined ? formatValueByType(selectedResultValue, smartMeasurement?.value_type || indicator?.value_type || 'NUMBER', smartMeasurement?.value_type_label || indicator?.value_type_label) : 'Pendiente de registro'}</p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Meta</p>
                <p className="mt-1 text-sm font-bold text-slate-800">{formatTargetValue(selectedTargetValue, smartMeasurement?.value_type || indicator?.value_type || 'NUMBER', smartMeasurement?.value_type_label || indicator?.value_type_label)}</p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Cumplimiento</p>
                <p className="mt-1 text-sm font-bold text-slate-800">{formatPercentValue(selectedComplianceValue)}</p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Estado</p>
                <div className="mt-1 flex flex-wrap items-center gap-2">
                  <StatusBadge status={resultStatus} />
                </div>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Sobrecumplimiento</p>
                <div className="mt-1 flex flex-wrap items-center gap-2">
                  <p className="text-sm font-bold text-slate-700">{selectedFollowup?.is_overachieved ? 'Sí' : 'No'}</p>
                  {selectedFollowup?.is_overachieved && <OverachievementBadge compact />}
                </div>
              </div>
            </div>
          </div>
          {!editablePeriod && <div className="border-t border-slate-100 bg-slate-50 px-4 py-3 text-xs font-medium text-slate-500 sm:px-5">Este período ya fue registrado. Puedes navegar, revisar resultado y evidencias, pero no editarlo nuevamente desde esta vista.</div>}
        </section>

        <section className="card overflow-hidden">
          <div className="border-b border-slate-100 px-4 py-3 sm:px-5">
            <h3 className="section-title">Comentarios y evidencias</h3>
            <p className="section-kicker mt-1">Documenta observaciones del período y adjunta sus soportes en un mismo bloque.</p>
          </div>
          <div className="px-4 py-4 sm:px-5">
            <div>
              <p className="mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">Comentarios</p>
              <textarea value={comments} onChange={event => setComments(event.target.value)} disabled={!editablePeriod} className="field min-h-[112px] resize-none !rounded-xl !border-slate-200 !bg-slate-50 !py-3 disabled:cursor-not-allowed disabled:opacity-70" placeholder="Describe avances, desviaciones, decisiones o compromisos..." />
            </div>
            <div className="mt-4 border-t border-slate-100 pt-4">
              <p className="mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">Evidencias</p>
            </div>
            <label
              onDragOver={handleEvidenceDragOver}
              onDragLeave={handleEvidenceDragLeave}
              onDrop={handleEvidenceDrop}
              className={`block rounded-2xl border px-4 py-4 transition ${editablePeriod ? (isDraggingEvidence ? 'border-gen bg-gen/10 shadow-[0_0_0_3px_rgba(129,142,83,0.12)]' : 'cursor-pointer border-slate-200 bg-slate-50 hover:border-gen/40 hover:bg-gen/5') : 'cursor-not-allowed border-slate-200 bg-slate-50 text-slate-400'}`}
            >
              <div className="flex flex-col items-center gap-2 text-center">
                <span className={`grid h-10 w-10 place-items-center rounded-2xl ${editablePeriod ? 'bg-white text-gen' : 'bg-white text-slate-300'}`}><Upload size={18} /></span>
                <div>
                  <p className="text-sm font-bold text-slate-700">{isDraggingEvidence ? 'Suelta tu archivo aquí' : 'Arrastra tus archivos aquí'}</p>
                  <p className="mt-1 text-[11px] text-slate-400">o selecciona un archivo desde tu equipo</p>
                </div>
                <span className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-700">Seleccionar archivos</span>
                <p className="text-[11px] text-slate-400">PDF • Excel • PNG • JPG</p>
              </div>
              <input type="file" accept=".pdf,.xls,.xlsx,image/*" disabled={!editablePeriod} className="hidden" onChange={handleEvidenceInputChange} />
            </label>
            {visibleEvidences.length > 0 && <div className="mt-3 divide-y divide-slate-100">
              {visibleEvidences.map(item => <div key={`${item._source}-${item.id || item.file_name}`} className="flex items-start gap-3 py-2.5">
                <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-slate-50 text-slate-500">
                  <FileText size={14} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-bold text-slate-700">{item.file_name || 'Evidencia adjunta'}</p>
                  <p className="mt-0.5 text-[11px] font-medium text-slate-400">
                    {formatEvidenceTypeLabel(item)}
                    {formatEvidenceSize(item.file_size) ? ` · ${formatEvidenceSize(item.file_size)}` : ''}
                    {item._source === 'draft' ? ' · Nuevo' : ''}
                  </p>
                </div>
                <div className="flex shrink-0 items-center gap-2 pt-0.5">
                  {item.file_path && <a href={item.file_path} target="_blank" rel="noreferrer" className="text-[11px] font-bold text-slate-500 transition hover:text-gen">Ver</a>}
                  {item.file_path && <a href={item.file_path} download className="text-[11px] font-bold text-slate-500 transition hover:text-gen">Descargar</a>}
                  {item._source === 'draft' && editablePeriod && <button type="button" onClick={clearDraftEvidence} className="text-[11px] font-bold text-slate-500 transition hover:text-red-600">Eliminar</button>}
                </div>
              </div>)}
            </div>}
          </div>
        </section>

        <section className="card overflow-hidden">
          <div className="border-b border-slate-100 px-4 py-3 sm:px-5">
            <h3 className="section-title">Historial</h3>
            <p className="section-kicker mt-1">Cambia de período desde aquí o usa el selector superior.</p>
          </div>
          <div className="thin-scrollbar overflow-x-auto">
            <table className="w-full min-w-[720px] text-left">
              <thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-4 py-3 sm:px-5">Período</th>
                  <th className="px-4 py-3">Fecha límite</th>
                  <th className="px-4 py-3">Cumplimiento</th>
                  <th className="px-4 py-3">Estado</th>
                  <th className="px-4 py-3 text-right sm:px-5">Vista</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {timelineFollowups.map(item => {
                  const active = String(item.followup_id) === String(selectedFollowup?.followup_id)
                  return <tr key={item.followup_id} onClick={() => changePeriod(item.followup_id)} className={`cursor-pointer transition ${active ? 'bg-gen/5' : 'hover:bg-slate-50'}`}>
                    <td className="px-4 py-3 sm:px-5">
                      <p className="text-sm font-bold text-slate-700">{item.period_name}</p>
                    </td>
                    <td className="px-4 py-3 text-xs font-semibold text-slate-500">
                      {formatDashboardDate(item.due_date)}
                    </td>
                    <td className="px-4 py-3 text-xs font-bold text-slate-600">
                      {item.compliance !== null && item.compliance !== undefined ? formatPercentValue(item.compliance) : 'Pendiente'}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={resolveFollowupStateLabel(item)} />
                    </td>
                    <td className="px-4 py-3 text-right sm:px-5">
                      <span className={`inline-flex rounded-full px-2.5 py-1 text-[10px] font-bold ${active ? 'bg-gen text-white' : 'bg-slate-100 text-slate-500'}`}>
                        {active ? 'Activo' : 'Ver'}
                      </span>
                    </td>
                  </tr>
                })}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      {detailsError && <div className="rounded-xl border border-amber-100 bg-amber-50 px-4 py-3 text-sm font-semibold text-amber-700">{detailsError}</div>}
      {error && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">{error}</div>}
      <div className="flex flex-col-reverse gap-2 border-t border-slate-200 bg-white px-1 py-3 sm:flex-row sm:justify-end">
        <button type="button" onClick={handleCancel} className="btn-ghost !px-4 !py-2.5">Cancelar</button>
        <button type="submit" disabled={saving || !editablePeriod} className="btn-primary !px-4 !py-2.5 disabled:cursor-not-allowed disabled:opacity-50"><Check size={16} /> {saving ? 'Guardando...' : 'Guardar Seguimiento'}</button>
      </div>
    </form>
  </>
}
function Compliance({ items = indicators, isLeader = false }) {
  const cards = [{ title: 'Sin actualizar', value: items.filter(item => item.status === 'Pendiente').length, icon: Clock3, tone: 'text-slate-500 bg-slate-100' }, { title: 'Por debajo de lo esperado', value: items.filter(item => item.progress < 75).length, icon: TrendingUp, tone: 'text-amber-600 bg-amber-50' }, { title: 'Próximo a vencer', value: items.filter(item => item.status === 'En seguimiento').length, icon: Bell, tone: 'text-slate-600 bg-slate-50' }, { title: 'Objetivo alcanzado', value: items.filter(item => item.status === 'Cumplido').length, icon: CheckCircle2, tone: 'text-green-600 bg-green-50' }]
  return <><PageIntro eyebrow="Análisis de desempeño" title="Cumplimiento estratégico" description={isLeader ? 'Analiza únicamente tus indicadores asignados.' : 'Analiza los resultados y prioriza acciones para mejorar el desempeño.'} action={<button className="btn-ghost"><FileBarChart size={16} /> Generar reporte</button>} /><div className="mb-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{cards.map(item => <div key={item.title} className="card flex items-center gap-4 p-4"><span className={`grid h-11 w-11 place-items-center rounded-xl ${item.tone}`}><item.icon size={19} /></span><div><p className="text-2xl font-bold text-slate-800">{item.value}</p><p className="text-xs font-medium text-slate-400">{item.title}</p></div><ChevronRight className="ml-auto text-slate-300" size={16} /></div>)}</div><div className="card overflow-hidden"><div className="flex flex-col gap-3 border-b border-slate-100 p-5 sm:flex-row sm:items-center sm:justify-between"><div><h3 className="section-title">Matriz de cumplimiento</h3><p className="section-kicker mt-1">{isLeader ? 'Resultados de tus indicadores' : 'Resultados consolidados por indicador'}</p></div><div className="flex gap-2">{!isLeader && <button className="btn-ghost !px-3 !py-2">Todas las áreas <ChevronDown size={14} /></button>}<button className="btn-ghost !px-3 !py-2"><Search size={14} /></button></div></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[800px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Meta</th><th className="p-4">Resultado</th><th className="p-4">Cumplimiento</th><th className="p-4">Estado</th></tr></thead><tbody className="divide-y divide-slate-100">{items.map(item => <tr key={item.name} className="hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.area}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{item.meta}</td><td className="p-4 text-xs font-bold text-slate-700">{item.result}</td><td className="p-4"><div className="flex w-44 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold">{item.progress}%</span></div></td><td className="p-4"><StatusBadge status={item.status} /></td></tr>)}</tbody></table></div></div></>
}

function EvidenceLibrary() {
  const [leader, setLeader] = useState(allLeadersOption)
  const [indicator, setIndicator] = useState('Todos los indicadores')
  const [period, setPeriod] = useState('Todos los periodos')
  const [state, setState] = useState({ loading: true, error: '', followups: [] })

  useEffect(() => {
    let active = true
    getPendingFollowups()
      .then(rows => {
        if (active) setState({ loading: false, error: '', followups: rows })
      })
      .catch(requestError => {
        if (active) setState({ loading: false, error: requestError.message || 'No fue posible consultar evidencias.', followups: [] })
      })
    return () => { active = false }
  }, [])

  const leaders = [allLeadersOption, ...Array.from(new Set(state.followups.map(item => item.leader_name).filter(Boolean)))]
  const indicatorOptions = ['Todos los indicadores', ...Array.from(new Set(state.followups.map(item => item.indicator_name).filter(Boolean)))]
  const periods = ['Todos los periodos', ...Array.from(new Set(state.followups.map(item => item.period_name).filter(Boolean)))]
  const contextRows = state.followups.filter(item => (leader === allLeadersOption || item.leader_name === leader) && (indicator === 'Todos los indicadores' || item.indicator_name === indicator) && (period === 'Todos los periodos' || item.period_name === period))

  return <>
    <PageIntro eyebrow="Auditoría de proceso" title="Evidencias" description="Consulta de evidencias cargadas por líderes. QUALITY solo consulta y descarga cuando el backend exponga el archivo." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <>
      <div className="mb-6 grid gap-3 md:grid-cols-3">
        <select value={leader} onChange={event => setLeader(event.target.value)} className="field !py-3">{leaders.map(item => <option key={item}>{item}</option>)}</select>
        <select value={indicator} onChange={event => setIndicator(event.target.value)} className="field !py-3">{indicatorOptions.map(item => <option key={item}>{item}</option>)}</select>
        <select value={period} onChange={event => setPeriod(event.target.value)} className="field !py-3">{periods.map(item => <option key={item}>{item}</option>)}</select>
      </div>
      <div className="card overflow-hidden"><div className="flex items-center justify-between border-b border-slate-100 p-5"><div><h3 className="section-title">Evidencias cargadas</h3><p className="section-kicker mt-1">Consulta de soportes registrados por indicador</p></div></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[860px] text-left"><thead><tr className="bg-slate-50/70 text-[10px] font-bold uppercase tracking-[.12em] text-slate-400"><th className="px-5 py-3">Líder</th><th className="px-5 py-3">Indicador</th><th className="px-5 py-3">Periodo</th><th className="px-5 py-3">Fecha de carga</th><th className="px-5 py-3">Evidencia</th><th className="px-5 py-3">Descarga</th></tr></thead><tbody className="divide-y divide-slate-100">{contextRows.length ? contextRows.map(item => <tr key={item.followup_id} className="hover:bg-slate-50/60"><td className="px-5 py-4 text-xs font-semibold text-slate-500">{item.leader_name}</td><td className="px-5 py-4 text-sm font-bold text-slate-700">{item.indicator_name}</td><td className="px-5 py-4 text-xs font-semibold text-slate-500">{item.period_name}</td><td className="px-5 py-4 text-xs font-semibold text-slate-400">Sin dato</td><td className="px-5 py-4 text-xs font-semibold text-slate-400">No hay evidencia cargada</td><td className="px-5 py-4"><button disabled className="rounded-lg bg-slate-100 px-3 py-2 text-[11px] font-bold text-slate-400">Descargar</button></td></tr>) : <tr><td colSpan="6" className="px-5 py-8 text-center text-sm font-medium text-slate-400">No hay información disponible.</td></tr>}</tbody></table></div></div>
    </>}
  </>
}
function Alerts({ profile, isLeader = false }) {
  const filters = ['Todas', 'Sin actualización', 'Bajo cumplimiento', 'Próximo a vencer', 'Objetivo alcanzado']
  const navigate = useNavigate()
  const [state, setState] = useState({ loading: true, error: '', indicators: [], catalogs: null, keyResults: [], histories: {}, pending: [] })
  const [filter, setFilter] = useState('Todas')
  async function loadAlerts() {
    setState(current => ({ ...current, loading: true, error: '' }))
    try {
      const [indicatorRows, catalogs, keyResults, pending] = await Promise.all([getIndicators(), getCatalogs(), getKeyResults(), getPendingFollowups()])
      const histories = {}
      await Promise.all(indicatorRows.map(async indicator => {
        try {
          histories[indicator.id] = await getFollowupHistory(indicator.id)
        } catch {
          histories[indicator.id] = []
        }
      }))
      setState({ loading: false, error: '', indicators: indicatorRows, catalogs, keyResults, histories, pending })
    } catch (requestError) {
      setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar condiciones de cumplimiento.' }))
    }
  }

  useEffect(() => {
    loadAlerts()
  }, [])

  const mapped = state.indicators
    .filter(item => !isLeader || String(item.assigned_user_id) === String(profile?.id))
    .map(item => {
      const row = mapIndicatorForBank(item, state.catalogs, state.keyResults, state.histories[item.id] || [])
      const pending = state.pending.find(candidate => String(candidate.indicator_id) === String(item.id))
      return { ...row, pendingFollowup: pending, alertType: getIndicatorAlertType(row, pending), dueDate: pending?.due_date || row.due }
    })
  const shown = (filter === 'Todas' ? mapped : mapped.filter(item => item.alertType === filter)).filter(item => item.alertType)

  return <><PageIntro eyebrow="Seguimiento" title="Cumplimiento" description="Indicadores clasificados por condición para priorizar la gestión." />{state.loading && <DashboardLoading />}{!state.loading && state.error && <DashboardError message={state.error} />}{!state.loading && !state.error && <><div className="mb-5 flex gap-2 overflow-x-auto pb-1">{filters.map(item => <button key={item} onClick={() => setFilter(item)} className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-xs font-bold transition ${filter === item ? 'bg-gen text-white shadow-lg shadow-gen/20' : 'border border-slate-200 bg-white text-slate-500'}`}>{item}</button>)}</div><div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Indicadores por condición</h3><p className="section-kicker mt-1">Estado calculado desde indicadores, seguimientos e histórico real</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[1050px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Indicador</th><th className="p-4">Responsable</th><th className="p-4">Estado seguimiento</th><th className="p-4">Cumplimiento</th><th className="p-4">Último seguimiento</th><th className="p-4">Fecha límite</th><th className="p-4">Acción</th></tr></thead><tbody className="divide-y divide-slate-100">{shown.length ? shown.map(item => <tr key={item.id} className="hover:bg-slate-50"><td className="p-4"><p className="text-sm font-bold text-slate-700">{item.name}</p><p className="text-[11px] text-slate-400">{item.alertType}</p></td><td className="p-4 text-xs font-semibold text-slate-500">{item.owner}</td><td className="p-4"><div className="flex items-center gap-2"><StatusBadge status={item.measurementStatus} />{item.isOverachieved && <OverachievementBadge compact />}</div></td><td className="p-4"><div className="flex w-40 items-center gap-3"><Progress value={item.progress} slim color={item.progress < 75 ? 'bg-red-500' : item.progress < 90 ? 'bg-amber-500' : 'bg-gen'} /><span className="text-xs font-bold text-slate-700">{item.progress}%</span></div></td><td className="p-4 text-xs font-semibold text-slate-500">{item.lastUpdate}</td><td className="p-4 text-xs font-semibold text-slate-500">{formatDashboardDate(item.dueDate)}</td><td className="p-4"><button onClick={() => navigate(`/indicadores/${item.id}`)} className="rounded-lg bg-slate-100 px-3 py-2 text-[11px] font-bold text-slate-600 hover:bg-slate-200">Ver detalle</button></td></tr>) : <tr><td colSpan="7" className="p-8 text-center text-sm font-medium text-slate-400">No hay registros para el filtro seleccionado.</td></tr>}</tbody></table></div></div></>}
  </>
}
function Reports({ profile }) {
  const [state, setState] = useState({ loading: true, error: '', resources: [], gaps: [], actions: [] })
  useEffect(() => {
    let active = true

    async function loadOperationalData() {
      try {
        const [resources, gaps, actions] = await Promise.all([getResources(), getResourceGaps(), getStrategicActions()])
        if (active) setState({ loading: false, error: '', resources, gaps, actions })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar operación BSC.' }))
      }
    }

    loadOperationalData()

    return () => {
      active = false
    }
  }, [])
  const reports = [{ name: 'Informe Ejecutivo BSC', desc: 'Resumen general para comité directivo', icon: FileBarChart, tag: 'Mensual' }, { name: 'Cumplimiento por Áreas', desc: 'Comparativo de desempeño organizacional', icon: BarChart3, tag: 'Dinámico' }, { name: 'Detalle de Indicadores', desc: 'Resultados, metas y evidencias registradas', icon: FileText, tag: 'Completo' }, { name: 'Riesgos de Cumplimiento', desc: 'Consolidado de desviaciones estratégicas', icon: ShieldAlert, tag: 'Semanal' }]
  const visibleActions = profile?.backendRole === 'LEADER' ? state.actions.filter(item => item.responsible_user_id === profile.id) : state.actions
  return <><PageIntro eyebrow="Informes estratégicos" title="Centro de reportes" description="Genera informes claros y listos para compartir con los equipos directivos." /><div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">{reports.map(item => <div key={item.name} className="card-pad group"><div className="mb-6 flex items-start justify-between"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-gen/10 text-gen transition group-hover:bg-gen group-hover:text-white"><item.icon size={21} /></span><span className="rounded-full bg-slate-50 px-2.5 py-1 text-[10px] font-bold text-slate-400">{item.tag}</span></div><h3 className="text-sm font-bold text-slate-700">{item.name}</h3><p className="mt-2 min-h-10 text-xs leading-5 text-slate-400">{item.desc}</p><button disabled className="mt-5 flex w-full cursor-not-allowed items-center justify-center gap-2 rounded-xl border border-slate-200 py-2.5 text-xs font-bold text-slate-400"><Upload size={14} /> Sin endpoint</button></div>)}</div><div className="card-pad mt-6"><ChartHeader title="Reportes recientes" subtitle="Documentos generados durante los últimos 30 días" /><p className="text-sm font-medium text-slate-400">No hay información disponible.</p></div>{state.loading && <div className="mt-6"><DashboardLoading /></div>}{!state.loading && state.error && <div className="mt-6"><DashboardError message={state.error} /></div>}{!state.loading && !state.error && <div className="mt-6 grid gap-6 xl:grid-cols-3"><OperationalTable title="Recursos" subtitle="Recursos asociados a KR" items={profile?.backendRole === 'LEADER' ? [] : state.resources} columns={[['name', 'Recurso'], ['resource_type', 'Tipo'], ['status', 'Estado']]} /><OperationalTable title="Brechas" subtitle="Brechas abiertas y priorizadas" items={profile?.backendRole === 'LEADER' ? [] : state.gaps} columns={[['title', 'Brecha'], ['priority', 'Prioridad'], ['status', 'Estado']]} /><OperationalTable title="Acciones Estratégicas" subtitle="Planes de acción y avances" items={visibleActions} columns={[['title', 'Acción'], ['priority', 'Prioridad'], ['status', 'Estado']]} /></div>}</>
}

function OperationalTable({ title, subtitle, items, columns }) {
  return <div className="card overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">{title}</h3><p className="section-kicker mt-1">{subtitle}</p></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[420px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr>{columns.map(([, label]) => <th key={label} className="p-3">{label}</th>)}</tr></thead><tbody className="divide-y divide-slate-100">{items.length ? items.slice(0, 8).map(item => <tr key={item.id} className="hover:bg-slate-50">{columns.map(([key]) => <td key={key} className="p-3 text-xs font-semibold text-slate-500">{item[key] ?? 'Sin dato'}</td>)}</tr>) : <tr><td colSpan={columns.length} className="p-8 text-center text-sm font-medium text-slate-400">No hay información disponible.</td></tr>}</tbody></table></div></div>
}

function LeaderDashboard({ profile }) {
  const location = useLocation()
  const isQuality = profile?.backendRole === 'QUALITY'
  const isLeader = profile?.backendRole === 'LEADER'
  const [state, setState] = useState({ loading: true, error: '', indicators: [], leaders: [], alerts: [], pendingFollowups: [], recentFollowups: [] })

  useEffect(() => {
    let active = true

    async function loadLeaderSummary() {
      try {
        const [indicatorRows, catalogs, keyResults, pendingFollowups, dashboardData] = await Promise.all([
          getIndicators(),
          getCatalogs(),
          getKeyResults(),
          getPendingFollowups(),
          getDashboardData(),
        ])
        if (!active) return
        const histories = {}
        await Promise.all(indicatorRows.map(async indicator => {
          try {
            histories[indicator.id] = await getFollowupHistory(indicator.id)
          } catch {
            histories[indicator.id] = []
          }
        }))
        if (!active) return
        const summary = buildLeaderSummary(indicatorRows, catalogs, keyResults, pendingFollowups, dashboardData, histories)
        setState({ loading: false, error: '', ...summary })
      } catch (requestError) {
        if (active) setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar el resumen por líder.' }))
      }
    }

    loadLeaderSummary()
    return () => { active = false }
  }, [])

  const leaders = state.leaders
  const profileLeader = leaders.find(item => String(item.id) === String(profile?.id)) || leaders.find(item => sameName(item.name, profile?.name))
  const initialLeader = isLeader ? profileLeader?.name : leaders.find(item => item.name === location.state?.leader)?.name || leaders[0]?.name
  const [selectedLeader, setSelectedLeader] = useState(initialLeader)
  const [selectedType, setSelectedType] = useState('Todos')
  const [selectedArea, setSelectedArea] = useState('Todas las áreas')

  useEffect(() => {
    if (!leaders.length) return
    if (isLeader) {
      if (selectedLeader !== initialLeader) setSelectedLeader(initialLeader)
      return
    }
    if (!selectedLeader || !leaders.some(item => item.name === selectedLeader)) {
      setSelectedLeader(initialLeader)
    }
  }, [initialLeader, isLeader, leaders, selectedLeader])

  if (state.loading) return <DashboardLoading />
  if (state.error) return <DashboardError message={state.error} />

  const leader = leaders.find(item => item.name === selectedLeader) || leaders[0]
  const typeOptions = [{ value: 'Todos', label: 'Todos' }, { value: 'Estratégico', label: 'Estratégicos' }, { value: 'Específico', label: 'Específicos' }]
  const areaOptions = ['Todas las áreas', ...Array.from(new Set(state.indicators.map(item => item.area).filter(Boolean)))]
  const leaderIndicators = state.indicators.filter(item =>
    item.owner === selectedLeader
    && (selectedType === 'Todos' || item.objectiveType === selectedType)
    && (selectedArea === 'Todas las áreas' || item.area === selectedArea)
  )
  const selectedIndicatorNames = new Set(leaderIndicators.map(item => item.name))
  const leaderPendingFollowups = state.pendingFollowups.filter(item => item.leader_name === selectedLeader && selectedIndicatorNames.has(item.indicator_name))
  const leaderRecentFollowups = state.recentFollowups.filter(item => item.leader_name === selectedLeader && selectedIndicatorNames.has(item.indicator_name))
  const compliance = averageProgress(leaderIndicators)
  const pending = leaderPendingFollowups.length
  const overdue = leaderPendingFollowups.filter(item => Number(item.days_overdue || 0) > 0).length
  const risk = leaderIndicators.filter(item => item.measurement && (item.measurementStatus === 'En riesgo' || item.progress < 80)).length
  const overachieved = leaderIndicators.filter(item => item.isOverachieved).length
  const performanceData = evolutionData.map((point, index) => ({ ...point, value: Math.max(0, Math.min(100, compliance - (evolutionData.length - index - 1) * 3)) }))
  const firstName = selectedLeader?.split(' ')[0] || 'Líder'

  return <>
    <PageIntro eyebrow={isLeader ? 'Mi Dashboard' : isQuality ? 'Resumen por Líder' : 'Vista por Líder'} title={`Hola, ${firstName}`} />
    {!isLeader && <div className="card-pad mb-6 grid gap-3 lg:grid-cols-3">
      <label><span className="label">Tipo de indicador</span><select value={selectedType} onChange={event => setSelectedType(event.target.value)} className="field !py-3">{typeOptions.map(item => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
      <label><span className="label">Líder</span><select value={selectedLeader || ''} onChange={event => setSelectedLeader(event.target.value)} className="field !py-3">{leaders.map(item => <option key={item.name} value={item.name}>{item.name} - {item.area}</option>)}</select></label>
      <label><span className="label">Área</span><select value={selectedArea} onChange={event => setSelectedArea(event.target.value)} className="field !py-3">{areaOptions.map(item => <option key={item}>{item}</option>)}</select></label>
    </div>}
    <div className="card-pad mb-6 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
      <div><p className="label">Líder seleccionado</p><h3 className="text-xl font-bold text-slate-900">{selectedLeader || 'Sin líder disponible'}</h3><p className="mt-1 text-sm font-medium text-slate-400">{leader?.area || 'Sin área'}</p></div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5"><Summary label="Área" value={leader?.area || 'Sin área'} /><Summary label="Indicadores" value={leaderIndicators.length} /><Summary label="Cumplimiento" value={`${compliance}%`} /><Summary label="Sobrecumplidos" value={overachieved} /><Summary label="Vencidos" value={overdue} /></div>
    </div>
    <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-5"><MetricCard label="Indicadores asignados" value={leaderIndicators.length} icon={Target} tone="navy" /><MetricCard label="Cumplimiento promedio" value={`${compliance}%`} icon={CircleGauge} tone="green" /><MetricCard label="Sobrecumplidos" value={overachieved} icon={Sparkles} tone="amber" /><MetricCard label="Pendientes" value={pending} icon={Clock3} tone="amber" /><MetricCard label="En riesgo" value={risk} icon={ShieldAlert} tone="red" /></div>
    <div className="card-pad mb-6"><ChartHeader title="Desempeño del líder" subtitle={`Evolución de cumplimiento - ${leader?.area || 'Sin área'}`} /><div className="h-[300px]"><ResponsiveContainer><AreaChart data={performanceData}><defs><linearGradient id="personal" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#818E53" stopOpacity={0.22}/><stop offset="95%" stopColor="#818E53" stopOpacity={0}/></linearGradient></defs><CartesianGrid vertical={false} stroke="#EEF0E8" /><XAxis dataKey="month" axisLine={false} tickLine={false} /><YAxis axisLine={false} tickLine={false} /><Tooltip /><Area dataKey="value" stroke="#818E53" strokeWidth={3} fill="url(#personal)" /></AreaChart></ResponsiveContainer></div></div>
    <IndicatorTable title={`Indicadores de ${leader?.area || 'Sin área'}`} items={leaderIndicators} />
    <LeaderRecentFollowups rows={leaderRecentFollowups} />
  </>
}

function buildLeaderSummary(indicatorRows, catalogs, keyResults, pendingFollowups, dashboardData, histories = {}) {
  const leadersById = new Map()
  const users = catalogs?.users || []
  const areas = catalogs?.areas || []
  const riskItems = dashboardData?.indicatorsAtRisk || []
  const leaderStats = dashboardData?.leaders || []

  users.filter(user => user.role === 'LEADER').forEach(user => {
    const area = areas.find(item => item.id === user.area_id)
    leadersById.set(user.id, { id: user.id, name: user.name, area: area?.name || 'Sin área' })
  })

  indicatorRows.forEach(indicator => {
    if (!leadersById.has(indicator.assigned_user_id)) {
      const user = users.find(item => item.id === indicator.assigned_user_id)
      const area = areas.find(item => item.id === user?.area_id)
      leadersById.set(indicator.assigned_user_id, { id: indicator.assigned_user_id, name: user?.name || `Usuario #${indicator.assigned_user_id}`, area: area?.name || 'Sin área' })
    }
  })

  const mappedIndicators = indicatorRows.map(indicator => {
    const base = mapIndicatorForBank(indicator, catalogs, keyResults, histories[indicator.id] || [])
    const pending = pendingFollowups.find(item => sameName(item.indicator_name, indicator.name) && sameName(item.leader_name, base.owner))
    const risk = riskItems.find(item => sameName(item.indicator_name, indicator.name) && sameName(item.leader_name, base.owner))
    const hasRiskMeasurement = risk?.average_compliance !== null && risk?.average_compliance !== undefined
    const progress = base.measurement ? base.progress : hasRiskMeasurement ? normalizePercent(risk.average_compliance) : null

    return {
      ...base,
      measurement: base.measurement || (hasRiskMeasurement ? risk : null),
      progress,
      due: pending?.due_date ? formatDashboardDate(pending.due_date) : formatDashboardDate(indicator.end_date),
      lastFollowup: base.measurement ? base.lastUpdate : hasRiskMeasurement ? 'Última medición disponible' : null,
      pendingFollowup: pending || null,
    }
  })

  const leaders = Array.from(leadersById.values())
    .filter(leader => mappedIndicators.some(indicator => indicator.owner === leader.name) || leaderStats.some(item => sameName(item.leader_name, leader.name)))
    .sort((left, right) => left.name.localeCompare(right.name))

  const alertsForRisk = riskItems.map(item => ({
    title: item.indicator_name,
    owner: item.leader_name,
    type: item.overdue_followups ? 'Seguimiento vencido' : 'Indicador en riesgo',
    priority: item.overdue_followups ? 'Alta' : 'Media',
    date: 'Sin fecha histórica',
    tone: item.overdue_followups ? 'red' : 'amber',
  }))

  const alertsForPending = pendingFollowups.map(item => ({
    title: item.indicator_name,
    owner: item.leader_name,
    type: item.days_overdue > 0 ? 'Seguimiento vencido' : 'Seguimiento pendiente',
    priority: item.days_overdue > 0 ? 'Alta' : 'Media',
    date: formatDashboardDate(item.due_date),
    tone: item.days_overdue > 0 ? 'red' : 'blue',
  }))

  return {
    indicators: mappedIndicators,
    leaders,
    alerts: [...alertsForRisk, ...alertsForPending],
    pendingFollowups,
    recentFollowups: Object.entries(histories).flatMap(([indicatorId, rows]) => rows.map(item => ({ ...item, indicator_id: Number(indicatorId) }))).sort((left, right) => new Date(right.submitted_at || 0) - new Date(left.submitted_at || 0)).map(item => {
      const indicator = indicatorRows.find(row => String(row.id) === String(item.indicator_id))
      const owner = mappedIndicators.find(row => row.id === item.indicator_id)?.owner
      return { ...item, indicator_name: indicator?.name || item.indicator_name || `Indicador #${item.indicator_id}`, leader_name: owner || 'Sin líder' }
    }),
  }
}

function LeaderRecentFollowups({ rows }) {
  const navigate = useNavigate()
  return <div className="card mt-6 overflow-hidden"><div className="border-b border-slate-100 p-5"><h3 className="section-title">Seguimientos recientes</h3></div><div className="thin-scrollbar overflow-x-auto"><table className="w-full min-w-[780px] text-left"><thead className="bg-slate-50/70 text-[10px] uppercase tracking-wider text-slate-400"><tr><th className="p-4">Periodo</th><th className="p-4">Indicador</th><th className="p-4">Resultado</th><th className="p-4">Fecha de registro</th><th className="p-4">Evidencia</th></tr></thead><tbody className="divide-y divide-slate-100">{rows.length ? rows.slice(0, 8).map(item => <tr key={`${item.indicator_id}-${item.followup_id}-${item.submitted_at}`} onClick={() => navigate(`/indicadores/${item.indicator_id}`)} className="cursor-pointer hover:bg-slate-50"><td className="p-4 text-xs font-bold text-slate-600">{item.period_name || 'Sin periodo'}</td><td className="p-4 text-sm font-bold text-slate-700">{item.indicator_name}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.result ?? 'Sin dato'}</td><td className="p-4 text-xs font-semibold text-slate-500">{formatDashboardDate(item.submitted_at)}</td><td className="p-4 text-xs font-semibold text-slate-500">{item.evidence?.file_name || 'Sin evidencia'}</td></tr>) : <tr><td colSpan="5" className="p-8 text-center text-sm font-medium text-slate-400">No existen seguimientos registrados para este líder.</td></tr>}</tbody></table></div></div>
}

const operationalServices = {
  resources: { create: createResource, update: updateResource, remove: deleteResource },
  gaps: { create: createResourceGap, update: updateResourceGap, remove: deleteResourceGap },
  actions: { create: createStrategicAction, update: updateStrategicAction, remove: deleteStrategicAction },
}

function OperationsAdministration({ initialModule }) {
  const [state, setState] = useState({ loading: true, error: '', success: '', data: null })

  async function loadData(success = '') {
    setState(current => ({ ...current, loading: true, error: '', success: '' }))
    try {
      const [resources, gaps, actions, keyResults, catalogs] = await Promise.all([
        getResources(), getResourceGaps(), getStrategicActions(), getKeyResults(), getCatalogs(),
      ])
      setState({ loading: false, error: '', success, data: { resources, gaps, actions, keyResults, catalogs } })
    } catch (requestError) {
      setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar la gestión operativa.' }))
    }
  }

  useEffect(() => { loadData() }, [])

  async function mutate(action, module, id, payload) {
    try {
      if (action === 'create') await operationalServices[module].create(payload)
      if (action === 'update') await operationalServices[module].update(id, payload)
      if (action === 'delete') await operationalServices[module].remove(id)
      await loadData('Registro guardado correctamente.')
    } catch (requestError) {
      setState(current => ({ ...current, error: requestError.message || 'No fue posible guardar el registro.', success: '' }))
      throw requestError
    }
  }

  const modules = buildOperationalModules(state.data)
  const module = modules.find(item => item.key === initialModule)
  return <>
    <PageIntro eyebrow="Gestión Operativa" title={module?.label || 'Gestión Operativa'} description="Administra recursos, brechas y acciones asociados a la ejecución estratégica." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && state.success && <div className="mb-5 rounded-xl border border-green-100 bg-green-50 px-4 py-3 text-sm font-semibold text-green-700">{state.success}</div>}
    {!state.loading && !state.error && module && <ConfigurationModule module={module} canEdit onCreate={(key, payload) => mutate('create', key, null, payload)} onUpdate={(key, id, payload) => mutate('update', key, id, payload)} onDelete={(key, id) => mutate('delete', key, id)} />}
  </>
}

function buildOperationalModules(data) {
  const resources = data?.resources || []
  const gaps = data?.gaps || []
  const actions = data?.actions || []
  const keyResults = data?.keyResults || []
  const users = data?.catalogs?.users || []
  const option = (items, labelKey = 'name') => items.map(item => ({ value: item.id, label: item[labelKey] || item.name || item.title || `#${item.id}` }))
  const keyResultOptions = option(keyResults, 'title')
  const resourceOptions = option(resources)
  const gapOptions = option(gaps, 'title')
  const userOptions = option(users)
  return [
    createModule('resources', 'Recursos', 'recurso', 'Recursos vinculados a resultados clave.', resources, { key_result_id: '', responsible_user_id: '', name: '', description: '', resource_type: '', status: 'ACTIVE' }, [
      { name: 'key_result_id', label: 'KR', type: 'select', numeric: true, required: true, options: keyResultOptions },
      { name: 'responsible_user_id', label: 'Responsable', type: 'select', numeric: true, options: userOptions },
      { name: 'name', label: 'Nombre', required: true },
      { name: 'resource_type', label: 'Tipo de recurso' },
      { name: 'status', label: 'Estado', type: 'select', required: true, options: enumOptions(['ACTIVE', 'INACTIVE']) },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'name', label: 'Recurso' }, { key: 'key_result_id', label: 'KR', render: item => findLabel(keyResultOptions, item.key_result_id) }, { key: 'resource_type', label: 'Tipo' }, { key: 'status', label: 'Estado' }], emptyToNull),
    createModule('gaps', 'Brechas', 'brecha', 'Brechas detectadas sobre los recursos.', gaps, { resource_id: '', title: '', description: '', impact: '', priority: 'MEDIUM', status: 'OPEN' }, [
      { name: 'resource_id', label: 'Recurso', type: 'select', numeric: true, required: true, options: resourceOptions },
      { name: 'title', label: 'Título', required: true },
      { name: 'priority', label: 'Prioridad', type: 'select', required: true, options: enumOptions(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']) },
      { name: 'status', label: 'Estado', type: 'select', required: true, options: enumOptions(['OPEN', 'IN_REVIEW', 'ACTION_REQUIRED', 'RESOLVED', 'CLOSED']) },
      { name: 'impact', label: 'Impacto', type: 'textarea', full: true },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'title', label: 'Brecha' }, { key: 'resource_id', label: 'Recurso', render: item => findLabel(resourceOptions, item.resource_id) }, { key: 'priority', label: 'Prioridad' }, { key: 'status', label: 'Estado' }], emptyToNull),
    createModule('actions', 'Acciones Estratégicas', 'acción', 'Planes de acción vinculados a KR o brechas.', actions, { title: '', description: '', origin_type: 'KEY_RESULT', key_result_id: '', resource_gap_id: '', responsible_user_id: '', start_date: '', due_date: '', status: 'PENDING', priority: 'MEDIUM', progress_percentage: 0 }, [
      { name: 'origin_type', label: 'Origen', type: 'select', required: true, options: enumOptions(['KEY_RESULT', 'GAP']) },
      { name: 'responsible_user_id', label: 'Responsable', type: 'select', numeric: true, required: true, options: userOptions },
      { name: 'key_result_id', label: 'KR', type: 'select', numeric: true, options: keyResultOptions },
      { name: 'resource_gap_id', label: 'Brecha', type: 'select', numeric: true, options: gapOptions },
      { name: 'title', label: 'Título', required: true },
      { name: 'priority', label: 'Prioridad', type: 'select', required: true, options: enumOptions(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']) },
      { name: 'status', label: 'Estado', type: 'select', required: true, options: enumOptions(['PENDING', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED', 'OVERDUE']) },
      { name: 'progress_percentage', label: 'Avance %', type: 'number', numeric: true, required: true },
      { name: 'start_date', label: 'Fecha inicio', type: 'date' },
      { name: 'due_date', label: 'Fecha límite', type: 'date' },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'title', label: 'Acción' }, { key: 'responsible_user_id', label: 'Responsable', render: item => findLabel(userOptions, item.responsible_user_id) }, { key: 'priority', label: 'Prioridad' }, { key: 'status', label: 'Estado' }, { key: 'progress_percentage', label: 'Avance' }], form => ({ ...emptyToNull(form), progress_percentage: Number(form.progress_percentage || 0) })),
  ]
}

function AuditLogPage() {
  const [state, setState] = useState({ loading: true, error: '', items: [] })
  useEffect(() => {
    let active = true
    getAuditLogs()
      .then(items => active && setState({ loading: false, error: '', items }))
      .catch(error => active && setState({ loading: false, error: error.message || 'No fue posible cargar la auditoría.', items: [] }))
    return () => { active = false }
  }, [])
  return <>
    <PageIntro eyebrow="Control" title="Auditoría" description="Consulta la trazabilidad de cambios registrados por la plataforma." />
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && <OperationalTable title="Registro de auditoría" subtitle={`${state.items.length} eventos registrados`} items={state.items} columns={[["created_at", "Fecha"], ["table_name", "Entidad"], ["record_id", "Registro"], ["action", "Acción"], ["changed_by_id", "Usuario"], ["description", "Descripción"]]} />}
  </>
}

function Administration({ profile, initialModule = 'periods', title = 'Administración' }) {
  const canEdit = profile?.backendRole === 'QUALITY'
  const visibleModuleKeys = profile?.backendRole === 'QUALITY'
    ? initialModule === 'periodicities' ? ['periodicities'] : ['areas', 'users']
    : profile?.backendRole === 'MANAGEMENT' ? ['areas', 'users', 'objectives'] : null
  const [activeModule, setActiveModule] = useState(initialModule)
  const [state, setState] = useState({ loading: true, error: '', success: '', data: null })

  async function loadConfiguration(success = '') {
    setState(current => ({ ...current, loading: true, error: '', success: '' }))

    try {
      const [catalogs, periods, perspectives, objectives, keyResults, indicatorRows, variableRows] = await Promise.all([
        getCatalogs(),
        getStrategicPeriods(),
        getStrategicPerspectives(),
        getObjectives(),
        getKeyResults(),
        getIndicators(),
        getIndicatorVariables(),
      ])

      setState({ loading: false, error: '', success, data: { catalogs, periods, perspectives, objectives, keyResults, indicators: indicatorRows, variables: variableRows } })
    } catch (requestError) {
      setState(current => ({ ...current, loading: false, error: requestError.message || 'No fue posible cargar la configuración.', success: '' }))
    }
  }

  useEffect(() => {
    loadConfiguration()
  }, [])

  useEffect(() => {
    setActiveModule(initialModule)
  }, [initialModule])

  async function handleCreate(module, payload) {
    const service = configurationServices[module]
    await service.create(payload)
    await loadConfiguration('Registro creado correctamente.')
  }

  async function handleUpdate(module, id, payload) {
    const service = configurationServices[module]
    if (module === 'users' && !payload.password) delete payload.password
    await service.update(id, payload)
    await loadConfiguration('Registro actualizado correctamente.')
  }

  async function handleDelete(module, id) {
    const service = configurationServices[module]
    await service.remove(id)
    await loadConfiguration('Registro eliminado correctamente.')
  }

  const modules = buildConfigurationModules(state.data).filter(item => !visibleModuleKeys || visibleModuleKeys.includes(item.key))
  const module = modules.find(item => item.key === activeModule) || modules[0]

  return <>
    <PageIntro eyebrow={profile?.backendRole === 'QUALITY' ? 'Configuración' : 'Gobierno BSC'} title={title} description={profile?.backendRole === 'QUALITY' ? 'Administra los parámetros generales utilizados por la plataforma de gestión estratégica.' : 'Gestiona parámetros generales, responsables y configuración operativa de la plataforma.'} />
    {profile?.backendRole !== 'QUALITY' && <div className="mb-6 grid gap-5 md:grid-cols-2"><div className="card-pad"><Users className="mb-4 text-gen" size={22} /><h3 className="section-title">Usuarios y roles</h3><p className="mt-2 text-sm leading-6 text-slate-500">Administra líderes, áreas y permisos de consulta.</p></div><div className="card-pad"><Target className="mb-4 text-gen" size={22} /><h3 className="section-title">Catálogo estratégico</h3><p className="mt-2 text-sm leading-6 text-slate-500">Mantén objetivos e indicadores de consulta.</p></div></div>}
    <div className="mb-5 flex gap-2 overflow-x-auto pb-1">{modules.map(item => <button key={item.key} onClick={() => setActiveModule(item.key)} className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-xs font-bold transition ${activeModule === item.key ? 'bg-gen text-white shadow-lg shadow-gen/20' : 'border border-slate-200 bg-white text-slate-500'}`}>{item.label}</button>)}</div>
    {state.loading && <DashboardLoading />}
    {!state.loading && state.error && <DashboardError message={state.error} />}
    {!state.loading && !state.error && state.success && <div className="mb-5 rounded-xl border border-green-100 bg-green-50 px-4 py-3 text-sm font-semibold text-green-700">{state.success}</div>}
    {!state.loading && !state.error && module && <ConfigurationModule module={module} data={state.data} canEdit={canEdit} onCreate={handleCreate} onUpdate={handleUpdate} onDelete={handleDelete} />}
  </>
}

const configurationServices = {
  areas: { create: createArea, update: updateArea, remove: deleteArea },
  users: { create: createUser, update: updateUser, remove: deleteUser },
  periods: { create: createStrategicPeriod, update: updateStrategicPeriod, remove: deleteStrategicPeriod },
  perspectives: { create: createPerspective, update: updatePerspective, remove: deletePerspective },
  objectives: { create: createObjective, update: updateObjective, remove: deleteObjective },
  keyResults: { create: createKeyResult, update: updateKeyResult, remove: deleteKeyResult },
  indicators: { create: createIndicator, update: updateIndicator, remove: deleteIndicator },
  variables: { create: createIndicatorVariable, update: updateIndicatorVariable, remove: deleteIndicatorVariable },
  periodicities: { create: createPeriodicity, update: updatePeriodicity, remove: deletePeriodicity },
  indicatorTypes: { create: createIndicatorType, update: updateIndicatorType, remove: deleteIndicatorType },
}

function ConfigurationModule({ module, data, canEdit, onCreate, onUpdate, onDelete }) {
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(module.initial)
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState('')

  useEffect(() => {
    setEditing(null)
    setForm(module.initial)
    setFormError('')
  }, [module.key])

  function startEdit(item) {
    setEditing(item)
    setForm(module.toForm(item))
    setFormError('')
  }

  function cancelEdit() {
    setEditing(null)
    setForm(module.initial)
    setFormError('')
  }

  async function submit(event) {
    event.preventDefault()
    if (!canEdit) return

    const validation = validateConfigurationForm(module.fields, form, Boolean(editing))
    if (validation) {
      setFormError(validation)
      return
    }

    setSubmitting(true)
    setFormError('')

    try {
      const payload = module.toPayload(form)
      if (editing) await onUpdate(module.key, editing.id, payload)
      else await onCreate(module.key, payload)
      cancelEdit()
    } catch (requestError) {
      setFormError(requestError.message || 'No fue posible guardar el registro.')
    } finally {
      setSubmitting(false)
    }
  }

  return <div className="space-y-5">
    <div className="grid items-start gap-5 xl:grid-cols-[360px_minmax(0,1fr)]">
      {canEdit ? <form onSubmit={submit} className="card overflow-hidden">
        <div className="border-b border-slate-100 px-5 py-4">
          <h3 className="section-title">{editing ? `Editar ${module.singleLabel}` : `Nuevo ${module.singleLabel}`}</h3>
          <p className="section-kicker mt-1">Formulario compacto de administración.</p>
        </div>
        <div className="p-5">
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-1">{module.fields.map(field => <ConfigField key={field.name} field={field} value={form[field.name]} disabled={submitting} onChange={value => setForm(current => ({ ...current, [field.name]: value }))} />)}</div>
          {formError && <div className="mt-4 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">{formError}</div>}
          <div className="mt-5 flex flex-col-reverse gap-2 border-t border-slate-100 pt-4 sm:flex-row sm:justify-end xl:flex-col-reverse">
            {editing && <button type="button" onClick={cancelEdit} className="btn-ghost justify-center">Cancelar</button>}
            <button type="submit" disabled={submitting} className="btn-primary justify-center disabled:cursor-not-allowed disabled:opacity-50">{submitting ? 'Guardando...' : editing ? 'Actualizar' : `Crear ${module.singleLabel}`}</button>
          </div>
        </div>
      </form> : <div className="card-pad"><ChartHeader title={`Consulta de ${module.label}`} subtitle="Tu rol permite consultar esta información." /><p className="text-sm text-slate-400">No hay acciones de creación, edición o eliminación disponibles para este rol.</p></div>}

      <div className="card overflow-hidden">
        <div className="flex flex-col gap-2 border-b border-slate-100 px-5 py-4 sm:flex-row sm:items-center sm:justify-between"><div><h3 className="section-title">{module.label} registrados</h3><p className="section-kicker mt-1">{module.description}</p></div><span className="rounded-full bg-gen/10 px-3 py-1.5 text-[11px] font-bold text-gen">{module.items.length} registros</span></div>
        <div className="thin-scrollbar max-h-[560px] overflow-auto"><table className="w-full min-w-[720px] text-left"><thead className="sticky top-0 z-10 bg-slate-50 text-[10px] uppercase tracking-wider text-slate-400"><tr>{module.columns.map(column => <th key={column.key} className="px-4 py-3">{column.label}</th>)}{canEdit && <th className="px-4 py-3">Acciones</th>}</tr></thead><tbody className="divide-y divide-slate-100">{module.items.length ? module.items.map(item => <tr key={item.id} className="hover:bg-slate-50/80">{module.columns.map(column => <td key={column.key} className="px-4 py-3 text-xs font-semibold text-slate-500">{column.render ? column.render(item) : item[column.key] || 'Sin dato'}</td>)}{canEdit && <td className="px-4 py-3"><div className="flex gap-2"><button type="button" onClick={() => startEdit(item)} className="rounded-lg bg-gen/10 px-3 py-2 text-[11px] font-bold text-gen hover:bg-gen hover:text-white">Editar</button><button type="button" onClick={() => window.confirm('¿Eliminar este registro?') && onDelete(module.key, item.id)} className="rounded-lg bg-red-50 px-3 py-2 text-[11px] font-bold text-red-600 hover:bg-red-100">Eliminar</button></div></td>}</tr>) : <tr><td colSpan={module.columns.length + (canEdit ? 1 : 0)} className="p-8 text-center text-sm font-medium text-slate-400">No hay información disponible.</td></tr>}</tbody></table></div>
      </div>
    </div>
  </div>
}

function ConfigField({ field, value, disabled, onChange }) {
  const className = field.full ? 'md:col-span-2' : ''
  return <label className={className}><span className="label">{field.label}</span>{field.type === 'textarea'
    ? <textarea className="field min-h-20 resize-none !py-2.5" value={value || ''} disabled={disabled} onChange={event => onChange(event.target.value)} />
    : field.type === 'select'
      ? <select className="field !py-2.5" value={String(value ?? '')} disabled={disabled} onChange={event => onChange(parseSelectValue(event.target.value, field))}><option value="">Seleccione...</option>{field.options.map(option => <option key={String(option.value)} value={String(option.value)}>{option.label}</option>)}</select>
      : <input className="field !py-2.5" type={field.type || 'text'} value={value ?? ''} disabled={disabled} onChange={event => onChange(field.numeric ? parseNumericInput(event.target.value) : event.target.value)} />}</label>
}

function parseNumericInput(value) {
  return value === '' ? '' : Number(value)
}

function parseSelectValue(value, field) {
  if (value === '') return ''
  if (field.numeric) return Number(value)
  if (value === 'true') return true
  if (value === 'false') return false
  return value
}

function validateConfigurationForm(fields, form, editing = false) {
  const missing = fields.find(field => (field.required || (field.requiredOnCreate && !editing)) && (form[field.name] === '' || form[field.name] === null || form[field.name] === undefined))
  return missing ? `El campo ${missing.label} es obligatorio.` : ''
}

function buildConfigurationModules(data) {
  const catalogs = data?.catalogs || { areas: [], users: [], indicatorTypes: [], variableTypes: [], periodicities: [] }
  const periods = data?.periods || []
  const perspectives = data?.perspectives || []
  const objectives = data?.objectives || []
  const keyResults = data?.keyResults || []
  const indicatorRows = data?.indicators || []
  const variables = data?.variables || []
  const option = (items, labelKey = 'name') => items.map(item => ({ value: item.id, label: item[labelKey] || item.name || item.title || `#${item.id}` }))
  const objectiveOptions = option(objectives, 'title')
  const keyResultOptions = option(keyResults, 'title')
  const userOptions = option(catalogs.users)
  const indicatorTypeOptions = option(catalogs.indicatorTypes)
  const periodicityOptions = option(catalogs.periodicities)
  const variableTypeOptions = option(catalogs.variableTypes)
  const indicatorOptions = option(indicatorRows)

  return [
    createModule('areas', 'Áreas', 'área', 'Áreas responsables de la ejecución estratégica.', catalogs.areas, { name: '' }, [
      { name: 'name', label: 'Nombre', required: true },
    ], [{ key: 'name', label: 'Área' }, { key: 'users_count', label: 'Usuarios', render: item => catalogs.users.filter(user => String(user.area_id) === String(item.id)).length }, { key: 'created_at', label: 'Creación', render: item => formatDashboardDate(item.created_at) }], form => ({ name: form.name, description: null, is_active: true })),
    createModule('users', 'Usuarios / Líderes', 'usuario', 'Usuarios, líderes y roles de acceso.', catalogs.users, { area_id: '', name: '', email: '', password: '', role: 'LEADER', is_active: true }, [
      { name: 'area_id', label: 'Área', type: 'select', numeric: true, options: option(catalogs.areas) },
      { name: 'role', label: 'Rol', type: 'select', required: true, options: enumOptions(['QUALITY', 'LEADER', 'MANAGEMENT']) },
      { name: 'name', label: 'Nombre', required: true },
      { name: 'email', label: 'Correo', type: 'email', required: true },
      { name: 'password', label: 'Contraseña (solo creación o cambio)', type: 'password', requiredOnCreate: true },
      { name: 'is_active', label: 'Estado', type: 'select', required: true, options: [{ value: true, label: 'Activo' }, { value: false, label: 'Inactivo' }] },
    ], [{ key: 'name', label: 'Usuario' }, { key: 'email', label: 'Correo' }, { key: 'role', label: 'Rol' }, { key: 'area_id', label: 'Área', render: item => findLabel(option(catalogs.areas), item.area_id) }, { key: 'is_active', label: 'Estado', render: item => item.is_active === false ? 'Inactivo' : 'Activo' }], form => ({ ...emptyToNull(form), area_id: form.area_id || null })),
    createModule('periods', 'Periodos Estratégicos', 'periodo', 'Listar, crear, editar y eliminar periodos.', periods, { name: '', year: new Date().getFullYear(), start_date: '', end_date: '', status: 'DRAFT' }, [
      { name: 'name', label: 'Nombre', required: true },
      { name: 'year', label: 'Año', type: 'number', numeric: true, required: true },
      { name: 'start_date', label: 'Fecha inicio', type: 'date', required: true },
      { name: 'end_date', label: 'Fecha fin', type: 'date', required: true },
      { name: 'status', label: 'Estado', type: 'select', required: true, options: enumOptions(['DRAFT', 'ACTIVE', 'CLOSED']) },
    ], [{ key: 'name', label: 'Nombre' }, { key: 'year', label: 'Año' }, { key: 'start_date', label: 'Inicio' }, { key: 'end_date', label: 'Fin' }, { key: 'status', label: 'Estado' }]),
    createModule('objectives', 'Objetivos', 'objetivo', 'Objetivos funcionales del BSC.', objectives, { title: '' }, [
      { name: 'title', label: 'Nombre del objetivo', required: true },
    ], [{ key: 'title', label: 'Objetivo' }], form => ({ perspective_id: perspectives[0]?.id || null, title: form.title, description: null })),
    createModule('keyResults', 'KR', 'KR', 'Resultados clave asociados a objetivos.', keyResults, { objective_id: '', title: '', description: '', target_date: '' }, [
      { name: 'objective_id', label: 'Objetivo', type: 'select', numeric: true, required: true, options: objectiveOptions },
      { name: 'title', label: 'Título', required: true },
      { name: 'target_date', label: 'Fecha objetivo', type: 'date' },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'title', label: 'KR' }, { key: 'objective_id', label: 'Objetivo', render: item => findLabel(objectiveOptions, item.objective_id) }, { key: 'target_date', label: 'Fecha objetivo' }], emptyToNull),
    createModule('indicators', 'Indicadores', 'indicador', 'Configuración operativa de indicadores.', indicatorRows, { key_result_id: '', assigned_user_id: '', name: '', description: '', formula_expression: '', target_value: '', indicator_type_id: '', periodicity_id: '', start_date: '', end_date: '', target_direction: 'GREATER_IS_BETTER', is_active: true, allow_multiple_submissions: true }, [
      { name: 'key_result_id', label: 'KR', type: 'select', numeric: true, required: true, options: keyResultOptions },
      { name: 'assigned_user_id', label: 'Responsable', type: 'select', numeric: true, required: true, options: userOptions },
      { name: 'name', label: 'Nombre', required: true },
      { name: 'target_value', label: 'Meta', type: 'number' },
      { name: 'indicator_type_id', label: 'Tipo de indicador', type: 'select', numeric: true, required: true, options: indicatorTypeOptions },
      { name: 'periodicity_id', label: 'Periodicidad', type: 'select', numeric: true, required: true, options: periodicityOptions },
      { name: 'start_date', label: 'Fecha inicio', type: 'date' },
      { name: 'end_date', label: 'Fecha fin', type: 'date' },
      { name: 'formula_expression', label: 'Fórmula', type: 'textarea', full: true, required: true },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'name', label: 'Indicador' }, { key: 'assigned_user_id', label: 'Responsable', render: item => findLabel(userOptions, item.assigned_user_id) }, { key: 'indicator_type_id', label: 'Tipo', render: item => findLabel(indicatorTypeOptions, item.indicator_type_id) }, { key: 'periodicity_id', label: 'Periodicidad', render: item => findLabel(periodicityOptions, item.periodicity_id) }], form => ({ ...emptyToNull(form), target_value: form.target_value === '' ? null : Number(form.target_value), is_active: true, allow_multiple_submissions: true })),
    createModule('variables', 'Variables de Indicador', 'variable', 'Variables utilizadas en fórmulas de indicadores.', variables, { indicator_id: '', code: '', name: '', description: '', variable_type_id: '', default_value: '', is_required: true }, [
      { name: 'indicator_id', label: 'Indicador', type: 'select', numeric: true, required: true, options: indicatorOptions },
      { name: 'variable_type_id', label: 'Tipo', type: 'select', numeric: true, required: true, options: variableTypeOptions },
      { name: 'code', label: 'Código', required: true },
      { name: 'name', label: 'Nombre', required: true },
      { name: 'default_value', label: 'Valor por defecto' },
      { name: 'is_required', label: 'Obligatoria', type: 'select', required: true, options: [{ value: true, label: 'Sí' }, { value: false, label: 'No' }] },
      { name: 'description', label: 'Descripción', type: 'textarea', full: true },
    ], [{ key: 'code', label: 'Código' }, { key: 'name', label: 'Variable' }, { key: 'indicator_id', label: 'Indicador', render: item => findLabel(indicatorOptions, item.indicator_id) }, { key: 'variable_type_id', label: 'Tipo', render: item => findLabel(variableTypeOptions, item.variable_type_id) }], emptyToNull),
    createModule('periodicities', 'Periodicidades', 'periodicidad', 'Frecuencias disponibles para seguimiento.', catalogs.periodicities, { name: '', days_interval: '' }, [
      { name: 'name', label: 'Nombre', required: true },
      { name: 'days_interval', label: 'Intervalo en días', type: 'number', numeric: true, required: true },
    ], [{ key: 'name', label: 'Periodicidad' }, { key: 'days_interval', label: 'Días' }]),
    createModule('indicatorTypes', 'Tipos de Indicador', 'tipo de indicador', 'Clasificación funcional de indicadores.', catalogs.indicatorTypes, { name: '' }, [
      { name: 'name', label: 'Nombre', required: true },
    ], [{ key: 'name', label: 'Tipo' }]),
  ]
}

function createModule(key, label, singleLabel, description, items, initial, fields, columns, toPayload = value => value) {
  return {
    key,
    label,
    singleLabel,
    description,
    items,
    initial,
    fields,
    columns,
    toForm: item => pickFields(item, initial),
    toPayload,
  }
}

function enumOptions(items) {
  return items.map(item => ({ value: item, label: item }))
}

function pickFields(item, initial) {
  return Object.keys(initial).reduce((acc, field) => ({ ...acc, [field]: item[field] ?? initial[field] ?? '' }), {})
}

function emptyToNull(form) {
  return Object.fromEntries(Object.entries(form).map(([key, value]) => [key, value === '' ? null : value]))
}

function findLabel(options, value) {
  return options.find(option => String(option.value) === String(value))?.label || 'Sin dato'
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
  const [credentials, setCredentials] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const platformHighlights = [
    { title: 'Indicadores', icon: BarChart3 },
    { title: 'Seguimiento', icon: Activity },
    { title: 'Cumplimiento', icon: Target },
    { title: 'Riesgos', icon: ShieldAlert },
    { title: 'Reportes', icon: FileBarChart },
  ]

  async function submit(event) {
    event.preventDefault()
    setError('')
    setIsSubmitting(true)

    try {
      await onLogin(credentials)
    } catch (requestError) {
      setError(requestError.message || 'No fue posible iniciar sesion')
    } finally {
      setIsSubmitting(false)
    }
  }

  return <main className="w-full max-w-full min-h-screen overflow-x-hidden bg-[#F6F7F3] min-[1100px]:grid min-[1100px]:grid-cols-[60%_40%]">
    <section className="relative isolate flex w-full max-w-full overflow-hidden bg-gen px-6 pb-7 pt-8 text-center text-white sm:px-10 sm:pb-9 sm:pt-10 min-[1100px]:min-h-screen min-[1100px]:px-14 min-[1100px]:py-10 min-[1100px]:text-left">
      <img src={IsotipoGenBlanco} alt="" aria-hidden="true" draggable="false" className="login-brand-watermark pointer-events-none absolute z-0 hidden aspect-square select-none object-contain opacity-[0.045] min-[1100px]:block" />
      <div className="relative z-10 mx-auto flex w-full max-w-3xl flex-col items-center min-[1100px]:mx-0 min-[1100px]:items-start min-[1100px]:justify-between">
        <img src={LogoGenBlanco} alt="GEN" className="h-9 w-fit sm:h-10" />
        <div className="mt-6 min-[1100px]:mt-0">
          <p className="text-[12px] font-bold uppercase tracking-[0.22em] text-white/65 min-[1100px]:text-[13px]">Gestión Estratégica</p>
          <h1 className="mt-3 max-w-2xl text-2xl font-black tracking-tight sm:text-[30px] min-[1100px]:mt-4 min-[1100px]:text-4xl">Balanced Scorecard</h1>
          <p className="mt-6 hidden max-w-2xl text-base leading-7 text-white/72 min-[1100px]:block">Centralice la gestion de indicadores, seguimiento y cumplimiento estrategico de toda la organizacion.</p>
          <div className="mt-10 hidden max-w-[760px] grid-cols-5 gap-3 min-[1100px]:grid">
            {platformHighlights.map(item => <div key={item.title} className="group flex min-h-[104px] flex-col items-center justify-center rounded-2xl border border-white/[0.12] bg-white/[0.075] p-3.5 text-center shadow-[0_12px_28px_rgba(31,41,55,0.05)] backdrop-blur-md transition duration-200 hover:-translate-y-[3px] hover:bg-white/[0.09] hover:shadow-[0_18px_38px_rgba(31,41,55,0.09)]">
              <div className="mb-3 grid h-[38px] w-[38px] place-items-center rounded-full bg-white/[0.15] text-white shadow-[inset_0_0_0_1px_rgba(255,255,255,0.08)]">
                <item.icon size={18} strokeWidth={2.1} />
              </div>
              <p className="w-full text-[15px] font-semibold leading-tight text-white/90">{item.title}</p>
            </div>)}
          </div>
        </div>
      </div>
    </section>
    <section className="flex w-full max-w-full min-w-0 items-start justify-start overflow-x-hidden px-4 py-6 sm:justify-center sm:px-8 sm:py-8 min-[1100px]:items-center min-[1100px]:py-10">
      <form onSubmit={submit} className="login-form-card relative min-w-0 overflow-hidden rounded-[20px] border border-slate-200/80 bg-white p-6 shadow-[0_18px_55px_rgba(31,41,55,0.12)] sm:p-7 min-[1100px]:p-8">
        <div className="relative">
          <p className="text-[11px] font-bold uppercase tracking-[0.18em] text-gen">Acceso seguro</p>
          <h2 className="mt-2 text-2xl font-black text-slate-900">Ingresar al sistema</h2>
        </div>
        <div className="relative mt-6 space-y-4">
          <label><span className="label">Correo</span><input type="email" value={credentials.email} onChange={event => setCredentials({ ...credentials, email: event.target.value })} className="field !py-3.5" placeholder="usuario@gen.com" autoComplete="email" required /></label>
          <label><span className="label">Contraseña</span><input type="password" value={credentials.password} onChange={event => setCredentials({ ...credentials, password: event.target.value })} className="field !py-3.5" placeholder="********" autoComplete="current-password" required /></label>
          {error && <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">{error}</div>}
          <button type="submit" disabled={isSubmitting} className="btn-primary w-full !bg-[#818E53] !py-3.5 hover:!bg-[#738048] disabled:cursor-not-allowed disabled:opacity-70">{isSubmitting ? 'Validando...' : 'Ingresar'}</button>
        </div>
      </form>
    </section>
  </main>
}

export default function App() {
  const [phase, setPhase] = useState('splash')
  const { authenticated, initializing, login: signIn, logout, profile } = useAuth()
  const navigate = useNavigate()
  const authenticatedHome = profile?.role === 'leader' ? '/mis-indicadores' : '/'

  useEffect(() => {
    const timer = window.setTimeout(() => setPhase('ready'), 1200)

    return () => {
      window.clearTimeout(timer)
    }
  }, [])

  async function handleLogin(credentials) {
    const nextProfile = await signIn(credentials)
    navigate(nextProfile.role === 'leader' ? '/mis-indicadores' : '/', { replace: true })
  }

  function handleLogout() {
    logout()
    navigate('/login')
  }

  if (phase === 'splash' || initializing) return <SplashScreen />

  return <Routes>
    <Route path="/login" element={authenticated ? <Navigate to={authenticatedHome} replace /> : <LoginScreen onLogin={handleLogin} />} />
    <Route path="/*" element={<ProtectedRoute><AppShell onLogout={handleLogout} profile={profile} /></ProtectedRoute>} />
  </Routes>
}
