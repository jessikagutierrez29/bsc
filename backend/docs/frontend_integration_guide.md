# Frontend Integration Guide - Plataforma BSC

Documento tecnico para integrar el frontend React con el backend FastAPI de la Plataforma BSC.

Base path: `/api/v1`

OpenAPI: `/api/v1/openapi.json`

Swagger UI: `/docs`

Notas generales:

- Los listados actuales usan `skip` y `limit` cuando el endpoint lo declara.
- Los listados devuelven arreglos directos, por ejemplo `EntityRead[]`; actualmente no devuelven `page`, `page_size` ni `total`.
- Las respuestas de CRUD suelen devolver IDs de relaciones. Para pantallas React puede ser necesario resolver nombres usando endpoints de catalogos o estructura estrategica.
- Salvo `/auth/me`, los endpoints documentados no declaran dependencia obligatoria de autenticacion en la capa HTTP actual.

## 1. Autenticacion

### Login

| Campo | Valor |
| --- | --- |
| Metodo | `POST` |
| Ruta | `/api/v1/auth/login` |
| Body | `LoginRequest` |
| Response | `TokenResponse` |
| Estado React | Listo |

Request esperado:

```json
{
  "email": "usuario@empresa.com",
  "password": "123456"
}
```

Response esperado:

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer"
}
```

Uso recomendado en React:

- Guardar `access_token`.
- Enviar `Authorization: Bearer <token>` para endpoints protegidos.

### Me

| Campo | Valor |
| --- | --- |
| Metodo | `GET` |
| Ruta | `/api/v1/auth/me` |
| Header | `Authorization: Bearer <token>` |
| Response | `CurrentUserResponse` |
| Estado React | Listo |

Response esperado:

```json
{
  "id": 1,
  "area_id": 1,
  "name": "Usuario Calidad",
  "email": "calidad@gen.com",
  "role": "QUALITY",
  "is_active": true
}
```

Roles actuales:

- `QUALITY`
- `LEADER`
- `MANAGEMENT`

## 2. Dashboard

### Endpoints disponibles

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/dashboard/summary` | Ninguno | `DashboardSummaryResponse` | Listo |
| `GET` | `/api/v1/dashboard/perspectives` | Ninguno | `PerspectiveDashboardResponse[]` | Listo |
| `GET` | `/api/v1/dashboard/leaders` | Ninguno | `LeaderDashboardResponse[]` | Listo |
| `GET` | `/api/v1/dashboard/indicators-at-risk` | Ninguno | `IndicatorAtRiskResponse[]` | Listo |
| `GET` | `/api/v1/dashboard/pending-followups` | Ninguno | `PendingFollowupResponse[]` | Listo |

### `GET /api/v1/dashboard/summary`

Response:

```json
{
  "active_strategic_periods": 1,
  "total_perspectives": 4,
  "total_objectives": 12,
  "total_key_results": 24,
  "total_indicators": 40,
  "total_followups": 120,
  "pending_followups": 20,
  "reported_followups": 80,
  "overdue_followups": 5,
  "average_compliance": 86.5
}
```

Uso React:

- Tarjetas KPI.
- Resumen ejecutivo.
- Indicadores de pendientes, reportados y vencidos.

### `GET /api/v1/dashboard/perspectives`

Response:

```json
[
  {
    "perspective_id": 1,
    "perspective_name": "Financiera",
    "total_objectives": 3,
    "total_key_results": 6,
    "total_indicators": 10,
    "average_compliance": 91.2,
    "general_status": "ALTO"
  }
]
```

Uso React:

- Grafica por perspectiva.
- Tabla de cumplimiento por perspectiva.

### `GET /api/v1/dashboard/leaders`

Response:

```json
[
  {
    "leader_id": 1,
    "leader_name": "Lider Comercial",
    "area_name": "Comercial",
    "total_assigned_indicators": 8,
    "pending_followups": 2,
    "reported_followups": 6,
    "average_compliance": 78.4
  }
]
```

Uso React:

- Ranking de lideres.
- Tabla por responsable.

### `GET /api/v1/dashboard/indicators-at-risk`

Response:

```json
[
  {
    "indicator_id": 10,
    "indicator_name": "Cumplimiento mensual",
    "leader_name": "Lider Calidad",
    "overdue_followups": 1,
    "below_target": true,
    "without_recent_reports": false,
    "average_compliance": 65.0
  }
]
```

