from datetime import date

from app.schemas.models import (
    FeatureEligibility,
    ModelCatalogueResponse,
    ModelPricing,
    ModelRecord,
    ModelTier,
    ProviderCatalogue,
    ProviderId,
    QualityAssessment,
    TaskType,
    TierCoverage,
    VerificationStatus,
)

VERIFIED_ON = date(2026, 12, 20)
MANUAL = VerificationStatus.MANUAL_REVIEW
VERIFIED = VerificationStatus.VERIFIED
SUPPORTED = VerificationStatus.VERIFIED

BENCHMARKS: dict[TaskType, tuple[str, str | None, str]] = {
    TaskType.CHAT: (
        "Chatbot Arena (human preference)",
        "https://lmarena.ai/leaderboard",
        "No comparable result for this exact API model/version was verified.",
    ),
    TaskType.CLASSIFICATION_EXTRACTION: (
        "Task-specific labeled classification/extraction evaluation",
        None,
        "No common benchmark and evaluation set were verified; manual review required.",
    ),
    TaskType.SUMMARISATION: (
        "SummEval / UniSumEval",
        "https://aclanthology.org/2021.tacl-1.24/",
        "No comparable result for this exact API model/version was verified.",
    ),
    TaskType.CODE_GENERATION: (
        "SWE-bench Verified",
        "https://www.swebench.com/verified",
        "Harness-dependent scores are not comparable without a matched run; "
        "manual review required.",
    ),
    TaskType.RAG_QA: (
        "RAGBench (TRACe)",
        "https://arxiv.org/abs/2407.11005",
        "RAG quality depends on the retriever and corpus; "
        "no comparable model-only result was verified.",
    ),
    TaskType.AGENTIC_MULTISTEP: (
        "GAIA",
        "https://arxiv.org/abs/2311.12983",
        "Scores are tool- and scaffold-dependent; no comparable result for this exact API "
        "model/version was verified.",
    ),
}


def _quality_tiers(
    tier: ModelTier, model_id: str, provider_evidence_url: str
) -> dict[TaskType, QualityAssessment]:
    return {
        task: QualityAssessment(
            tier=(
                ModelTier.MID_TIER
                if model_id == "claude-haiku-5-5" and task == TaskType.CLASSIFICATION_EXTRACTION
                else tier
            ),
            status=VerificationStatus.ENGINEERING_JUDGMENT,
            benchmark=f"{benchmark} (candidate source; no matched score assigned)",
            benchmark_url=url,
            evaluation_notes=(
                "Provisional engineering judgment based on provider model-family positioning; "
                f"not a measured score. {notes}"
            ),
            provider_evidence_url=provider_evidence_url,
        )
        for task, (benchmark, url, notes) in BENCHMARKS.items()
    }


def _features(
    *,
    cache: VerificationStatus = MANUAL,
    batch: VerificationStatus = MANUAL,
    tool_calling: VerificationStatus = MANUAL,
    structured_output: VerificationStatus = MANUAL,
    feature_source: str | None = None,
) -> dict[str, FeatureEligibility]:
    return {
        "prompt_caching": FeatureEligibility(
            status=cache,
            evidence_url=feature_source,
            notes="Eligibility is model-specific; see source and review status.",
        ),
        "batch": FeatureEligibility(
            status=batch,
            evidence_url=feature_source,
            notes="Batch API eligibility is model-specific; see source and review status.",
        ),
        "tool_calling": FeatureEligibility(status=tool_calling, evidence_url=feature_source),
        "structured_output": FeatureEligibility(
            status=structured_output, evidence_url=feature_source
        ),
    }


def _model(
    *,
    model_id: str,
    name: str,
    provider: ProviderId,
    provider_name: str,
    tier: ModelTier,
    model_url: str,
    pricing: ModelPricing,
    features: dict[str, FeatureEligibility],
    notes: list[str] | None = None,
    availability: VerificationStatus = VERIFIED,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        name=name,
        provider=provider,
        provider_name=provider_name,
        tier=tier,
        availability=availability,
        model_source_url=model_url,
        verified_on=VERIFIED_ON,
        pricing=pricing,
        features=features,
        quality_tiers=_quality_tiers(tier, model_id, model_url),
        manual_review_notes=notes or [],
    )


