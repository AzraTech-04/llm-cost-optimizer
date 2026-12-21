from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_model_catalogue_contains_six_providers_and_quality_review_status() -> None:
    response = client.get("/api/v1/models")

    assert response.status_code == 200
    catalogue = response.json()
    assert {provider["id"] for provider in catalogue["providers"]} == {
        "openai",
        "anthropic",
        "google",
        "mistral",
        "deepseek",
        "groq",
    }
    assert catalogue["quality_tiers_assigned"] is True
    for provider in catalogue["providers"]:
        for model in provider["models"]:
            assert set(model["quality_tiers"]) == {
                "chat",
                "classification-extraction",
                "summarisation",
                "code-generation",
                "rag-qa",
                "agentic-multistep",
            }
            assert all(
                assessment["status"] == "engineering_judgment"
                and assessment["tier"] is not None
                and assessment["score"] is None
                and assessment["provider_evidence_url"]
                for assessment in model["quality_tiers"].values()
            )


def test_unknown_or_sales_only_prices_are_not_reported_as_zero() -> None:
    catalogue = client.get("/api/v1/models").json()
    providers = {provider["id"]: provider for provider in catalogue["providers"]}
    groq_model = providers["groq"]["models"][0]

    assert groq_model["pricing"]["status"] == "manual_review"
    assert groq_model["pricing"]["input_usd_per_million"] is None
    assert groq_model["pricing"]["output_usd_per_million"] is None
    assert groq_model["availability"] == "manual_review"