Uso React:

- Lista de alertas visuales.
- Tabla de indicadores criticos.

### `GET /api/v1/dashboard/pending-followups`

Response:

```json
[
  {
    "followup_id": 5,
    "indicator_name": "Satisfaccion cliente",
    "leader_name": "Lider Servicio",
    "period_name": "2026-06",
    "due_date": "2026-06-30",
    "days_overdue": 0
  }
]
```

Uso React:

- Tabla de seguimientos pendientes.
- Acceso rapido a registro de seguimiento.

## 3. Catalogos

Endpoints necesarios para combos:

| Catalogo | Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- | --- |
| Areas | `GET` | `/api/v1/areas/` | `skip`, `limit` | `AreaRead[]` | Listo |
| Usuarios | `GET` | `/api/v1/users/` | `skip`, `limit` | `UserRead[]` | Listo |
| Periodicidades | `GET` | `/api/v1/periodicities/` | `skip`, `limit` | `PeriodicityRead[]` | Listo |
| Tipos de indicador | `GET` | `/api/v1/indicator-types/` | `skip`, `limit` | `IndicatorTypeRead[]` | Listo |
| Tipos de variable | `GET` | `/api/v1/variable-types/` | `skip`, `limit` | `VariableTypeRead[]` | Listo |

### Areas

Response:

```json
[
  {
    "id": 1,
    "name": "Calidad",
    "description": "Area de calidad",
    "is_active": true,
    "created_at": "2026-06-24T09:00:00",
    "updated_at": "2026-06-24T09:00:00"
  }
]
```

### Usuarios

Response:

```json
[
  {
    "id": 1,
    "area_id": 1,
    "name": "Usuario Calidad",
    "email": "calidad@gen.com",
    "role": "QUALITY",
    "is_active": true,
    "created_at": "2026-06-24T09:00:00",
    "updated_at": "2026-06-24T09:00:00"
  }
]
```

### Periodicidades

Response:

```json
[
  {
    "id": 1,
    "name": "Mensual",
    "days_interval": 30
  }
]
```

### Tipos de indicador

Response:

```json
[
  {
    "id": 1,
    "name": "Porcentaje"
  }
]
```

### Tipos de variable

Response:

```json
[
  {
    "id": 1,
    "name": "Numerica"
  }
]
```

## 4. Estructura Estrategica

Relacion funcional:

```text
StrategicPeriod
  -> Perspective
    -> Objective
      -> KeyResult
        -> Indicator
          -> IndicatorVariable
```

### Periodos

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/strategic-periods/` | `skip`, `limit` | `StrategicPeriodRead[]` | Listo |
| `GET` | `/api/v1/strategic-periods/{strategic_period_id}` | Path ID | `StrategicPeriodRead` | Listo |
| `POST` | `/api/v1/strategic-periods/` | Body | `StrategicPeriodRead` | Listo |
| `PUT` | `/api/v1/strategic-periods/{strategic_period_id}` | Path ID, body | `StrategicPeriodRead` | Listo |
| `DELETE` | `/api/v1/strategic-periods/{strategic_period_id}` | Path ID | `StrategicPeriodRead` | Listo |

Campos principales:

- `name`
- `start_date`
- `end_date`
- `status`

### Perspectivas

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/perspectives/` | `skip`, `limit` | `PerspectiveRead[]` | Listo |
| `GET` | `/api/v1/perspectives/{perspective_id}` | Path ID | `PerspectiveRead` | Listo |
| `POST` | `/api/v1/perspectives/` | Body | `PerspectiveRead` | Listo |
| `PUT` | `/api/v1/perspectives/{perspective_id}` | Path ID, body | `PerspectiveRead` | Listo |
| `DELETE` | `/api/v1/perspectives/{perspective_id}` | Path ID | `PerspectiveRead` | Listo |

Relacion:

- `Perspective.strategic_period_id -> StrategicPeriod.id`