def _openai_model(
    model_id: str, name: str, tier: ModelTier, values: tuple[float, ...]
) -> ModelRecord:
    input_price, output_price, cached, write_30m, write_12h, batch_input, batch_output = values
    pricing_url = "https://developers.openai.com/api/docs/pricing"
    model_url = "https://developers.openai.com/api/docs/models/all"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.OPENAI,
        provider_name="OpenAI",
        tier=tier,
        model_url=model_url,
        pricing=ModelPricing(
            input_usd_per_million=input_price,
            output_usd_per_million=output_price,
            context_price_threshold_tokens=272_000,
            cached_input_usd_per_million=cached,
            cache_write_30m_usd_per_million=write_30m,
            cache_write_12h_usd_per_million=write_12h,
            batch_input_usd_per_million=batch_input,
            batch_output_usd_per_million=batch_output,
            batch_discount_percent=50.0,
            status=VERIFIED,
            conditions=[
                "Cache write values are for the provider's 30-minute and 12-hour cache windows."
            ],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(
            cache=SUPPORTED,
            batch=SUPPORTED,
            feature_source=pricing_url,
        ),
    )


def _anthropic_model(
    model_id: str,
    name: str,
    tier: ModelTier,
    input_price: float,
    output_price: float,
    batch_input: float,
    batch_output: float,
    cache_read: float | None,
    *,
    input_over_100k: float | None = None,
    output_over_100k: float | None = None,
) -> ModelRecord:
    pricing_url = "https://platform.claude.com/docs/en/about-claude/pricing"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.ANTHROPIC,
        provider_name="Anthropic",
        tier=tier,
        model_url="https://platform.claude.com/docs/en/about-claude/models/overview",
        pricing=ModelPricing(
            input_usd_per_million=input_price,
            output_usd_per_million=output_price,
            input_over_context_usd_per_million=input_over_100k,
            output_over_context_usd_per_million=output_over_100k,
            context_price_threshold_tokens=100_000 if input_over_100k is not None else None,
            cached_input_usd_per_million=cache_read,
            cache_write_5m_multiplier=1.25,
            cache_write_1h_multiplier=2.0,
            batch_input_usd_per_million=batch_input,
            batch_output_usd_per_million=batch_output,
            batch_discount_percent=50.0,
            status=VERIFIED,
            conditions=[
                "5-minute cache write is 1.25x base input; 1-hour cache write is 2x.",
                "Batch is 50% off input and output token charges.",
                "Haiku prices depend on prompt length; review the full provider schedule "
                "before estimation."
                if input_over_100k is not None
                else "",
            ],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(
            cache=SUPPORTED, batch=SUPPORTED, tool_calling=SUPPORTED, feature_source=pricing_url
        ),
    )


def _google_model(
    model_id: str,
    name: str,
    tier: ModelTier,
    *,
    input_price: float | None,
    output_price: float | None,
    cache_price: float | None = None,
    input_over_200k: float | None = None,
    output_over_200k: float | None = None,
    cache_storage_hourly: float | None = None,
    availability_status: VerificationStatus = VERIFIED,
    price_status: VerificationStatus = MANUAL,
    notes: list[str] | None = None,
) -> ModelRecord:
    pricing_url = "https://ai.google.dev/gemini-api/docs/pricing"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.GOOGLE,
        provider_name="Google Gemini",
        tier=tier,
        model_url="https://ai.google.dev/gemini-api/docs/models",
        pricing=ModelPricing(
            input_usd_per_million=input_price,
            output_usd_per_million=output_price,
            input_over_context_usd_per_million=input_over_200k,
            output_over_context_usd_per_million=output_over_200k,
            context_price_threshold_tokens=200_000 if input_over_200k is not None else None,
            cached_input_usd_per_million=cache_price,
            cache_storage_usd_per_million_per_hour=cache_storage_hourly,
            status=price_status,
            conditions=["Gemini 3.1 Pro Preview standard rates vary above 200K prompt tokens."]
            if input_over_200k is not None
            else [],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(
            cache=SUPPORTED if cache_price is not None else MANUAL,
            feature_source=pricing_url,
        ),
        notes=notes,
    )


def _mistral_model(
    model_id: str,
    name: str,
    tier: ModelTier,
    input_price: float,
    output_price: float,
    cached_input: float | None,
) -> ModelRecord:
    pricing_url = "https://docs.mistral.ai/inference/pricing"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.MISTRAL,
        provider_name="Mistral",
        tier=tier,
        model_url="https://docs.mistral.ai/models",
        pricing=ModelPricing(
            input_usd_per_million=input_price,
            output_usd_per_million=output_price,
            cached_input_usd_per_million=cached_input,
            status=VERIFIED,
            conditions=[
                "A dash in the official cached-input price column is recorded as unavailable, "
                "not zero."
            ]
            if cached_input is None
            else [],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(cache=MANUAL, feature_source=pricing_url),
        notes=["Model-specific batch discount eligibility requires manual verification."],
    )


