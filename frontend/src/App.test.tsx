import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import App from './App'
import { resolveRoutePath } from './routes'

describe('TokenWise landing page', () => {
  const markup = renderToStaticMarkup(<App />)

  it('shows the requested headline and primary call to action', () => {
    expect(markup).toContain('Spend less on LLMs.')
    expect(markup).toContain('Build more.')
    expect(markup).toContain('Calculate My Savings')
    expect(markup).toContain('href="/optimizer"')
  })

  it('resolves the optimizer route with or without a trailing slash', () => {
    expect(resolveRoutePath('/optimizer')).toBe('/optimizer')
    expect(resolveRoutePath('/optimizer/')).toBe('/optimizer')
    expect(resolveRoutePath('/')).toBe('/')
    expect(resolveRoutePath('/report/d1bd96c4-90e8-43b4-af48-8811bf486e16')).toBe('/report')
    expect(resolveRoutePath('/report/not-a-uuid')).toBe('/report')
    expect(resolveRoutePath('/reports/d1bd96c4-90e8-43b4-af48-8811bf486e16')).toBe('/report')
  })

  it('provides the required page sections and keyboard skip link', () => {
    expect(markup).toContain('href="#main">Skip to content</a>')
    expect(markup).toContain('href="#how-it-works">How It Works</a>')
    expect(markup).toContain('id="faq"')
    expect(markup).toContain('PLANNED PROVIDER COVERAGE')
  })

  it('clearly identifies provider account connections as unavailable in this preview', () => {
    expect(markup).toContain('Provider integrations are not live yet.')
    expect(markup).toContain('TokenWise does not connect provider accounts.')
    expect(markup).toContain('Can I calculate savings now?')
  })
})
