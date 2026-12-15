from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.optimization import OptimizeResponse, WorkloadRequest


class CreateReportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workloads: list[WorkloadRequest] = Field(min_length=1, max_length=100)


class ReportResponse(BaseModel):
    id: UUID
    created_at: datetime
    pricing_catalogue_version: str
    workload_inputs: list[WorkloadRequest]
    calculated_results: OptimizeResponse
