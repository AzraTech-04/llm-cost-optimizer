import { qualityPreferences, taskTypes } from './catalogue'
import { providers, type ExtractedWorkload, type OptimizeRequestPayload, type ProviderCatalogue, type WorkloadField, type WorkloadFieldErrors, type WorkloadInput, type WorkloadValidation } from './types'

const integerFields = [
  ['monthlyRequests', 'Monthly requests'],
  ['averageInputTokens', 'Average input tokens'],
  ['averageOutputTokens', 'Average output tokens'],
] as const satisfies readonly (readonly [WorkloadField, string])[]

const percentageFields = [
  ['repeatedInputPrefixPercent', 'Repeated input prefix'],
  ['batchEligibleRequestsPercent', 'Batch-eligible requests'],
] as const satisfies readonly (readonly [WorkloadField, string])[]

export function createEmptyWorkload(): WorkloadInput {
  const id = typeof crypto !== 'undefined' && 'randomUUID' in crypto
    ? crypto.randomUUID()
    : `workload-${Date.now()}-${Math.random().toString(36).slice(2)}`

  return {
    id,
    provider: '',
    model: '',
    monthlyRequests: '',
    averageInputTokens: '',
    averageOutputTokens: '',
    taskType: '',
    qualityPreference: '',
    repeatedInputPrefixPercent: '',
    batchEligibleRequestsPercent: '',
    inferredFields: [],
    reviewNotes: [],
  }
}

const extractedFieldNames: Record<string, string> = {
  monthly_requests: 'monthlyRequests',
  average_input_tokens: 'averageInputTokens',
  average_output_tokens: 'averageOutputTokens',
  task_type: 'taskType',
  quality_preference: 'qualityPreference',
  repeated_input_prefix_percent: 'repeatedInputPrefixPercent',
  batch_eligible_requests_percent: 'batchEligibleRequestsPercent',
}

export function fromExtractedWorkload(extracted: ExtractedWorkload): WorkloadInput {
  return {
    id: createEmptyWorkload().id,
    provider: extracted.provider ?? '',
    model: extracted.model ?? '',
    monthlyRequests: extracted.monthly_requests?.toString() ?? '',
    averageInputTokens: extracted.average_input_tokens?.toString() ?? '',
    averageOutputTokens: extracted.average_output_tokens?.toString() ?? '',
    taskType: extracted.task_type ?? '',
    qualityPreference: extracted.quality_preference ?? '',
    repeatedInputPrefixPercent: extracted.repeated_input_prefix_percent?.toString() ?? '',
    batchEligibleRequestsPercent: extracted.batch_eligible_requests_percent?.toString() ?? '',
    label: extracted.name ?? undefined,
    inferredFields: extracted.inferred_fields.map((field) => extractedFieldNames[field] ?? field),
    reviewNotes: extracted.review_notes,
  }
}

function validateInteger(value: string, label: string): string {
  if (value.trim() === '') return `${label} is required.`
  const number = Number(value)
  if (!Number.isFinite(number) || !Number.isInteger(number) || number < 0) {
    return 'Enter a whole number of zero or more.'
  }
  return ''
}

function validatePercentage(value: string): string {
  if (value.trim() === '') return 'Enter a percentage from 0 to 100.'
  const number = Number(value)
  if (!Number.isFinite(number) || number < 0 || number > 100) {
    return 'Enter a percentage from 0 to 100.'
  }
  return ''
}

export function validateWorkload(workload: WorkloadInput, catalogue: ProviderCatalogue[]): WorkloadFieldErrors {
  const errors: WorkloadFieldErrors = {}
  if (!workload.provider) errors.provider = 'Choose a provider.'
  if (!workload.model) errors.model = 'Choose a model.'
  if (workload.provider && !catalogue.find((provider) => provider.id === workload.provider)?.models.some((model) => model.id === workload.model)) {
    errors.model = 'Choose a model from the selected provider.'
  }
  if (!workload.taskType) errors.taskType = 'Choose a task type.'
  if (!workload.qualityPreference) errors.qualityPreference = 'Choose a quality preference.'

  for (const [field, label] of integerFields) {
    const message = validateInteger(workload[field], label)
    if (message) errors[field] = message
  }
  for (const [field] of percentageFields) {
    const message = validatePercentage(workload[field])
    if (message) errors[field] = message
  }
  return errors
}

export function validateWorkloads(workloads: WorkloadInput[], catalogue: ProviderCatalogue[]): WorkloadValidation {
  if (workloads.length === 0) {
    return { fields: {}, formError: 'Add at least one workload before continuing.' }
  }

  const fields: Record<string, WorkloadFieldErrors> = {}
  for (const workload of workloads) fields[workload.id] = validateWorkload(workload, catalogue)
  return { fields, formError: '' }
}

export function hasValidationErrors(validation: WorkloadValidation): boolean {
  return Boolean(validation.formError) || Object.values(validation.fields).some((fields) => Object.keys(fields).length > 0)
}

export function toOptimizePayload(workloads: WorkloadInput[]): OptimizeRequestPayload {
  return {
    workloads: workloads.map((workload) => ({
      id: workload.id,
      provider: workload.provider as OptimizeRequestPayload['workloads'][number]['provider'],
      model: workload.model,
      monthly_requests: Number(workload.monthlyRequests),
      average_input_tokens: Number(workload.averageInputTokens),
      average_output_tokens: Number(workload.averageOutputTokens),
      task_type: workload.taskType as OptimizeRequestPayload['workloads'][number]['task_type'],
      quality_preference: workload.qualityPreference as OptimizeRequestPayload['workloads'][number]['quality_preference'],
      repeated_input_prefix_percent: workload.repeatedInputPrefixPercent,
      batch_eligible_requests_percent: workload.batchEligibleRequestsPercent,
    })),
  }
}

export function isWorkloadInput(value: unknown): value is WorkloadInput {
  if (typeof value !== 'object' || value === null) return false
  const item = value as Record<string, unknown>
  const validProvider = item.provider === '' || (typeof item.provider === 'string' && providers.includes(item.provider as (typeof providers)[number]))
  const validTask = item.taskType === '' || (typeof item.taskType === 'string' && taskTypes.some((task) => task.value === item.taskType))
  const validQuality = item.qualityPreference === '' || (typeof item.qualityPreference === 'string' && qualityPreferences.some((quality) => quality.value === item.qualityPreference))
  return typeof item.id === 'string'
    && validProvider
    && typeof item.model === 'string'
    && typeof item.monthlyRequests === 'string'
    && typeof item.averageInputTokens === 'string'
    && typeof item.averageOutputTokens === 'string'
    && validTask
    && validQuality
    && typeof item.repeatedInputPrefixPercent === 'string'
    && typeof item.batchEligibleRequestsPercent === 'string'
    && (item.inferredFields === undefined || (Array.isArray(item.inferredFields) && item.inferredFields.every((field) => typeof field === 'string')))
    && (item.reviewNotes === undefined || (Array.isArray(item.reviewNotes) && item.reviewNotes.every((note) => typeof note === 'string')))
}
