from fastapi import APIRouter, HTTPException, Request

from app.core.config import settings
from app.schemas.intake import IntakeRequest, IntakeResponse
from app.services.intake import IntakeRateLimited, IntakeService
from app.services.intake_budget import PostgresIntakeBudgetStore
from app.services.openai_intake import OpenAIIntakeClient

router = APIRouter(prefix="/v1/intake", tags=["intake"])


@router.post("", response_model=IntakeResponse)
async def extract_workloads(body: IntakeRequest, request: Request) -> IntakeResponse:
    """Extract editable workload drafts; never calculates costs or recommendations."""
    if len(body.description) > settings.intake_max_description_chars:
        raise HTTPException(
            status_code=422,
            detail=(
                "Workload description exceeds the configured limit of "
                f"{settings.intake_max_description_chars} characters."
            ),
        )

    api_key = (
        settings.openai_api_key.get_secret_value() if settings.openai_api_key is not None else None
    )
    llm_client = None
    if api_key:
        try:
            llm_client = OpenAIIntakeClient(api_key, settings.intake_model)
        except ValueError:
            llm_client = None

    database_url = (
        settings.database_url.get_secret_value() if settings.database_url is not None else None
    )
    budget_store = PostgresIntakeBudgetStore(database_url) if database_url else None
    rate_secret = (
        settings.intake_rate_limit_secret.get_secret_value()
        if settings.intake_rate_limit_secret is not None
        else None
    )
    service = IntakeService(
        llm_client=llm_client,
        budget_store=budget_store,
        rate_limit_secret=rate_secret,
        rate_limit_per_hour=settings.intake_rate_limit_per_hour,
        max_output_tokens=settings.intake_max_output_tokens,
    )
    try:
        return await service.extract(
            body.description,
            request.client.host if request.client is not None else None,
        )
    except IntakeRateLimited as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
