export const providers = ['openai', 'anthropic', 'google', 'mistral', 'deepseek', 'groq'] as const

export type ProviderId = (typeof providers)[number]

export type TaskType =
  | 'chat'
  | 'classification-extraction'
  | 'summarisation'
  | 'code-generation'
  | 'rag-qa'
  | 'agentic-multistep'

export type QualityPreference = 'frontier' | 'good-enough' | 'cheapest-that-works'

export type ModelTier = 'flagship' | 'mid_tier' | 'smallest'
export type VerificationStatus = 'verified' | 'engineering_judgment' | 'manual_review' | 'unavailable' | 'unsupported'

export interface FeatureEligibility {
  status: VerificationStatus
  evidence_url: string | null
  notes: string | null
}

export interface ModelPricing {
  currency: string
  unit: string
  input_usd_per_million: number | null
  output_usd_per_million: number | null
  input_over_context_usd_per_million: number | null
  output_over_context_usd_per_million: number | null
  context_price_threshold_tokens: number | null
  input_off_peak_usd_per_million: number | null
  output_off_peak_usd_per_million: number | null
  cached_input_usd_per_million: number | null
  cached_input_off_peak_usd_per_million: number | null
  cache_write_30m_usd_per_million: number | null
  cache_write_12h_usd_per_million: number | null
  cache_write_5m_multiplier: number | null
  cache_write_1h_multiplier: number | null
  cache_storage_usd_per_million_per_hour: number | null
  batch_input_usd_per_million: number | null
  batch_output_usd_per_million: number | null
  batch_discount_percent: number | null
  status: VerificationStatus
  conditions: string[]
  source_url: string
  verified_on: string
}

export interface QualityAssessment {
  tier: ModelTier | null
  status: VerificationStatus
  benchmark: string
  benchmark_url: string | null
  score: number | null
  score_unit: string | null
  evaluation_notes: string
  provider_evidence_url: string | null
}

export interface ModelRecord {
  id: string
  name: string
  provider: ProviderId
  provider_name: string
  tier: ModelTier
  availability: VerificationStatus
  model_source_url: string
  verified_on: string
  pricing: ModelPricing
  features: Record<string, FeatureEligibility>
  quality_tiers: Record<TaskType, QualityAssessment>
  manual_review_notes: string[]
}

export interface TierCoverage {
  tier: ModelTier
  status: VerificationStatus
  note: string | null
}

export interface ProviderCatalogue {
  id: ProviderId
  name: string
  models: ModelRecord[]
  tier_coverage: TierCoverage[]
  source_urls: string[]
}

export interface ModelCatalogueResponse {
  verified_on: string
  quality_tiers_assigned: boolean
  providers: ProviderCatalogue[]
}

export type MoneyValue = string | number

export interface WorkloadRequestPayload {
  id: string
  provider: ProviderId
  model: string
  monthly_requests: number
  average_input_tokens: number
  average_output_tokens: number
  task_type: TaskType
  quality_preference: QualityPreference
  repeated_input_prefix_percent: string
  batch_eligible_requests_percent: string
}

export interface OptimizeRequestPayload {
  workloads: WorkloadRequestPayload[]
}

export interface StoredReport {
  id: string
  created_at: string
  pricing_catalogue_version: string
  workload_inputs: WorkloadRequestPayload[]
  calculated_results: OptimizeResult
}

export type LeadIntent = 'save_report' | 'meterline_call' | 'price_drop_alert'
export type MonthlySpendBand = 'under_100' | '100_to_999' | '1000_to_9999' | '10000_plus' | 'prefer_not_to_say'

export interface LeadRequestPayload {
  report_id: string
  intent: LeadIntent
  email: string
  company: string | null
  role: string | null
  monthly_spend_band: MonthlySpendBand | null
}

export interface LeadResult {
  id: string
  created_at: string
  status: 'created' | 'duplicate'
  email_status: 'sent' | 'failed' | 'not_configured' | 'not_attempted'
}

export interface IntakeRequestPayload {
  description: string
}

export interface ExtractedWorkload {
  name: string | null
  provider: ProviderId | null
  model: string | null
  monthly_requests: number | null
  average_input_tokens: number | null
  average_output_tokens: number | null
  task_type: TaskType | null
  quality_preference: QualityPreference | null
  repeated_input_prefix_percent: MoneyValue | null
  batch_eligible_requests_percent: MoneyValue | null
  inferred_fields: string[]
  review_notes: string[]
}

export interface IntakeResult {
  status: 'extracted' | 'manual_fallback'
  workloads: ExtractedWorkload[]
  message: string
}

export interface LeverResult {
  name: string
  monthly_savings_usd: MoneyValue
  status: string
  explanation: string
}

export interface ModelRecommendation {
  provider: ProviderId
  model: string
  model_name: string
  tier: ModelTier
  estimated_monthly_cost_usd: MoneyValue
  monthly_savings_usd: MoneyValue
  input_price_usd_per_million: MoneyValue
  output_price_usd_per_million: MoneyValue
  quality_evidence: string
  tradeoffs: string[]
}

export interface WorkloadResult {
  workload_id: string
  provider: ProviderId
  model: string
  current_monthly_cost_usd: MoneyValue
  optimized_monthly_cost_usd: MoneyValue
  monthly_savings_usd: MoneyValue
  annual_savings_usd: MoneyValue
  recommendations: ModelRecommendation[]
  levers: LeverResult[]
  manual_review: string[]
}

export interface OptimizeResult {
  currency: string
  monthly_current_cost_usd: MoneyValue
  monthly_optimized_cost_usd: MoneyValue
  monthly_savings_usd: MoneyValue
  annual_savings_usd: MoneyValue
  monthly_savings_percent: MoneyValue
  meterline_discount_percent: MoneyValue
  meterline_monthly_additional_savings_usd: MoneyValue
  meterline_annual_additional_savings_usd: MoneyValue
  monthly_cost_after_meterline_discount_usd: MoneyValue
  lever_contributions: LeverResult[]
  optimization_order: string[]
  workloads: WorkloadResult[]
  assumptions: string[]
}

export interface WorkloadInput {
  id: string
  provider: ProviderId | ''
  model: string
  monthlyRequests: string
  averageInputTokens: string
  averageOutputTokens: string
  taskType: TaskType | ''
  qualityPreference: QualityPreference | ''
  repeatedInputPrefixPercent: string
  batchEligibleRequestsPercent: string
  label?: string
  inferredFields?: string[]
  reviewNotes?: string[]
}

export type WorkloadField = Exclude<keyof WorkloadInput, 'id'>
export type WorkloadFieldErrors = Partial<Record<WorkloadField, string>>
export type WorkloadValidation = {
  fields: Record<string, WorkloadFieldErrors>
  formError: string
}
