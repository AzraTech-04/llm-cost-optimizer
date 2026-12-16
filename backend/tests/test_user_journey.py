from datetime import datetime, timezone
from uuid import UUID

import pytest
from app.api.routes import leads as leads_route
from app.api.routes import reports as reports_route
from app.core.config import settings
from app.main import app
from app.schemas.leads import CreateLeadRequest, LeadIntent
from app.schemas.optimization import OptimizeResponse, WorkloadRequest
from app.schemas.reports import ReportResponse
from app.services.leads import StoredLead
from fastapi.testclient import TestClient
from pydantic import SecretStr

client = TestClient(app)
REPORT_ID = UUID("d1bd96c4-90e8-43b4-af48-8811bf486e16")
LEAD_ID = UUID("a2403b71-2220-4c7d-a297-50056f3462b4")
CREATED_AT = datetime(2026, 12, 17, tzinfo=timezone.utc)


class JourneyReportStore:
    report: ReportResponse | None = None

    async def create(
        self,
        workload_inputs: list[WorkloadRequest],
        calculated_results: OptimizeResponse,
        pricing_catalogue_version: str,
    ) -> ReportResponse:
        self.report = ReportResponse(
            id=REPORT_ID,
            created_at=CREATED_AT,
            pricing_catalogue_version=pricing_catalogue_version,
            workload_inputs=workload_inputs,
            calculated_results=calculated_results,
        )
        return self.report

    async def get(self, report_id: UUID) -> ReportResponse | None:
        return self.report if report_id == REPORT_ID else None


class JourneyLeadStore:
    async def allow_ip_request(self, ip_hash: str, limit: int) -> bool:
        return True

    async def create(self, body: CreateLeadRequest) -> tuple[StoredLead, bool] | None:
        return StoredLead(LEAD_ID, CREATED_AT), True


class JourneyEmailSender:
    sent: list[tuple[str, UUID, LeadIntent]] = []

    async def send_report_link(self, email: str, report_id: UUID, intent: LeadIntent) -> None:
        self.sent.append((email, report_id, intent))


@pytest.fixture
def journey_stores(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[JourneyReportStore, JourneyEmailSender]:
    report_store = JourneyReportStore()
    email_sender = JourneyEmailSender()
    email_sender.sent = []
    monkeypatch.setattr(settings, "lead_rate_limit_secret", SecretStr("journey-test-secret"))
    app.dependency_overrides[reports_route.get_report_store] = lambda: report_store
    app.dependency_overrides[leads_route.get_lead_store] = JourneyLeadStore
    app.dependency_overrides[leads_route.get_report_email_sender] = lambda: email_sender
    yield report_store, email_sender
    app.dependency_overrides.pop(reports_route.get_report_store, None)
    app.dependency_overrides.pop(leads_route.get_lead_store, None)
    app.dependency_overrides.pop(leads_route.get_report_email_sender, None)


def test_manual_calculation_lead_email_and_public_report_journey(
    journey_stores: tuple[JourneyReportStore, JourneyEmailSender],
) -> None:
    report_store, email_sender = journey_stores

    assert client.get("/health").json() == {"status": "ok"}
    catalogue = client.get("/api/v1/models")
    assert catalogue.status_code == 200
    assert any(provider["id"] == "openai" for provider in catalogue.json()["providers"])

    workload = {
        "id": "manual-entry",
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
    calculation = client.post("/api/v1/optimize", json={"workloads": [workload]})
    assert calculation.status_code == 200
    assert calculation.json()["monthly_current_cost_usd"] == "28.00"

    created = client.post("/api/v1/reports", json={"workloads": [workload]})
    assert created.status_code == 201
    assert created.json()["id"] == str(REPORT_ID)
    assert report_store.report is not None

    lead = client.post(
        "/api/v1/leads",
        json={
            "report_id": str(REPORT_ID),
            "intent": "save_report",
            "email": "person@example.com",
        },
    )
    assert lead.status_code == 200
    assert lead.json()["email_status"] == "sent"
    assert "email" not in lead.json()
    assert email_sender.sent == [("person@example.com", REPORT_ID, LeadIntent.SAVE_REPORT)]

    public_report = client.get(f"/api/v1/reports/{REPORT_ID}")
    assert public_report.status_code == 200
    assert public_report.json()["calculated_results"]["monthly_current_cost_usd"] == "28.00"
    assert "person@example.com" not in public_report.text