### Objetivos

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/objectives/` | `skip`, `limit` | `ObjectiveRead[]` | Listo |
| `GET` | `/api/v1/objectives/{objective_id}` | Path ID | `ObjectiveRead` | Listo |
| `POST` | `/api/v1/objectives/` | Body | `ObjectiveRead` | Listo |
| `PUT` | `/api/v1/objectives/{objective_id}` | Path ID, body | `ObjectiveRead` | Listo |
| `DELETE` | `/api/v1/objectives/{objective_id}` | Path ID | `ObjectiveRead` | Listo |

Relacion:

- `Objective.perspective_id -> Perspective.id`

### KR

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/key-results/` | `skip`, `limit` | `KeyResultRead[]` | Listo |
| `GET` | `/api/v1/key-results/{key_result_id}` | Path ID | `KeyResultRead` | Listo |
| `POST` | `/api/v1/key-results/` | Body | `KeyResultRead` | Listo |
| `PUT` | `/api/v1/key-results/{key_result_id}` | Path ID, body | `KeyResultRead` | Listo |
| `DELETE` | `/api/v1/key-results/{key_result_id}` | Path ID | `KeyResultRead` | Listo |

Relacion:

- `KeyResult.objective_id -> Objective.id`

### Indicadores

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/indicators/` | `skip`, `limit` | `IndicatorRead[]` | Listo con IDs |
| `GET` | `/api/v1/indicators/{indicator_id}` | Path ID | `IndicatorRead` | Listo |
| `POST` | `/api/v1/indicators/` | Body | `IndicatorRead` | Listo |
| `PUT` | `/api/v1/indicators/{indicator_id}` | Path ID, body | `IndicatorRead` | Listo |
| `DELETE` | `/api/v1/indicators/{indicator_id}` | Path ID | `IndicatorRead` | Listo |

Relacion:

- `Indicator.key_result_id -> KeyResult.id`
- `Indicator.assigned_user_id -> User.id`
- `Indicator.indicator_type_id -> IndicatorType.id`
- `Indicator.periodicity_id -> Periodicity.id`

Response esperado:

```json
{
  "id": 1,
  "key_result_id": 1,
  "assigned_user_id": 1,
  "name": "Cumplimiento mensual",
  "description": "Descripcion del indicador",
  "formula_expression": "A/B*100",
  "target_value": 90,
  "indicator_type_id": 1,
  "periodicity_id": 1,
  "start_date": "2026-01-01",
  "end_date": "2026-12-31",
  "is_active": true,
  "target_direction": "GREATER_IS_BETTER",
  "allow_multiple_submissions": true,
  "created_at": "2026-06-24T09:00:00",
  "updated_at": "2026-06-24T09:00:00"
}
```

### Variables de indicador

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/indicator-variables/` | `skip`, `limit` | `IndicatorVariableRead[]` | Listo |
| `GET` | `/api/v1/indicator-variables/{indicator_variable_id}` | Path ID | `IndicatorVariableRead` | Listo |
| `POST` | `/api/v1/indicator-variables/` | Body | `IndicatorVariableRead` | Listo |
| `PUT` | `/api/v1/indicator-variables/{indicator_variable_id}` | Path ID, body | `IndicatorVariableRead` | Listo |
| `DELETE` | `/api/v1/indicator-variables/{indicator_variable_id}` | Path ID | `IndicatorVariableRead` | Listo |

Relacion:

- `IndicatorVariable.indicator_id -> Indicator.id`
- `IndicatorVariable.variable_type_id -> VariableType.id`

## 5. Seguimientos

### Consulta de seguimientos

Estado actual: **no hay endpoint CRUD/listado expuesto para consulta general de seguimientos**.

Alternativas disponibles:

| Uso React | Metodo | Ruta | Response | Estado |
| --- | --- | --- | --- | --- |
| Pendientes en dashboard | `GET` | `/api/v1/dashboard/pending-followups` | `PendingFollowupResponse[]` | Listo |
| Registro de seguimiento | `POST` | `/api/v1/followups/{followup_period_id}/submit` | `FollowupSubmitResponse` | Listo |

Existen schemas internos para:

- `IndicatorFollowupPeriodRead`
- `FollowupSubmissionRead`
- `FollowupVariableValueRead`
- `IndicatorResultRead`

Pero no estan registrados como endpoints HTTP en la API v1 actual.

### Registro de seguimiento

