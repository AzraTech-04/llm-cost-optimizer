from typing import Protocol
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response

from app.core.config import settings
from app.cost_engine.engine import CostEngineInputError, optimize
from app.schemas.models import ModelCatalogueResponse
from app.schemas.optimization import OptimizeRequest, OptimizeResponse, WorkloadRequest
from app.schemas.reports import CreateReportRequest, ReportResponse
from app.services.model_registry import get_model_catalogue
from app.services.og_image import generate_report_og_png
from app.services.reports import PostgresReportStore

router = APIRouter(prefix="/v1/reports", tags=["reports"])


class ReportStore(Protocol):
    async def create(
        self,
        workload_inputs: list[WorkloadRequest],
        calculated_results: OptimizeResponse,
        pricing_catalogue_version: str,
    ) -> ReportResponse: ...

    async def get(self, report_id: UUID) -> ReportResponse | None: ...


def _public_report(report: ReportResponse) -> ReportResponse:
    """Remove client-controlled identifiers from public report representations."""
    public_inputs = [
        workload.model_copy(update={"id": f"workload-{index}"})
        for index, workload in enumerate(report.workload_inputs, start=1)
    ]
    public_results = report.calculated_results.model_copy(
        update={
            "workloads": [
                workload.model_copy(update={"workload_id": f"workload-{index}"})
                for index, workload in enumerate(report.calculated_results.workloads, start=1)
            ]
        }
    )
    return report.model_copy(
        update={"workload_inputs": public_inputs, "calculated_results": public_results}
    )


def get_report_store() -> PostgresReportStore:
    if settings.database_url is None:
        raise HTTPException(status_code=503, detail="Report storage is not configured.")
    return PostgresReportStore(settings.database_url.get_secret_value())


@router.post("", response_model=ReportResponse, status_code=201)
async def create_report(
    body: CreateReportRequest,
    store: ReportStore = Depends(get_report_store),  # noqa: B008
) -> ReportResponse:
    """Recalculate submitted workloads on the server, then persist a public report."""
    # Workload IDs are client-controlled and are returned by public report APIs.
    # Replace them before calculation and storage so callers cannot publish PII there.
    public_workloads = [
        workload.model_copy(update={"id": f"workload-{index}"})
        for index, workload in enumerate(body.workloads, start=1)
    ]
    try:
        calculated_results = optimize(OptimizeRequest(workloads=public_workloads))
    except CostEngineInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    catalogue: ModelCatalogueResponse = get_model_catalogue()
    try:
        return await store.create(
            public_workloads,
            calculated_results,
            catalogue.verified_on.isoformat(),
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Report storage is unavailable.") from exc


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: UUID,
    store: ReportStore = Depends(get_report_store),  # noqa: B008
) -> ReportResponse:
    """Return public report data without any lead/contact information."""
    try:
        report = await store.get(report_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Report storage is unavailable.") from exc
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return _public_report(report)


@router.get("/{report_id}/og.png", response_class=Response, include_in_schema=False)
async def get_report_og_image(
    report_id: UUID,
    store: ReportStore = Depends(get_report_store),  # noqa: B008
) -> Response:
    """Generate a public branded PNG containing only the report savings summary."""
    try:
        report = await store.get(report_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Report storage is unavailable.") from exc
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    image = generate_report_og_png(
        report.calculated_results.monthly_savings_usd,
        report.calculated_results.monthly_savings_percent,
    )
    return Response(
        content=image,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=86400"},
    )
