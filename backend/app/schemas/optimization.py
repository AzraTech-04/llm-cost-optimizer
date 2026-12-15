from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.models import ProviderId, TaskType


class QualityPreference(str, Enum):
    FRONTIER = "frontier"
    GOOD_ENOUGH = "good-enough"
    CHEAPEST_THAT_WORKS = "cheapest-that-works"


class WorkloadRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=100)
    provider: ProviderId
    model: str = Field(min_length=1, max_length=200)
    monthly_requests: int = Field(ge=0)
    average_input_tokens: int = Field(ge=0)
    average_output_tokens: int = Field(ge=0)
    task_type: TaskType
    quality_preference: QualityPreference
    repeated_input_prefix_percent: Decimal = Field(ge=0, le=100)
    batch_eligible_requests_percent: Decimal = Field(ge=0, le=100)


class OptimizeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workloads: list[WorkloadRequest] = Field(min_length=1, max_length=100)


class LeverContribution(BaseModel):
    name: str
    monthly_savings_usd: Decimal
    status: str
    explanation: str


class ModelRecommendation(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    provider: ProviderId
    model: str
    model_name: str
    tier: str
    estimated_monthly_cost_usd: Decimal
    monthly_savings_usd: Decimal
    input_price_usd_per_million: Decimal
    output_price_usd_per_million: Decimal
    quality_evidence: str
    tradeoffs: list[str]


class WorkloadBreakdown(BaseModel):
    workload_id: str
    provider: ProviderId
    model: str
    current_monthly_cost_usd: Decimal
    optimized_monthly_cost_usd: Decimal
    monthly_savings_usd: Decimal
    annual_savings_usd: Decimal
    recommendations: list[ModelRecommendation]
    levers: list[LeverContribution]
    manual_review: list[str]


class OptimizeResponse(BaseModel):
    currency: str = "USD"
    monthly_current_cost_usd: Decimal
    monthly_optimized_cost_usd: Decimal
    monthly_savings_usd: Decimal
    annual_savings_usd: Decimal
    monthly_savings_percent: Decimal
    meterline_discount_percent: Decimal
    meterline_monthly_additional_savings_usd: Decimal
    meterline_annual_additional_savings_usd: Decimal
    monthly_cost_after_meterline_discount_usd: Decimal
    lever_contributions: list[LeverContribution]
    optimization_order: list[str]
    workloads: list[WorkloadBreakdown]
    assumptions: list[str]
