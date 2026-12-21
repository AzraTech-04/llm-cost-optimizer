import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import OptimizerPage from './OptimizerPage'

describe('optimizer workload form', () => {
  const markup = renderToStaticMarkup(<OptimizerPage />)

  it('shows required workload dimensions and keeps the six provider choices while loading data', () => {
    for (const label of ['Provider', 'Model', 'Monthly requests', 'Avg. input tokens / request', 'Avg. output tokens / request', 'Task type', 'Quality preference', 'Repeated input prefix', 'Batch-eligible requests']) {
      expect(markup).toContain(label)
    }
    for (const provider of ['openai', 'anthropic', 'google', 'mistral', 'deepseek', 'groq']) {
      expect(markup).toContain(provider)
    }
  })

  it('explains that routing tiers are provisional engineering judgments', () => {
    expect(markup).toContain('Source-attributed model catalogue')
    expect(markup).toContain('Routing tiers are provisional engineering judgments')
    expect(markup).toContain('Loading source-attributed model catalogue')
  })

  it('offers workload add/remove controls and local-only persistence messaging', () => {
    expect(markup).toContain('Add another workload')
    expect(markup).toContain('Remove workload 1')
    expect(markup).toContain('sent to the TokenWise API only when you calculate results')
  })

  it('offers plain-English extraction and explains that results remain editable', () => {
    expect(markup).toContain('Describe your workloads')
    expect(markup).toContain('Extract Workloads')
    expect(markup).toContain('Review every extracted value before calculating')
  })
})
