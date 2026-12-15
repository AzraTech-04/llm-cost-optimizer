import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it, vi } from 'vitest'
import ResultsDashboard from './ResultsDashboard'
import type { OptimizeResult } from './types'

const result: OptimizeResult = {
  currency: 'USD',
  monthly_current_cost_usd: '2000.00',
  monthly_optimized_cost_usd: '1600.00',
  monthly_savings_usd: '400.00',
  annual_savings_usd: '4800.00',
  monthly_savings_percent: '20.00',
  meterline_discount_percent: '20.00',
  meterline_monthly_additional_savings_usd: '320.00',
  meterline_annual_additional_savings_usd: '3840.00',
  monthly_cost_after_meterline_discount_usd: '1280.00',
  lever_contributions: [
    { name: 'committed_capacity', monthly_savings_usd: '400.00', status: 'applied', explanation: 'Assumption.' },
  ],
  optimization_order: ['Routing', 'Caching review', 'Batch', 'Commitment'],
  workloads: [{
    workload_id: 'w1', provider: 'openai', model: 'gpt-6.3-astra',
    current_monthly_cost_usd: '2000.00', optimized_monthly_cost_usd: '1600.00',
    monthly_savings_usd: '400.00', annual_savings_usd: '4800.00',
    recommendations: [], levers: [], manual_review: ['Quality evidence is unverified.'],
  }],
  assumptions: ['Backend supplied assumption.'],
}

describe('ResultsDashboard', () => {
  it('renders backend totals and keeps Meterline’s separate scenario distinct', () => {
    const markup = renderToStaticMarkup(<ResultsDashboard result={result} onEdit={vi.fn()} />)
    expect(markup).toContain('$2,000.00')
    expect(markup).toContain('$4,800.00')
    expect(markup).toContain('SEPARATE METERLINE SCENARIO')
    expect(markup).toContain('$320.00')
    expect(markup).toContain('is not included in the savings above')
    expect(markup).toContain('Backend supplied assumption.')
  })

  it('shows the high savings call CTA above the requested threshold', () => {
    const highResult = { ...result, monthly_savings_usd: '1000.01' }
    const markup = renderToStaticMarkup(<ResultsDashboard result={highResult} onEdit={vi.fn()} />)
    expect(markup).toContain('Request a Meterline call')
    expect(markup).toContain('does not schedule a call automatically')
  })

  it('shows the honest price-drop alert path for zero savings', () => {
    const zeroResult = { ...result, monthly_savings_usd: '0.00', monthly_savings_percent: '0.00' }
    const markup = renderToStaticMarkup(<ResultsDashboard result={zeroResult} onEdit={vi.fn()} />)
    expect(markup).toContain('Your current setup looks efficient')
    expect(markup).toContain('Request price-drop updates')
    expect(markup).toContain('automatic alerts are not active yet')
  })

  it('provides the save report contact form with optional organization details', () => {
    const markup = renderToStaticMarkup(<ResultsDashboard result={result} report={{
      id: 'd1bd96c4-90e8-43b4-af48-8811bf486e16',
      created_at: '2026-12-16T00:00:00Z',
      pricing_catalogue_version: '2026-12-15',
    }} />)

    expect(markup).toContain('Save My Report')
    expect(markup).toContain('type="email"')
    expect(markup).toContain('Company')
    expect(markup).toContain('Role')
    expect(markup).toContain('Monthly LLM spend')
    expect(markup).toContain('not included in its public report data')
    expect(markup).toContain('Copy Link')
    expect(markup).toContain('LinkedIn')
    expect(markup).toContain('Share on X')
  })

  it('compares backend eligible models using their returned price, quality, and trade-offs', () => {
    const comparisonResult: OptimizeResult = {
      ...result,
      workloads: [{
        ...result.workloads[0],
        recommendations: [{
          provider: 'mistral', model: 'mistral-small-4', model_name: 'Mistral Small 4', tier: 'mid_tier',
          estimated_monthly_cost_usd: '12.50', monthly_savings_usd: '7.50',
          input_price_usd_per_million: '0.15', output_price_usd_per_million: '0.60',
          quality_evidence: 'Matched task evaluation', tradeoffs: ['Batch: manual review'],
        }],
      }],
    }
    const markup = renderToStaticMarkup(<ResultsDashboard result={comparisonResult} onEdit={vi.fn()} />)

    expect(markup).toContain('Mistral Small 4')
    expect(markup).toContain('mid tier')
    expect(markup).toContain('Matched task evaluation')
    expect(markup).toContain('Batch: manual review')
  })
})
