import type { IntakeRequestPayload, IntakeResult, LeadRequestPayload, LeadResult, ModelCatalogueResponse, OptimizeRequestPayload, OptimizeResult, StoredReport } from '../features/optimizer/types'

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')

export interface HealthStatus {
  status: string
}

export async function getHealth(): Promise<HealthStatus> {
  const response = await fetch(`${apiBaseUrl}/health`)
  if (!response.ok) {
    throw new Error(`Health request failed with status ${response.status}`)
  }
  return (await response.json()) as HealthStatus
}

export async function getModels(): Promise<ModelCatalogueResponse> {
  const response = await fetch(`${apiBaseUrl}/v1/models`)
  if (!response.ok) {
    throw new Error(`Model catalogue request failed with status ${response.status}`)
  }
  return (await response.json()) as ModelCatalogueResponse
}

export async function postOptimize(payload: OptimizeRequestPayload): Promise<OptimizeResult> {
  const response = await fetch(`${apiBaseUrl}/v1/optimize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    let message = `Optimization request failed with status ${response.status}`
    try {
      const body = await response.json() as { detail?: string | { msg?: string }[] }
      if (typeof body.detail === 'string') message = body.detail
      else if (Array.isArray(body.detail)) message = body.detail.map((item) => item.msg).filter(Boolean).join(' ')
    } catch {
      // Keep the HTTP status message when the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as OptimizeResult
}

export async function postReport(payload: OptimizeRequestPayload): Promise<StoredReport> {
  const response = await fetch(`${apiBaseUrl}/v1/reports`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    let message = `Could not save report (status ${response.status})`
    try {
      const body = await response.json() as { detail?: string }
      if (body.detail) message = body.detail
    } catch {
      // Keep the HTTP status message when the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as StoredReport
}

export async function getReport(reportId: string): Promise<StoredReport> {
  const response = await fetch(`${apiBaseUrl}/v1/reports/${encodeURIComponent(reportId)}`)
  if (!response.ok) {
    let message = `Could not load report (status ${response.status})`
    try {
      const body = await response.json() as { detail?: string }
      if (body.detail) message = body.detail
    } catch {
      // Keep the HTTP status message when the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as StoredReport
}

export async function postLead(payload: LeadRequestPayload): Promise<LeadResult> {
  const response = await fetch(`${apiBaseUrl}/v1/leads`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    let message = `Could not save your request (status ${response.status})`
    try {
      const body = await response.json() as { detail?: string | { msg?: string }[] }
      if (typeof body.detail === 'string') message = body.detail
      else if (Array.isArray(body.detail)) message = body.detail.map((item) => item.msg).filter(Boolean).join(' ')
    } catch {
      // Keep the HTTP status message when the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as LeadResult
}

export async function postIntake(payload: IntakeRequestPayload): Promise<IntakeResult> {
  const response = await fetch(`${apiBaseUrl}/v1/intake`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    let message = `Workload extraction failed with status ${response.status}`
    try {
      const body = await response.json() as { detail?: string | { msg?: string }[] }
      if (typeof body.detail === 'string') message = body.detail
      else if (Array.isArray(body.detail)) message = body.detail.map((item) => item.msg).filter(Boolean).join(' ')
    } catch {
      // Keep the HTTP status message if the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as IntakeResult
}
