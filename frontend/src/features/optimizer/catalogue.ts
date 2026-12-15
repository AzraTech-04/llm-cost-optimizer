import type { ModelTier, ProviderId, QualityPreference, TaskType } from './types'

// Provider identifiers are the API contract; all model options come from FastAPI.
export const providers: readonly ProviderId[] = ['openai', 'anthropic', 'google', 'mistral', 'deepseek', 'groq']

export const modelTierLabels: Record<ModelTier, string> = {
  flagship: 'Flagship',
  mid_tier: 'Mid-tier',
  smallest: 'Smallest',
}

export const taskTypes: { value: TaskType; label: string }[] = [
  { value: 'chat', label: 'Chat' },
  { value: 'classification-extraction', label: 'Classification / extraction' },
  { value: 'summarisation', label: 'Summarisation' },
  { value: 'code-generation', label: 'Code generation' },
  { value: 'rag-qa', label: 'RAG / Q&A' },
  { value: 'agentic-multistep', label: 'Agentic / multi-step' },
]

export const qualityPreferences: { value: QualityPreference; label: string }[] = [
  { value: 'frontier', label: 'Must stay frontier' },
  { value: 'good-enough', label: 'Good enough is fine' },
  { value: 'cheapest-that-works', label: 'Cheapest that works' },
]
