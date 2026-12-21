from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ProviderId(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    MISTRAL = "mistral"
    DEEPSEEK = "deepseek"
    GROQ = "groq"


class ModelTier(str, Enum):
    FLAGSHIP = "flagship"
    MID_TIER = "mid_tier"
    SMALLEST = "smallest"


class TaskType(str, Enum):
    CHAT = "chat"
    CLASSIFICATION_EXTRACTION = "classification-extraction"
    SUMMARISATION = "summarisation"
    CODE_GENERATION = "code-generation"
    RAG_QA = "rag-qa"
    AGENTIC_MULTISTEP = "agentic-multistep"


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    ENGINEERING_JUDGMENT = "engineering_judgment"
    MANUAL_REVIEW = "manual_review"
    UNAVAILABLE = "unavailable"
    UNSUPPORTED = "unsupported"


class FeatureEligibility(BaseModel):
    status: VerificationStatus
    evidence_url: str | None = None
    notes: str | None = None


class ModelPricing(BaseModel):
    currency: str = "USD"
    unit: str = "per 1M tokens"
    input_usd_per_million: float | None = None
    output_usd_per_million: float | None = None
    input_over_context_usd_per_million: float | None = None
    output_over_context_usd_per_million: float | None = None
    context_price_threshold_tokens: int | None = None
    input_off_peak_usd_per_million: float | None = None
    output_off_peak_usd_per_million: float | None = None
    cached_input_usd_per_million: float | None = None
    cached_input_off_peak_usd_per_million: float | None = None
    cache_write_30m_usd_per_million: float | None = None
    cache_write_12h_usd_per_million: float | None = None
    cache_write_5m_multiplier: float | None = None
    cache_write_1h_multiplier: float | None = None
    cache_storage_usd_per_million_per_hour: float | None = None
    batch_input_usd_per_million: float | None = None
    batch_output_usd_per_million: float | None = None
    batch_discount_percent: float | None = None
    status: VerificationStatus
    conditions: list[str] = Field(default_factory=list)
    source_url: str
    verified_on: date


class QualityAssessment(BaseModel):
    tier: ModelTier | None = None
    status: VerificationStatus = VerificationStatus.MANUAL_REVIEW
    benchmark: str
    benchmark_url: str | None = None
    score: float | None = None
    score_unit: str | None = None
    evaluation_notes: str
    provider_evidence_url: str | None = None


class ModelRecord(BaseModel):
    model_config = ConfigDict(use_enum_values=True, protected_namespaces=())

    id: str
    name: str
    provider: ProviderId
    provider_name: str
    tier: ModelTier
    availability: VerificationStatus
    model_source_url: str
    verified_on: date
    pricing: ModelPricing
    features: dict[str, FeatureEligibility]
    quality_tiers: dict[TaskType, QualityAssessment]
    manual_review_notes: list[str] = Field(default_factory=list)


class TierCoverage(BaseModel):
    tier: ModelTier
    status: VerificationStatus
    note: str | None = None


class ProviderCatalogue(BaseModel):
    id: ProviderId
    name: str
    models: list[ModelRecord]
    tier_coverage: list[TierCoverage]
    source_urls: list[str]


class ModelCatalogueResponse(BaseModel):
    verified_on: date
    quality_tiers_assigned: bool = False
    providers: list[ProviderCatalogue]
