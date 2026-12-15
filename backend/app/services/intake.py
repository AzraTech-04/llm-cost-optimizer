import hashlib
import hmac
from decimal import Decimal
from typing import Protocol

from app.schemas.intake import (
    ExtractionDraft,
    ExtractionEnvelope,
    IntakeResponse,
    IntakeStatus,
    IntakeWorkload,
)
from app.schemas.models import ModelRecord, ProviderId, VerificationStatus
from app.services.intake_budget import BudgetReservation
from app.services.model_registry import get_model_catalogue
from app.services.openai_intake import InvalidLLMResponseError, LLMUsage


class IntakeRateLimited(RuntimeError):
    """The source IP exceeded its hourly extraction limit."""


class BudgetStore(Protocol):
    async def allow_ip_request(self, ip_hash: str, limit: int) -> bool: ...

    async def reserve_daily_budget(self, amount_usd: Decimal) -> BudgetReservation | None: ...

    async def settle_daily_budget(
        self, reservation: BudgetReservation, actual_cost_usd: Decimal
    ) -> None: ...


class IntakeLLMClient(Protocol):
    def maximum_cost_reservation(self, description: str, max_output_tokens: int) -> Decimal: ...

    def cost_for_usage(self, usage: LLMUsage) -> Decimal: ...

    async def extract(
        self, description: str, max_output_tokens: int
    ) -> tuple[ExtractionEnvelope, LLMUsage]: ...


PROVIDER_ALIASES: dict[str, ProviderId] = {
    "openai": ProviderId.OPENAI,
    "anthropic": ProviderId.ANTHROPIC,
    "google": ProviderId.GOOGLE,
    "gemini": ProviderId.GOOGLE,
    "googlegemini": ProviderId.GOOGLE,
    "mistral": ProviderId.MISTRAL,
    "deepseek": ProviderId.DEEPSEEK,
    "groq": ProviderId.GROQ,
}


def _normalize_name(value: str) -> str:
    return "".join(character.casefold() for character in value if character.isalnum())


def _catalogue_models() -> list[ModelRecord]:
    return [
        model
        for provider in get_model_catalogue().providers
        for model in provider.models
        if model.availability == VerificationStatus.VERIFIED
    ]


def _resolve_workload(draft: ExtractionDraft, models: list[ModelRecord]) -> IntakeWorkload:
    inferred = set(draft.inferred_fields)
    for field in list(inferred):
        if getattr(draft, field) is None:
            inferred.discard(field)
    notes: list[str] = []
    selected_provider: ProviderId | None = None
    if draft.provider:
        selected_provider = PROVIDER_ALIASES.get(_normalize_name(draft.provider))
        if selected_provider is None:
            notes.append("Provider was not matched to the supported provider catalogue.")

    selected_model: str | None = None
    raw_model = draft.model
    if raw_model:
        normalized_model = _normalize_name(raw_model)
        candidates = [
            model
            for model in models
            if (selected_provider is None or model.provider == selected_provider)
            and normalized_model in {_normalize_name(model.id), _normalize_name(model.name)}
        ]
        if len(candidates) == 1:
            match = candidates[0]
            selected_model = match.id
            if selected_provider is None:
                selected_provider = match.provider
                inferred.add("provider")
        else:
            notes.append(
                "Model name was not an exact match to a verified catalogue model; "
                "select one manually."
            )

    return IntakeWorkload(
        name=draft.name,
        provider=selected_provider,
        model=selected_model,
        monthly_requests=draft.monthly_requests,
        average_input_tokens=draft.average_input_tokens,
        average_output_tokens=draft.average_output_tokens,
        task_type=draft.task_type,
        quality_preference=draft.quality_preference,
        repeated_input_prefix_percent=draft.repeated_input_prefix_percent,
        batch_eligible_requests_percent=draft.batch_eligible_requests_percent,
        inferred_fields=sorted(inferred),
        review_notes=notes,
    )


class IntakeService:
    def __init__(
        self,
        *,
        llm_client: IntakeLLMClient | None,
        budget_store: BudgetStore | None,
        rate_limit_secret: str | None,
        rate_limit_per_hour: int,
        max_output_tokens: int,
    ) -> None:
        self._llm_client = llm_client
        self._budget_store = budget_store
        self._rate_limit_secret = rate_limit_secret
        self._rate_limit_per_hour = rate_limit_per_hour
        self._max_output_tokens = max_output_tokens

    @staticmethod
    def _fallback(message: str) -> IntakeResponse:
        return IntakeResponse(status=IntakeStatus.MANUAL_FALLBACK, workloads=[], message=message)

    async def extract(self, description: str, client_ip: str | None) -> IntakeResponse:
        if self._llm_client is None:
            return self._fallback(
                "AI extraction is unavailable because the server API key or model configuration "
                "is missing. Add workloads manually below."
            )
        if self._budget_store is None or not self._rate_limit_secret:
            return self._fallback(
                "AI extraction is unavailable because its shared budget controls are not "
                "configured. Add workloads manually below."
            )
        if client_ip is None:
            return self._fallback(
                "The request address is unavailable. Add workloads manually below."
            )

        ip_hash = hmac.new(
            self._rate_limit_secret.encode("utf-8"),
            client_ip.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        try:
            allowed = await self._budget_store.allow_ip_request(ip_hash, self._rate_limit_per_hour)
        except Exception:
            return self._fallback(
                "AI extraction is unavailable because the rate-limit check failed. "
                "Add workloads manually below."
            )
        if not allowed:
            raise IntakeRateLimited("Too many extraction requests. Please try again later.")

        try:
            reservation_amount = self._llm_client.maximum_cost_reservation(
                description, self._max_output_tokens
            )
            reservation = await self._budget_store.reserve_daily_budget(reservation_amount)
        except Exception:
            return self._fallback(
                "AI extraction is unavailable because the daily budget could not be checked. "
                "Add workloads manually below."
            )
        if reservation is None:
            return self._fallback(
                "The shared $5 daily AI extraction budget is used or cannot cover this request. "
                "Add workloads manually below."
            )

        try:
            extraction, usage = await self._llm_client.extract(description, self._max_output_tokens)
        except InvalidLLMResponseError as exc:
            if exc.usage is not None:
                try:
                    await self._budget_store.settle_daily_budget(
                        reservation, self._llm_client.cost_for_usage(exc.usage)
                    )
                except Exception:
                    pass
            return self._fallback(
                "AI extraction returned incomplete or invalid data. Review and enter workloads "
                "manually below."
            )
        except Exception:
            # Keep the full reservation for timeouts and uncertain provider errors.
            return self._fallback(
                "AI extraction could not be completed. Review and enter workloads manually below."
            )

        try:
            await self._budget_store.settle_daily_budget(
                reservation, self._llm_client.cost_for_usage(usage)
            )
        except Exception:
            return self._fallback(
                "AI extraction could not verify its final budget charge. Review and enter "
                "workloads manually below."
            )

        models = _catalogue_models()
        workloads = [_resolve_workload(draft, models) for draft in extraction.workloads]
        return IntakeResponse(
            status=IntakeStatus.EXTRACTED,
            workloads=workloads,
            message="Review the extracted fields and any inferred values before calculating.",
        )