| Campo | Valor |
| --- | --- |
| Metodo | `POST` |
| Ruta | `/api/v1/followups/{followup_period_id}/submit` |
| Path param | `followup_period_id` |
| Query param | `submitted_by`, default `1` |
| Body | `FollowupSubmitRequest` |
| Response | `FollowupSubmitResponse` |
| Estado React | Listo con observacion |

Request:

```json
{
  "values": {
    "A": 80,
    "B": 100
  }
}
```

Response:

```json
{
  "followup_id": 1,
  "submission_id": 10,
  "version": 1,
  "result": 80
}
```

Observacion para React:

- Actualmente `submitted_by` se envia como query param.
- Cuando se aplique seguridad completa, deberia derivarse del usuario autenticado.

### Resultado calculado

El resultado calculado se retorna en `result` al registrar el seguimiento.

No hay endpoint expuesto para consultar historico de resultados calculados por indicador o periodo.

## 6. Recursos y Brechas

### Recursos

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/resources/` | `skip`, `limit` | `ResourceResponse[]` | Listo |
| `GET` | `/api/v1/resources/by-key-result/{key_result_id}` | Path ID | `ResourceResponse[]` | Listo |
| `GET` | `/api/v1/resources/{resource_id}` | Path ID | `ResourceResponse` | Listo |
| `POST` | `/api/v1/resources/` | Body | `ResourceResponse` | Listo |
| `PUT` | `/api/v1/resources/{resource_id}` | Path ID, body | `ResourceResponse` | Listo |
| `DELETE` | `/api/v1/resources/{resource_id}` | Path ID | `ResourceResponse` | Listo |

Response esperado:

```json
{
  "id": 1,
  "key_result_id": 1,
  "name": "Presupuesto comercial",
  "description": "Recurso asignado",
  "resource_type": "FINANCIERO",
  "responsible_user_id": 1,
  "status": "ACTIVE",
  "created_at": "2026-06-24T09:00:00",
  "updated_at": "2026-06-24T09:00:00"
}
```

### Brechas

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/resource-gaps/` | `skip`, `limit` | `ResourceGapResponse[]` | Listo |
| `GET` | `/api/v1/resource-gaps/by-resource/{resource_id}` | Path ID | `ResourceGapResponse[]` | Listo |
| `GET` | `/api/v1/resource-gaps/open` | Ninguno | `ResourceGapResponse[]` | Listo |
| `GET` | `/api/v1/resource-gaps/{resource_gap_id}` | Path ID | `ResourceGapResponse` | Listo |
| `POST` | `/api/v1/resource-gaps/` | Body | `ResourceGapResponse` | Listo |
| `PUT` | `/api/v1/resource-gaps/{resource_gap_id}` | Path ID, body | `ResourceGapResponse` | Listo |
| `DELETE` | `/api/v1/resource-gaps/{resource_gap_id}` | Path ID | `ResourceGapResponse` | Listo |

Response esperado:

```json
{
  "id": 1,
  "resource_id": 1,
  "title": "Falta de personal",
  "description": "Se requiere apoyo adicional",
  "impact": "Retraso en entregables",
  "priority": "HIGH",
  "status": "OPEN",
  "created_at": "2026-06-24T09:00:00",
  "updated_at": "2026-06-24T09:00:00"
}
```

## 7. Acciones Estrategicas

### Acciones

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/strategic-actions/` | `skip`, `limit` | `StrategicActionResponse[]` | Listo |
| `GET` | `/api/v1/strategic-actions/by-key-result/{key_result_id}` | Path ID | `StrategicActionResponse[]` | Listo |
| `GET` | `/api/v1/strategic-actions/by-gap/{gap_id}` | Path ID | `StrategicActionResponse[]` | Listo |
| `GET` | `/api/v1/strategic-actions/overdue` | Ninguno | `StrategicActionResponse[]` | Listo |
| `GET` | `/api/v1/strategic-actions/{action_id}` | Path ID | `StrategicActionResponse` | Listo |
| `POST` | `/api/v1/strategic-actions/` | Body | `StrategicActionResponse` | Listo |
| `PUT` | `/api/v1/strategic-actions/{action_id}` | Path ID, body | `StrategicActionResponse` | Listo |
| `DELETE` | `/api/v1/strategic-actions/{action_id}` | Path ID | `StrategicActionResponse` | Listo |

Response esperado:

```json
{
  "id": 1,
  "title": "Plan de recuperacion",
  "description": "Accion para cerrar brecha",
  "origin_type": "GAP",
  "key_result_id": null,
  "resource_gap_id": 1,
  "responsible_user_id": 1,
  "start_date": "2026-06-01",
  "due_date": "2026-06-30",
  "status": "PENDING",
  "priority": "HIGH",
  "progress_percentage": 25,
  "created_at": "2026-06-24T09:00:00",
  "updated_at": "2026-06-24T09:00:00"
}
```

### Actualizaciones de acciones

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/strategic-action-updates/by-action/{action_id}` | Path ID | `StrategicActionUpdateResponse[]` | Listo |
| `POST` | `/api/v1/strategic-action-updates/` | Body | `StrategicActionUpdateResponse` | Listo |

