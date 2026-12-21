from datetime import datetime, timezone
from decimal import Decimal
from struct import unpack
from uuid import UUID

import pytest
from app.api.routes import public_reports
from app.api.routes import reports as reports_route
from app.core.config import settings
from app.cost_engine.engine import optimize
from app.main import app
from app.schemas.optimization import OptimizeRequest
from app.schemas.reports import ReportResponse
from app.services.og_image import generate_report_og_png
from fastapi.testclient import TestClient

client = TestClient(app)
REPORT_ID = UUID("d1bd96c4-90e8-43b4-af48-8811bf486e16")
CREATED_AT = datetime(2026, 12, 16, tzinfo=timezone.utc)


def create_report() -> ReportResponse:
    request = OptimizeRequest.model_validate(
        {
            "workloads": [
                {
                    "id": "sample-workload",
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
            ]
        }
    )
    return ReportResponse(
        id=REPORT_ID,
        created_at=CREATED_AT,
        pricing_catalogue_version="2026-12-20",
        workload_inputs=request.workloads,
        calculated_results=optimize(request),
    )


class FakePublicReportStore:
    def __init__(self, report: ReportResponse | None = None) -> None:
        self.report = report or create_report()

    async def get(self, report_id: UUID) -> ReportResponse | None:
        return self.report if report_id == self.report.id else None


@pytest.fixture
def public_report_store(monkeypatch: pytest.MonkeyPatch) -> FakePublicReportStore:
    store = FakePublicReportStore()
    app.dependency_overrides[public_reports.get_public_report_store] = lambda: store
    app.dependency_overrides[reports_route.get_report_store] = lambda: store
    monkeypatch.setattr(settings, "public_app_url", "https://tokenwise.example")
    yield store
    app.dependency_overrides.pop(public_reports.get_public_report_store, None)
    app.dependency_overrides.pop(reports_route.get_report_store, None)


def test_public_report_returns_server_rendered_absolute_social_metadata(
    public_report_store: FakePublicReportStore,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "app_env", "production")

    response = client.get(f"/report/{REPORT_ID}")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert "<title>TokenWise report: $27.64 potential monthly savings</title>" in body
    assert (
        '<meta property="og:title" content="TokenWise report: $27.64 potential monthly savings">'
        in body
    )
    assert '<meta name="twitter:card" content="summary_large_image">' in body
    assert (
        f'<meta property="og:url" content="https://tokenwise.example/report/{REPORT_ID}">' in body
    )
    assert (
        f'<meta property="og:image" content="https://tokenwise.example/api/v1/reports/{REPORT_ID}/og.png">'
        in body
    )
    assert '<meta name="twitter:image" content="https://tokenwise.example/api/v1/reports/' in body
    assert 'src="https://tokenwise.example/assets/tokenwise.js"' in body
    assert "person@example.com" not in body
    assert "Example Inc" not in body
    assert "sample-workload" not in body


def test_invalid_and_missing_public_report_ids_return_noindex_html(
    public_report_store: FakePublicReportStore,
) -> None:
    invalid = client.get("/report/not-a-uuid")
    missing = client.get("/report/00000000-0000-0000-0000-000000000001")

    assert invalid.status_code == 404
    assert missing.status_code == 404
    assert '<meta name="robots" content="noindex,nofollow">' in invalid.text
    assert "TokenWise report not found" in missing.text


def test_public_report_metadata_fails_gracefully_when_storage_is_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "public_app_url", "https://tokenwise.example")
    app.dependency_overrides[public_reports.get_public_report_store] = lambda: None
    try:
        response = client.get(f"/report/{REPORT_ID}")
    finally:
        app.dependency_overrides.pop(public_reports.get_public_report_store, None)

    assert response.status_code == 503
    assert "TokenWise report temporarily unavailable" in response.text
    assert "noindex,nofollow" in response.text


def test_legacy_plural_report_url_redirects_to_canonical_singular_url(
    public_report_store: FakePublicReportStore,
) -> None:
    response = client.get(f"/reports/{REPORT_ID}", follow_redirects=False)

    assert response.status_code == 308
    assert response.headers["location"] == f"https://tokenwise.example/report/{REPORT_ID}"


def test_report_og_image_endpoint_returns_dynamic_png_without_personal_data(
    public_report_store: FakePublicReportStore,
) -> None:
    response = client.get(f"/api/v1/reports/{REPORT_ID}/og.png")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.headers["cache-control"] == "public, max-age=86400"
    assert response.content.startswith(b"\x89PNG\r\n\x1a\n")
    assert unpack(">II", response.content[16:24]) == (1200, 630)
    assert b"person@example.com" not in response.content


def test_og_image_generation_is_valid_and_changes_with_report_savings() -> None:
    lower = generate_report_og_png(Decimal("50.00"), Decimal("12.5"))
    higher = generate_report_og_png(Decimal("500.00"), Decimal("25.0"))

    assert lower.startswith(b"\x89PNG\r\n\x1a\n")
    assert unpack(">II", lower[16:24]) == (1200, 630)
    assert lower != higher