def _deepseek_model(
    model_id: str,
    name: str,
    tier: ModelTier,
    input_peak: float,
    output_peak: float,
    cache_peak: float,
    input_off_peak: float,
    output_off_peak: float,
    cache_off_peak: float,
) -> ModelRecord:
    pricing_url = "https://api-docs.deepseek.com/quick_start/pricing/"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.DEEPSEEK,
        provider_name="DeepSeek",
        tier=tier,
        model_url=pricing_url,
        pricing=ModelPricing(
            input_usd_per_million=input_peak,
            output_usd_per_million=output_peak,
            input_off_peak_usd_per_million=input_off_peak,
            output_off_peak_usd_per_million=output_off_peak,
            cached_input_usd_per_million=cache_peak,
            cached_input_off_peak_usd_per_million=cache_off_peak,
            status=VERIFIED,
            conditions=[
                "Peak rates shown as primary values; off-peak rates are also recorded. "
                "Provider time schedule is UTC."
            ],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(
            cache=SUPPORTED,
            tool_calling=SUPPORTED,
            structured_output=SUPPORTED,
            feature_source=pricing_url,
        ),
        notes=["No first-party batch discount was verified; batch status requires manual review."],
    )


def _groq_model(model_id: str, name: str, tier: ModelTier) -> ModelRecord:
    pricing_url = "https://console.groq.com/docs/models"
    return _model(
        model_id=model_id,
        name=name,
        provider=ProviderId.GROQ,
        provider_name="Groq (Llama hosted)",
        tier=tier,
        model_url=pricing_url,
        pricing=ModelPricing(
            status=MANUAL,
            batch_input_usd_per_million=None,
            batch_output_usd_per_million=None,
            batch_discount_percent=50.0,
            conditions=[
                "The provider lists synchronous model pricing as Contact Sales; numeric rates "
                "are unavailable publicly."
            ],
            source_url=pricing_url,
            verified_on=VERIFIED_ON,
        ),
        features=_features(
            cache=VerificationStatus.UNSUPPORTED,
            batch=SUPPORTED,
            feature_source="https://console.groq.com/docs/batch",
        ),
        notes=[
            "Pricing needs provider sales confirmation; prompt caching is not listed for these "
            "Llama model IDs."
        ],
        availability=MANUAL,
    )