## 8. Alertas

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/alerts/` | `skip`, `limit` | `AlertResponse[]` | Listo |
| `GET` | `/api/v1/alerts/open` | Ninguno | `AlertResponse[]` | Listo |
| `GET` | `/api/v1/alerts/by-user/{user_id}` | Path ID | `AlertResponse[]` | Listo |
| `GET` | `/api/v1/alerts/{alert_id}` | Path ID | `AlertResponse` | Listo |
| `POST` | `/api/v1/alerts/` | Body | `AlertResponse` | Listo |
| `PUT` | `/api/v1/alerts/{alert_id}` | Path ID, body | `AlertResponse` | Listo |
| `POST` | `/api/v1/alerts/{alert_id}/resolve` | Path ID | `AlertResponse` | Listo |
| `POST` | `/api/v1/alerts/{alert_id}/dismiss` | Path ID | `AlertResponse` | Listo |
| `POST` | `/api/v1/alerts/generate` | Ninguno | `AlertResponse[]` | Listo |

Response esperado:

```json
{
  "id": 1,
  "alert_type": "FOLLOWUP_OVERDUE",
  "title": "Seguimiento vencido",
  "message": "Existe un seguimiento vencido",
  "severity": "HIGH",
  "status": "OPEN",
  "indicator_id": 1,
  "followup_period_id": 1,
  "strategic_action_id": null,
  "resource_gap_id": null,
  "assigned_user_id": 1,
  "generated_at": "2026-06-24T09:00:00",
  "resolved_at": null,
  "created_at": "2026-06-24T09:00:00",
  "updated_at": "2026-06-24T09:00:00"
}
```

## 9. Auditoria

| Metodo | Ruta | Parametros | Response | Estado React |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/audit-logs/` | `skip`, `limit` | `AuditLogResponse[]` | Listo |
| `GET` | `/api/v1/audit-logs/by-table/{table_name}` | Path table | `AuditLogResponse[]` | Listo |
| `GET` | `/api/v1/audit-logs/by-user/{user_id}` | Path ID | `AuditLogResponse[]` | Listo |
| `GET` | `/api/v1/audit-logs/by-action/{action}` | Path enum | `AuditLogResponse[]` | Listo |
| `GET` | `/api/v1/audit-logs/{audit_log_id}` | Path ID | `AuditLogResponse` | Listo |

Response esperado:

```json
{
  "id": 1,
  "table_name": "indicators",
  "record_id": 10,
  "action": "UPDATE",
  "changed_by_id": 1,
  "old_values": {
    "name": "Nombre anterior"
  },
  "new_values": {
    "name": "Nombre nuevo"
  },
  "created_at": "2026-06-24T09:00:00"
}
```

Acciones de auditoria:

- `CREATE`
- `UPDATE`
- `DELETE`
- `STATUS_CHANGE`
- `FORMULA_CHANGE`
- `TARGET_CHANGE`
- `FOLLOWUP_SUBMISSION`
- `ALERT_RESOLVED`

## 10. Matriz Frontend

