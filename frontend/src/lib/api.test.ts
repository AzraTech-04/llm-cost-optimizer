import { afterEach, describe, expect, it, vi } from 'vitest'
import { getHealth } from './api'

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
