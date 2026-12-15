from decimal import Decimal
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

from app.schemas.models import ProviderId, TaskType
from app.schemas.optimization import QualityPreference

IntakeField = Literal[
    "name",
    "provider",
    "model",
    "monthly_requests",
    "average_input_tokens",
    "average_output_tokens",
    "task_type",
    "quality_preference",
    "repeated_input_prefix_percent",
    "batch_eligible_requests_percent",
]


class IntakeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str = Field(min_length=1, max_length=12_000)

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Enter a workload description.")
        return value.strip()


class ExtractionDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(max_length=120)
    provider: str | None = Field(max_length=100)
    model: str | None = Field(max_length=200)
    monthly_requests: StrictInt | None = Field(ge=0, le=1_000_000_000_000)
    average_input_tokens: StrictInt | None = Field(ge=0, le=2_000_000)
    average_output_tokens: StrictInt | None = Field(ge=0, le=2_000_000)
    task_type: TaskType | None
    quality_preference: QualityPreference | None
    repeated_input_prefix_percent: Decimal | None = Field(ge=0, le=100)
    batch_eligible_requests_percent: Decimal | None = Field(ge=0, le=100)
    inferred_fields: list[IntakeField] = Field(max_length=10)


class ExtractionEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workloads: list[ExtractionDraft] = Field(min_length=1, max_length=10)


class IntakeStatus(str, Enum):
    EXTRACTED = "extracted"
    MANUAL_FALLBACK = "manual_fallback"


class IntakeWorkload(BaseModel):
    name: str | None = None
    provider: ProviderId | None = None
    model: str | None = None
    monthly_requests: int | None = None
    average_input_tokens: int | None = None
    average_output_tokens: int | None = None
    task_type: TaskType | None = None
    quality_preference: QualityPreference | None = None
    repeated_input_prefix_percent: Decimal | None = None
    batch_eligible_requests_percent: Decimal | None = None
    inferred_fields: list[str] = Field(default_factory=list)
    review_notes: list[str] = Field(default_factory=list)


class IntakeResponse(BaseModel):
    status: IntakeStatus
    workloads: list[IntakeWorkload] = Field(default_factory=list)
    message: str
