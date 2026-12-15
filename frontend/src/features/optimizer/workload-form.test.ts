import { describe, expect, it } from 'vitest'
import { providers } from './catalogue'
import { fromExtractedWorkload, hasValidationErrors, validateWorkload, validateWorkloads } from './workload-form'
import { loadWorkloads, saveWorkloads, WORKLOAD_STORAGE_KEY } from './storage'
import type { ProviderCatalogue, WorkloadInput } from './types'

const catalogue = providers.map((id) => ({ id, models: [{ id: id === 'openai' ? 'gpt-6-luna' : 'other-model' }] })) as ProviderCatalogue[]

const validWorkload: WorkloadInput = {
  id: 'test-workload',
  provider: 'openai',
  model: 'gpt-6-luna',
  monthlyRequests: '2000',
  averageInputTokens: '1200',
  averageOutputTokens: '400',
  taskType: 'chat',
  qualityPreference: 'good-enough',
  repeatedInputPrefixPercent: '25',
  batchEligibleRequestsPercent: '10',
}

describe('workload form validation', () => {
  it('accepts a complete workload', () => {
    expect(validateWorkload(validWorkload, catalogue)).toEqual({})
  })

  it('requires non-negative whole-number request and token fields', () => {
    const invalid = { ...validWorkload, monthlyRequests: '-1', averageInputTokens: '1.5' }
    const errors = validateWorkload(invalid, catalogue)
    expect(errors.monthlyRequests).toBe('Enter a whole number of zero or more.')
    expect(errors.averageInputTokens).toBe('Enter a whole number of zero or more.')
  })

  it('constrains percentage inputs to 0 through 100', () => {
    const invalid = { ...validWorkload, repeatedInputPrefixPercent: '101', batchEligibleRequestsPercent: '-1' }
    const errors = validateWorkload(invalid, catalogue)
    expect(errors.repeatedInputPrefixPercent).toBe('Enter a percentage from 0 to 100.')
    expect(errors.batchEligibleRequestsPercent).toBe('Enter a percentage from 0 to 100.')
  })

  it('requires the selected model to belong to its provider', () => {
    const invalid = { ...validWorkload, model: 'claude-opus-4-5' }
    expect(validateWorkload(invalid, catalogue).model).toBe('Choose a model from the selected provider.')
  })

  it('requires at least one workload and exposes validation state', () => {
    const result = validateWorkloads([], catalogue)
    expect(result.formError).toBe('Add at least one workload before continuing.')
    expect(hasValidationErrors(result)).toBe(true)
  })
})

describe('model provider contract', () => {
  it('includes the six provider IDs supported by the backend registry', () => {
    expect(providers).toEqual(['openai', 'anthropic', 'google', 'mistral', 'deepseek', 'groq'])
  })
})

describe('AI extracted workload mapping', () => {
  it('maps verified values into editable form fields and preserves inferred markers', () => {
    const workload = fromExtractedWorkload({
      name: 'Support chat', provider: 'openai', model: 'gpt-6-luna',
      monthly_requests: 1200, average_input_tokens: null, average_output_tokens: 300,
      task_type: 'chat', quality_preference: null,
      repeated_input_prefix_percent: null, batch_eligible_requests_percent: null,
      inferred_fields: ['monthly_requests', 'provider'], review_notes: [],
    })

    expect(workload.provider).toBe('openai')
    expect(workload.model).toBe('gpt-6-luna')
    expect(workload.monthlyRequests).toBe('1200')
    expect(workload.averageInputTokens).toBe('')
    expect(workload.inferredFields).toEqual(['monthlyRequests', 'provider'])
    expect(workload.label).toBe('Support chat')
  })
})

describe('workload local storage', () => {
  it('saves and restores multiple workloads under the versioned key', () => {
    const store = new Map<string, string>()
    const storage = {
      getItem: (key: string) => store.get(key) ?? null,
      setItem: (key: string, value: string) => store.set(key, value),
    }
    const workloads: WorkloadInput[] = [validWorkload, { ...validWorkload, id: 'second-workload', provider: 'groq', model: 'llama-3-3-70b-groq' }]

    expect(saveWorkloads(workloads, storage)).toBe(true)
    expect(store.has(WORKLOAD_STORAGE_KEY)).toBe(true)
    expect(loadWorkloads(storage)).toEqual(workloads)
  })

  it('falls back to a clean workload when stored data is invalid', () => {
    const storage = { getItem: () => '{not json}' }
    const [workload] = loadWorkloads(storage)
    expect(workload.provider).toBe('')
    expect(workload.model).toBe('')
  })
})
