from decimal import Decimal

import pytest
from app.cost_engine.engine import CostEngineInputError, optimize
from app.main import app
from app.schemas.optimization import OptimizeRequest
from fastapi.testclient import TestClient
from pydantic import ValidationError

client = TestClient(app)


def make_request(**overrides: object) -> OptimizeRequest:
    workload: dict[str, object] = {
        "id": "workload-1",
        "provider": "openai",
        "model": "gpt-6.3-astra",
        "monthly_requests": 1000,
        "average_input_tokens": 1000,
        "average_output_tokens": 500,
        "task_type": "chat",
        "quality_preference": "good-enough",
        "repeated_input_prefix_percent": "0",
        "batch_eligible_requests_percent": "0",
    }
    workload.update(overrides)
    return OptimizeRequest(workloads=[workload])


def test_calculates_baseline_monthly_cost_from_input_and_output_tokens() -> None:
    result = optimize(make_request())

    assert result.monthly_current_cost_usd == Decimal("28.00")
    assert result.workloads[0].current_monthly_cost_usd == Decimal("28.00")


def test_applies_explicit_twenty_percent_commitment_assumption() -> None:
    result = optimize(make_request())

    assert result.monthly_savings_usd == Decimal("5.60")
    assert result.annual_savings_usd == Decimal("67.20")
    assert result.workloads[0].levers[-1].status == "assumption_applied"


def test_meterline_additional_discount_is_reported_separately_from_engine_savings() -> None:
    result = optimize(make_request())

    assert result.monthly_savings_usd == Decimal("5.60")
    assert result.meterline_monthly_additional_savings_usd == Decimal("4.48")
    assert result.monthly_cost_after_meterline_discount_usd == Decimal("17.92")
    assert result.meterline_annual_additional_savings_usd == Decimal("53.76")


def test_batch_and_commitment_savings_apply_to_disjoint_request_shares() -> None:
    result = optimize(make_request(batch_eligible_requests_percent="50"))
    levers = {item.name: item.monthly_savings_usd for item in result.workloads[0].levers}

    assert levers["batch"] == Decimal("7.00")
    assert levers["committed_capacity"] == Decimal("2.80")
    assert result.monthly_optimized_cost_usd == Decimal("18.20")
    assert result.monthly_savings_usd == sum(levers.values())


def test_caching_does_not_claim_savings_without_hit_and_lifetime_inputs() -> None:
    result = optimize(make_request(repeated_input_prefix_percent="80"))
    caching = next(item for item in result.workloads[0].levers if item.name == "caching")

    assert caching.monthly_savings_usd == Decimal("0.00")
    assert caching.status == "unsupported"


def test_batch_discount_is_not_assumed_without_verified_batch_rate() -> None:
    result = optimize(
        make_request(
            provider="mistral",
            model="mistral-large-4",
            batch_eligible_requests_percent="70",
        )
    )
    batch = next(item for item in result.workloads[0].levers if item.name == "batch")

    assert batch.monthly_savings_usd == Decimal("0.00")
    assert batch.status == "unsupported"


def test_unverified_quality_evidence_produces_no_downgrade_or_routing_candidates() -> None:
    workload = optimize(make_request()).workloads[0]

    assert workload.recommendations == []
    assert workload.levers[0].monthly_savings_usd == Decimal("0.00")
    assert workload.manual_review


def test_zero_volume_produces_zero_cost_and_zero_savings() -> None:
    result = optimize(make_request(monthly_requests=0))

    assert result.monthly_current_cost_usd == Decimal("0.00")
    assert result.monthly_optimized_cost_usd == Decimal("0.00")
    assert result.monthly_savings_usd == Decimal("0.00")


def test_rejects_catalogue_model_with_unverified_conditional_pricing() -> None:
    with pytest.raises(CostEngineInputError, match="not verified"):
        optimize(make_request(provider="anthropic", model="claude-haiku-5-5"))


def test_rejects_unknown_model_instead_of_guessing_its_price() -> None:
    with pytest.raises(CostEngineInputError, match="Unknown model"):
        optimize(make_request(model="made-up-model"))


def test_request_schema_rejects_out_of_range_percentage() -> None:
    with pytest.raises(ValidationError):
        make_request(batch_eligible_requests_percent="100.01")


def test_optimize_api_returns_typed_cost_breakdown() -> None:
    response = client.post("/api/v1/optimize", json=make_request().model_dump(mode="json"))

    assert response.status_code == 200
    result = response.json()
    assert result["monthly_current_cost_usd"] == "28.00"
    assert result["workloads"][0]["levers"]


def test_optimize_api_returns_validation_error_for_unknown_model() -> None:
    payload = make_request(model="not-in-catalogue").model_dump(mode="json")
    response = client.post("/api/v1/optimize", json=payload)

    assert response.status_code == 422
    assert "Unknown model" in response.json()["detail"]
