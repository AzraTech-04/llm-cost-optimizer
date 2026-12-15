import { afterEach, describe, expect, it, vi } from 'vitest'
import { getHealth, getModels, getReport, postIntake, postLead, postOptimize, postReport } from './api'
import type { IntakeRequestPayload, OptimizeRequestPayload } from '../features/optimizer/types'

describe('getHealth', () => {
  afterEach(() => vi.restoreAllMocks())

  it('returns the backend health response', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: 'ok' }), { status: 200 }),
    ))

    await expect(getHealth()).resolves.toEqual({ status: 'ok' })
    expect(fetch).toHaveBeenCalledWith('/api/health')
  })

  it('throws when the backend returns an error response', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(null, { status: 503 })))

    await expect(getHealth()).rejects.toThrow('Health request failed with status 503')
  })
})

describe('getModels', () => {
  afterEach(() => vi.restoreAllMocks())

  it('requests the versioned model registry', async () => {
    const payload = { verified_on: '2026-12-15', quality_tiers_assigned: false, providers: [] }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(payload), { status: 200 }),
    ))

    await expect(getModels()).resolves.toEqual(payload)
    expect(fetch).toHaveBeenCalledWith('/api/v1/models')
  })
})

describe('postOptimize', () => {
  afterEach(() => vi.restoreAllMocks())

  it('posts the workload payload and returns backend results', async () => {
    const payload = { workloads: [] } as OptimizeRequestPayload
    const responseBody = { monthly_savings_usd: '0.00' }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(responseBody), { status: 200 }),
    ))

    await expect(postOptimize(payload)).resolves.toEqual(responseBody)
    expect(fetch).toHaveBeenCalledWith('/api/v1/optimize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  })

  it('surfaces backend validation details', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Pricing requires manual review.' }), { status: 422 }),
    ))

    await expect(postOptimize({ workloads: [] } as OptimizeRequestPayload)).rejects.toThrow('Pricing requires manual review.')
  })
})

describe('postIntake', () => {
  afterEach(() => vi.restoreAllMocks())

  it('posts plain-English intake to the backend endpoint', async () => {
    const payload = { description: 'About 100 monthly chat requests.' } satisfies IntakeRequestPayload
    const responseBody = { status: 'manual_fallback', workloads: [], message: 'Manual entry.' }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(responseBody), { status: 200 }),
    ))

    await expect(postIntake(payload)).resolves.toEqual(responseBody)
    expect(fetch).toHaveBeenCalledWith('/api/v1/intake', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  })

  it('surfaces rate-limit and validation errors for manual fallback', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Too many extraction requests.' }), { status: 429 }),
    ))

    await expect(postIntake({ description: 'A workload' })).rejects.toThrow('Too many extraction requests.')
  })
})

describe('saved reports', () => {
  afterEach(() => vi.restoreAllMocks())

  const report = {
    id: 'd1bd96c4-90e8-43b4-af48-8811bf486e16',
    created_at: '2026-12-16T00:00:00Z',
    pricing_catalogue_version: '2026-12-15',
    workload_inputs: [],
    calculated_results: { monthly_savings_usd: '0.00' },
  }

  it('creates persisted reports from workload inputs only', async () => {
    const payload = { workloads: [] } as OptimizeRequestPayload
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(report), { status: 201 }),
    ))

    await expect(postReport(payload)).resolves.toEqual(report)
    expect(fetch).toHaveBeenCalledWith('/api/v1/reports', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  })

  it('loads a report by its UUID for direct report links', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(report), { status: 200 }),
    ))

    await expect(getReport(report.id)).resolves.toEqual(report)
    expect(fetch).toHaveBeenCalledWith(`/api/v1/reports/${report.id}`)
  })
})

describe('lead capture', () => {
  afterEach(() => vi.restoreAllMocks())

  it('posts typed lead intent and optional details to the backend', async () => {
    const payload = {
      report_id: 'd1bd96c4-90e8-43b4-af48-8811bf486e16',
      intent: 'price_drop_alert' as const,
      email: 'person@example.com',
      company: null,
      role: 'Engineering',
      monthly_spend_band: '1000_to_9999' as const,
    }
    const result = { id: 'lead-id', created_at: '2026-12-16T00:00:00Z', status: 'created', email_status: 'sent' }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify(result), { status: 200 }),
    ))

    await expect(postLead(payload)).resolves.toEqual(result)
    expect(fetch).toHaveBeenCalledWith('/api/v1/leads', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  })

  it('surfaces lead rate-limit and validation failures', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Too many lead requests.' }), { status: 429 }),
    ))

    await expect(postLead({ report_id: 'report', intent: 'save_report', email: 'a@b.c', company: null, role: null, monthly_spend_band: null }))
      .rejects.toThrow('Too many lead requests.')
  })
})