| Pantalla React | Endpoint Backend | Estado |
| --- | --- | --- |
| Login | `POST /api/v1/auth/login` | Listo |
| Perfil / sesion | `GET /api/v1/auth/me` | Listo |
| Dashboard - KPI | `GET /api/v1/dashboard/summary` | Listo |
| Dashboard - perspectivas | `GET /api/v1/dashboard/perspectives` | Listo |
| Dashboard - lideres | `GET /api/v1/dashboard/leaders` | Listo |
| Dashboard - indicadores en riesgo | `GET /api/v1/dashboard/indicators-at-risk` | Listo |
| Dashboard - seguimientos pendientes | `GET /api/v1/dashboard/pending-followups` | Listo |
| Combo areas | `GET /api/v1/areas/` | Listo |
| Combo usuarios | `GET /api/v1/users/` | Listo |
| Combo periodicidades | `GET /api/v1/periodicities/` | Listo |
| Combo tipos de indicador | `GET /api/v1/indicator-types/` | Listo |
| Combo tipos de variable | `GET /api/v1/variable-types/` | Listo |
| Periodos estrategicos | `GET /api/v1/strategic-periods/` | Listo |
| Perspectivas | `GET /api/v1/perspectives/` | Listo |
| Objetivos | `GET /api/v1/objectives/` | Listo |
| Key Results | `GET /api/v1/key-results/` | Listo |
| Indicadores | `GET /api/v1/indicators/` | Listo con IDs |
| Variables de indicador | `GET /api/v1/indicator-variables/` | Listo |
| Registro de seguimiento | `POST /api/v1/followups/{followup_period_id}/submit` | Listo con observacion |
| Consulta general de seguimientos | No disponible | Requiere endpoint |
| Historico de resultados | No disponible | Requiere endpoint |
| Recursos | `GET /api/v1/resources/` | Listo |
| Recursos por KR | `GET /api/v1/resources/by-key-result/{key_result_id}` | Listo |
| Brechas | `GET /api/v1/resource-gaps/` | Listo |
| Brechas abiertas | `GET /api/v1/resource-gaps/open` | Listo |
| Acciones estrategicas | `GET /api/v1/strategic-actions/` | Listo |
| Acciones por KR | `GET /api/v1/strategic-actions/by-key-result/{key_result_id}` | Listo |
| Acciones por brecha | `GET /api/v1/strategic-actions/by-gap/{gap_id}` | Listo |
| Acciones vencidas | `GET /api/v1/strategic-actions/overdue` | Listo |
| Timeline de accion | `GET /api/v1/strategic-action-updates/by-action/{action_id}` | Listo |
| Alertas | `GET /api/v1/alerts/` | Listo |
| Alertas abiertas | `GET /api/v1/alerts/open` | Listo |
| Alertas por usuario | `GET /api/v1/alerts/by-user/{user_id}` | Listo |
| Auditoria | `GET /api/v1/audit-logs/` | Listo |
| Auditoria por tabla | `GET /api/v1/audit-logs/by-table/{table_name}` | Listo |
| Auditoria por usuario | `GET /api/v1/audit-logs/by-user/{user_id}` | Listo |
| Auditoria por accion | `GET /api/v1/audit-logs/by-action/{action}` | Listo |

## Resumen de Endpoints Documentados

Total de endpoints HTTP documentados: **100**

Distribucion por modulo:

| Modulo | Endpoints |
| --- | ---: |
| Autenticacion | 2 |
| Dashboard | 5 |
| Areas | 5 |
| Usuarios | 5 |
| Periodicidades | 5 |
| Tipos de indicador | 5 |
| Tipos de variable | 5 |
| Periodos estrategicos | 5 |
| Perspectivas | 5 |
| Objetivos | 5 |
| Key Results | 5 |
| Indicadores | 5 |
| Variables de indicador | 5 |
| Seguimientos | 1 |
| Recursos | 6 |
| Brechas | 7 |
| Acciones estrategicas | 8 |
| Actualizaciones de acciones | 2 |
| Alertas | 9 |
| Auditoria | 5 |

## Estado de Preparacion para React

Estado general: **preparado para una primera integracion React, con brechas conocidas**.

Listo:

- Login y usuario actual.
- Dashboard ejecutivo.
- Catalogos principales.
- CRUD de estructura estrategica.
- Recursos, brechas, acciones, alertas y auditoria.

Brechas para una integracion React completa:

- Falta paginacion con `total`.
- Faltan filtros por pantalla.
- Faltan respuestas enriquecidas con nombres relacionados en varios CRUD.
- Falta consulta HTTP general de seguimientos, periodos de seguimiento e historico de resultados.
- Falta aplicar autenticacion y roles de forma consistente en endpoints sensibles.
