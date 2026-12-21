from decimal import ROUND_HALF_UP, Decimal

from app.schemas.models import (
    ModelRecord,
    ModelTier,
    ProviderId,
    QualityAssessment,
    VerificationStatus,
)
from app.schemas.optimization import (
    LeverContribution,
    ModelRecommendation,
    OptimizeRequest,
    OptimizeResponse,
    WorkloadBreakdown,
    WorkloadRequest,
)
from app.services.model_registry import get_model_catalogue

ZERO = Decimal("0")
MILLION = Decimal("1000000")
COMMITMENT_DISCOUNT = Decimal("0.20")
CENT = Decimal("0.01")


class CostEngineInputError(ValueError):
    """Raised when a workload cannot be priced from verified registry data."""


def _decimal(value: float | int | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def _round_money(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def _models() -> list[ModelRecord]:
    return [model for provider in get_model_catalogue().providers for model in provider.models]


def _find_model(provider: ProviderId, model_id: str) -> ModelRecord:
    match = next(
        (model for model in _models() if model.provider == provider and model.id == model_id),
        None,
    )
    if match is None:
        raise CostEngineInputError(f"Unknown model '{model_id}' for provider '{provider.value}'.")
    if match.availability != VerificationStatus.VERIFIED:
        raise CostEngineInputError(f"Availability for {match.name} is not verified.")
    return match


def _effective_rates(workload: WorkloadRequest, model: ModelRecord) -> tuple[Decimal, Decimal]:
    pricing = model.pricing
    if pricing.status != VerificationStatus.VERIFIED:
        raise CostEngineInputError(
            f"Pricing for {model.name} is not verified and cannot be used for estimates."
        )
    input_rate = _decimal(pricing.input_usd_per_million)
    output_rate = _decimal(pricing.output_usd_per_million)
    if input_rate is None or output_rate is None:
        raise CostEngineInputError(
            f"Complete input and output prices are unavailable for {model.name}."
        )
    threshold = pricing.context_price_threshold_tokens
    if threshold is not None and workload.average_input_tokens > threshold:
        input_rate = _decimal(pricing.input_over_context_usd_per_million)
        output_rate = _decimal(pricing.output_over_context_usd_per_million)
        if input_rate is None or output_rate is None:
            raise CostEngineInputError(
                f"Long-context pricing for {model.name} is incomplete; manual review required."
            )
    return input_rate, output_rate


def _token_cost(
    workload: WorkloadRequest,
    model: ModelRecord,
    *,
    monthly_requests: Decimal | None = None,
) -> Decimal:
    input_rate, output_rate = _effective_rates(workload, model)
    request_count = monthly_requests or Decimal(workload.monthly_requests)
    input_tokens = request_count * Decimal(workload.average_input_tokens)
    output_tokens = request_count * Decimal(workload.average_output_tokens)
    return (input_tokens * input_rate + output_tokens * output_rate) / MILLION


def _batch_savings(workload: WorkloadRequest, model: ModelRecord) -> tuple[Decimal, str]:
    percentage = workload.batch_eligible_requests_percent / Decimal(100)
    if percentage == ZERO:
        return ZERO, "No batch-eligible requests were provided."
    pricing = model.pricing
    feature = model.features.get("batch")
    batch_input = _decimal(pricing.batch_input_usd_per_million)
    batch_output = _decimal(pricing.batch_output_usd_per_million)
    if (
        pricing.status != VerificationStatus.VERIFIED
        or feature is None
        or feature.status != VerificationStatus.VERIFIED
        or batch_input is None
        or batch_output is None
    ):
        return ZERO, "Batch pricing or model eligibility is not verified; batch is not applied."

    normal = _token_cost(workload, model)
    batch_requests = Decimal(workload.monthly_requests) * percentage
    batch_cost = (
        batch_requests * Decimal(workload.average_input_tokens) * batch_input
        + batch_requests * Decimal(workload.average_output_tokens) * batch_output
    ) / MILLION
    saving = max(ZERO, (normal * percentage) - batch_cost)
    return saving, "Verified batch rates applied only to the declared eligible request share."


def _quality_allowed(assessment: QualityAssessment, preference: str) -> bool:
    if (
        assessment.status
        not in {
            VerificationStatus.VERIFIED,
            VerificationStatus.ENGINEERING_JUDGMENT,
        }
        or assessment.tier is None
    ):
        return False
    allowed = {
        "frontier": {ModelTier.FLAGSHIP},
        "good-enough": {ModelTier.FLAGSHIP, ModelTier.MID_TIER},
        "cheapest-that-works": set(ModelTier),
    }[preference]
    return assessment.tier in allowed


def _eligible_recommendations(
    workload: WorkloadRequest, current: ModelRecord, models: list[ModelRecord]
) -> list[ModelRecommendation]:
    current_cost = _token_cost(workload, current)
    candidates: list[ModelRecommendation] = []
    for model in models:
        if model.id == current.id and model.provider == current.provider:
            continue
        assessment = model.quality_tiers.get(workload.task_type)
        if (
            assessment is None
            or assessment.tier is None
            or not _quality_allowed(assessment, workload.quality_preference.value)
        ):
            continue
        if model.availability != VerificationStatus.VERIFIED:
            continue
        if model.pricing.status != VerificationStatus.VERIFIED:
            continue
        try:
            candidate_cost = _token_cost(workload, model)
        except CostEngineInputError:
            continue
        savings = current_cost - candidate_cost
        if savings <= ZERO:
            continue
        input_rate, output_rate = _effective_rates(workload, model)
        candidates.append(
            ModelRecommendation(
                provider=model.provider,
                model=model.id,
                model_name=model.name,
                tier=assessment.tier.value,
                estimated_monthly_cost_usd=_round_money(candidate_cost),
                monthly_savings_usd=_round_money(savings),
                input_price_usd_per_million=input_rate,
                output_price_usd_per_million=output_rate,
                quality_evidence=assessment.benchmark,
                tradeoffs=[
                    f"{feature_name.replace('_', ' ').title()}: {feature.status.value}"
                    for feature_name, feature in model.features.items()
                ]
                + model.manual_review_notes,
            )
        )
    return sorted(candidates, key=lambda item: item.estimated_monthly_cost_usd)[:3]


def _workload_result(workload: WorkloadRequest, models: list[ModelRecord]) -> WorkloadBreakdown:
    current_model = _find_model(workload.provider, workload.model)
    current_cost = _token_cost(workload, current_model)
    recommendations = _eligible_recommendations(workload, current_model, models)

    # Routing runs before batch and commitment discounts, on disjoint traffic shares.
    routed_model = current_model
    route_saving = ZERO
    if recommendations:
        routed_model = next(
            model
            for model in models
            if model.id == recommendations[0].model
            and model.provider == recommendations[0].provider
        )
        route_saving = current_cost - _token_cost(workload, routed_model)
    routed_cost = current_cost - route_saving

    batch_saving, batch_note = _batch_savings(workload, routed_model)
    batch_share = workload.batch_eligible_requests_percent / Decimal(100)
    committed_share = batch_share if batch_saving > ZERO else ZERO

    # The form has no cache-hit ratio, retention window, or cache creation
    # cadence. Applying a read price alone would overstate savings.
    cache_saving = ZERO
    if workload.repeated_input_prefix_percent > ZERO:
        cache_status = "unsupported"
        cache_note = "Cache hit rate and cache lifetime are not supplied; no cache savings applied."
    else:
        cache_status = "not_applicable"
        cache_note = "No repeated input prefix was declared."

    # The requested 20% commitment assumption applies only to the traffic not
    # assigned to batch, avoiding an unsupported stack of both discounts.
    commitment_saving = routed_cost * (Decimal(1) - committed_share) * COMMITMENT_DISCOUNT
    optimized_cost = max(ZERO, routed_cost - batch_saving - commitment_saving)

    quality = current_model.quality_tiers.get(workload.task_type)
    review = []
    if quality is None or quality.tier is None:
        review.append(
            "Task-specific quality evidence is unverified; no downgrade or routing model qualifies."
        )
    elif quality.status == VerificationStatus.ENGINEERING_JUDGMENT:
        review.append(
            "Routing tiers are provisional engineering judgments based on provider descriptions, "
            "not matched benchmark evaluations. Validate with workload-specific tests."
        )

    levers = [
        LeverContribution(
            name="downgrade_routing",
            monthly_savings_usd=_round_money(route_saving),
            status="applied" if route_saving > ZERO else "unsupported",
            explanation=(
                "Cheapest eligible quality-matched model selected."
                if route_saving > ZERO
                else "No cheaper model has verified quality evidence for this task and preference."
            ),
        ),
        LeverContribution(
            name="caching",
            monthly_savings_usd=_round_money(cache_saving),
            status=cache_status,
            explanation=cache_note,
        ),
        LeverContribution(
            name="batch",
            monthly_savings_usd=_round_money(batch_saving),
            status="applied" if batch_saving > ZERO else "unsupported",
            explanation=batch_note,
        ),
        LeverContribution(
            name="committed_capacity",
            monthly_savings_usd=_round_money(commitment_saving),
            status="assumption_applied" if commitment_saving > ZERO else "no_savings",
            explanation=(
                "Assumed 20% discount applied to non-batch traffic; actual contract eligibility "
                "and terms are not verified."
            ),
        ),
    ]
    total_savings = current_cost - optimized_cost
    return WorkloadBreakdown(
        workload_id=workload.id,
        provider=workload.provider,
        model=workload.model,
        current_monthly_cost_usd=_round_money(current_cost),
        optimized_monthly_cost_usd=_round_money(optimized_cost),
        monthly_savings_usd=_round_money(total_savings),
        annual_savings_usd=_round_money(total_savings * 12),
        recommendations=recommendations,
        levers=levers,
        manual_review=review,
    )


def optimize(request: OptimizeRequest) -> OptimizeResponse:
    """Calculate a deterministic estimate from source-verified catalogue entries."""
    catalogue_models = _models()
    # Validate duplicate workload IDs to keep per-workload results unambiguous.
    ids = [workload.id for workload in request.workloads]
    if len(ids) != len(set(ids)):
        raise CostEngineInputError("Workload IDs must be unique.")
    results = [_workload_result(workload, catalogue_models) for workload in request.workloads]
    current = sum((item.current_monthly_cost_usd for item in results), ZERO)
    optimized = sum((item.optimized_monthly_cost_usd for item in results), ZERO)
    savings = sum((item.monthly_savings_usd for item in results), ZERO)
    lever_names = [lever.name for lever in results[0].levers]
    lever_totals = [
        LeverContribution(
            name=name,
            monthly_savings_usd=sum(
                (
                    next(lever.monthly_savings_usd for lever in result.levers if lever.name == name)
                    for result in results
                ),
                ZERO,
            ),
            status=(
                "applied"
                if any(
                    lever.name == name and lever.status in {"applied", "assumption_applied"}
                    for result in results
                    for lever in result.levers
                )
                else "unsupported"
            ),
            explanation=f"Aggregate {name.replace('_', ' ')} contribution across workloads.",
        )
        for name in lever_names
    ]
    savings_percent = (savings / current * Decimal(100)) if current > ZERO else ZERO
    meterline_savings = optimized * COMMITMENT_DISCOUNT
    after_meterline = optimized - meterline_savings
    return OptimizeResponse(
        monthly_current_cost_usd=current,
        monthly_optimized_cost_usd=optimized,
        monthly_savings_usd=savings,
        annual_savings_usd=_round_money(savings * 12),
        monthly_savings_percent=savings_percent.quantize(Decimal("0.01")),
        meterline_discount_percent=COMMITMENT_DISCOUNT * Decimal(100),
        meterline_monthly_additional_savings_usd=_round_money(meterline_savings),
        meterline_annual_additional_savings_usd=_round_money(meterline_savings * 12),
        monthly_cost_after_meterline_discount_usd=_round_money(after_meterline),
        lever_contributions=lever_totals,
        optimization_order=[
            "Quality-qualified routing or downgrade",
            "Caching review (not applied without hit-rate and lifetime inputs)",
            "Verified batch pricing for the declared eligible request share",
            "Assumed 20% committed capacity discount on remaining traffic",
        ],
        workloads=results,
        assumptions=[
            "Monthly token volume equals requests times supplied average tokens per request.",
            "Batch-eligible requests are assumed to have average token volume like other requests.",
            "DeepSeek uses published peak rates; off-peak savings are not assumed.",
            "The assumed 20% commitment discount applies to non-batch traffic; "
            "this is not a quote.",
            "The separate Meterline scenario applies an additional assumed 20% "
            "to the optimized monthly cost.",
            "Caching needs hit rate, cache lifetime, and write cadence, which are not supplied.",
            "Routing precedes batch; batch and commitment discounts are not stacked "
            "on one request.",
        ],
    )