def get_model_catalogue() -> ModelCatalogueResponse:
    """Return the versioned, source-attributed model registry."""
    openai_models = [
        _openai_model(
            "gpt-6.3-astra",
            "GPT-6.3 Astra",
            ModelTier.FLAGSHIP,
            (8.0, 40.0, 0.4, 10.0, 20.0, 4.0, 20.0),
        ),
        _openai_model(
            "gpt-6.1-terra",
            "GPT-6.1 Terra",
            ModelTier.MID_TIER,
            (1.0, 5.0, 0.05, 1.25, 2.5, 0.5, 2.5),
        ),
        _openai_model(
            "gpt-6-luna",
            "GPT-6 Luna",
            ModelTier.SMALLEST,
            (0.1, 0.5, 0.01, 0.125, 0.25, 0.05, 0.25),
        ),
    ]
    anthropic_models = [
        _anthropic_model(
            "claude-opus-5-5", "Claude Opus 5.5", ModelTier.FLAGSHIP, 4.0, 20.0, 2.0, 10.0, 0.2
        ),
        _anthropic_model(
            "claude-sonnet-5-5", "Claude Sonnet 5.5", ModelTier.MID_TIER, 2.0, 10.0, 1.0, 5.0, 0.1
        ),
        _anthropic_model(
            "claude-haiku-5-5",
            "Claude Haiku 5.5",
            ModelTier.SMALLEST,
            0.1,
            0.5,
            0.05,
            0.25,
            None,
            input_over_100k=0.5,
            output_over_100k=2.5,
        ),
    ]
    google_models = [
        _google_model(
            "gemini-3.1-pro-preview",
            "Gemini 3.1 Pro Preview",
            ModelTier.FLAGSHIP,
            input_price=2.0,
            output_price=12.0,
            cache_price=0.2,
            input_over_200k=4.0,
            output_over_200k=18.0,
            cache_storage_hourly=4.5,
            price_status=VERIFIED,
        ),
        _google_model(
            "gemini-3-flash-preview",
            "Gemini 3 Flash Preview",
            ModelTier.MID_TIER,
            input_price=0.5,
            output_price=3.0,
            cache_price=0.05,
            price_status=VERIFIED,
            notes=["Provider labels this as a legacy preview model; confirm project access."],
        ),
    ]
    mistral_models = [
        _mistral_model("mistral-large-4", "Mistral Large 4", ModelTier.FLAGSHIP, 0.7, 2.1, 0.07),
        _mistral_model("mistral-small-4", "Mistral Small 4", ModelTier.MID_TIER, 0.15, 0.6, None),
        _mistral_model("ministral-3-3b", "Ministral 3 (3B)", ModelTier.SMALLEST, 0.1, 0.1, None),
    ]
    deepseek_models = [
        _deepseek_model(
            "deepseek-v4-pro",
            "DeepSeek V4 Pro",
            ModelTier.FLAGSHIP,
            1.32,
            3.96,
            0.044,
            0.66,
            1.98,
            0.022,
        ),
        _deepseek_model(
            "deepseek-flash",
            "DeepSeek V4.1 Flash 1214",
            ModelTier.MID_TIER,
            0.3,
            1.2,
            0.006,
            0.15,
            0.6,
            0.003,
        ),
    ]
    groq_models = [
        _groq_model("llama-3.3-70b-versatile", "Llama 3.3 70B Versatile", ModelTier.FLAGSHIP),
        _groq_model("llama-3.1-8b-instant", "Llama 3.1 8B Instant", ModelTier.SMALLEST),
    ]

    return ModelCatalogueResponse(
        verified_on=VERIFIED_ON,
        quality_tiers_assigned=True,
        providers=[
            ProviderCatalogue(
                id=ProviderId.OPENAI,
                name="OpenAI",
                models=openai_models,
                tier_coverage=[TierCoverage(tier=tier, status=VERIFIED) for tier in ModelTier],
                source_urls=[
                    "https://developers.openai.com/api/docs/pricing",
                    "https://developers.openai.com/api/docs/models/all",
                ],
            ),
            ProviderCatalogue(
                id=ProviderId.ANTHROPIC,
                name="Anthropic",
                models=anthropic_models,
                tier_coverage=[TierCoverage(tier=tier, status=VERIFIED) for tier in ModelTier],
                source_urls=[
                    "https://platform.claude.com/docs/en/about-claude/pricing",
                    "https://platform.claude.com/docs/en/about-claude/models/overview",
                ],
            ),
            ProviderCatalogue(
                id=ProviderId.GOOGLE,
                name="Google Gemini",
                models=google_models,
                tier_coverage=[
                    TierCoverage(tier=ModelTier.FLAGSHIP, status=VERIFIED),
                    TierCoverage(tier=ModelTier.MID_TIER, status=VERIFIED),
                    TierCoverage(
                        tier=ModelTier.SMALLEST,
                        status=MANUAL,
                        note="No smallest available text model was verified in this pass.",
                    ),
                ],
                source_urls=[
                    "https://ai.google.dev/gemini-api/docs/pricing",
                    "https://ai.google.dev/gemini-api/docs/models",
                ],
            ),
            ProviderCatalogue(
                id=ProviderId.MISTRAL,
                name="Mistral",
                models=mistral_models,
                tier_coverage=[TierCoverage(tier=tier, status=VERIFIED) for tier in ModelTier],
                source_urls=[
                    "https://docs.mistral.ai/inference/pricing",
                    "https://docs.mistral.ai/models",
                ],
            ),
            ProviderCatalogue(
                id=ProviderId.DEEPSEEK,
                name="DeepSeek",
                models=deepseek_models,
                tier_coverage=[
                    TierCoverage(tier=ModelTier.FLAGSHIP, status=VERIFIED),
                    TierCoverage(tier=ModelTier.MID_TIER, status=VERIFIED),
                    TierCoverage(
                        tier=ModelTier.SMALLEST,
                        status=MANUAL,
                        note=(
                            "The official public API model table currently identifies "
                            "two chat models; "
                            "a separate smaller model was not verified."
                        ),
                    ),
                ],
                source_urls=["https://api-docs.deepseek.com/quick_start/pricing/"],
            ),
            ProviderCatalogue(
                id=ProviderId.GROQ,
                name="Groq (Llama hosted)",
                models=groq_models,
                tier_coverage=[
                    TierCoverage(tier=ModelTier.FLAGSHIP, status=VERIFIED),
                    TierCoverage(
                        tier=ModelTier.MID_TIER,
                        status=MANUAL,
                        note="No distinct currently listed mid-tier Llama model was verified.",
                    ),
                    TierCoverage(tier=ModelTier.SMALLEST, status=VERIFIED),
                ],
                source_urls=[
                    "https://console.groq.com/docs/models",
                    "https://console.groq.com/docs/batch",
                    "https://console.groq.com/docs/prompt-caching",
                ],
            ),
        ],
    )
