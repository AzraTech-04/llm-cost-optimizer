import asyncio
import json
import ssl
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest
from app.api.routes import reports as reports_route
from app.core.config import settings
from app.cost_engine.engine import optimize
from app.main import app
from app.schemas.optimization import OptimizeRequest
from app.schemas.reports import ReportResponse
from app.services import intake_budget
from app.services import reports as report_service
from app.services.intake_budget import BudgetReservation
from fastapi.testclient import TestClient

client = TestClient(app)
REPORT_ID = UUID("d1bd96c4-90e8-43b4-af48-8811bf486e16")
CREATED_AT = datetime(2026, 12, 16, tzinfo=timezone.utc)


def payload() -> dict[str, Any]:
    return {
        "workloads": [
            {
                "id": "report-workload",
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


class FakeReportStore:
    def __init__(self) -> None:
        self.report: ReportResponse | None = None
        self.inputs: list[Any] = []
        self.results: Any = None

    async def create(
        self, workload_inputs: list, calculated_results: Any, version: str
    ) -> ReportResponse:
        self.inputs = workload_inputs
        self.results = calculated_results
        self.report = ReportResponse(
            id=REPORT_ID,
            created_at=CREATED_AT,
            pricing_catalogue_version=version,
            workload_inputs=workload_inputs,
            calculated_results=calculated_results,
        )
        return self.report

    async def get(self, report_id: UUID) -> ReportResponse | None:
        return self.report if self.report and report_id == REPORT_ID else None


@pytest.fixture
def store() -> FakeReportStore:
    value = FakeReportStore()
    app.dependency_overrides[reports_route.get_report_store] = lambda: value
    yield value
    app.dependency_overrides.pop(reports_route.get_report_store, None)


def test_create_report_recalculates_and_persists_server_results(store: FakeReportStore) -> None:
    response = client.post("/api/v1/reports", json=payload())

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == str(REPORT_ID)
    assert body["pricing_catalogue_version"] == "2026-12-20"
    assert body["calculated_results"]["monthly_current_cost_usd"] == "28.00"
    assert store.results.monthly_savings_usd == Decimal("27.64")
    assert len(store.inputs) == 1
    assert store.inputs[0].id == "workload-1"
    assert store.results.workloads[0].workload_id == "workload-1"


def test_create_report_rejects_client_calculated_results(store: FakeReportStore) -> None:
    request_body = payload() | {"calculated_results": {"monthly_savings_usd": "999999"}}

    response = client.post("/api/v1/reports", json=request_body)

    assert response.status_code == 422
    assert store.report is None


def test_create_report_uses_server_model_prices_and_rejects_unknown_model(
    store: FakeReportStore,
) -> None:
    request_body = payload()
    request_body["workloads"][0]["model"] = "client-priced-model"

    response = client.post("/api/v1/reports", json=request_body)

    assert response.status_code == 422
    assert store.report is None


def test_get_report_returns_persisted_public_data_without_lead_fields(
    store: FakeReportStore,
) -> None:
    created = client.post("/api/v1/reports", json=payload())
    response = client.get(f"/api/v1/reports/{REPORT_ID}")

    assert created.status_code == 201
    assert response.status_code == 200
    assert response.json()["workload_inputs"][0]["id"] == "workload-1"
    assert "email" not in response.json()
    assert "lead" not in response.json()


def test_public_report_replaces_personal_data_in_client_workload_ids(
    store: FakeReportStore,
) -> None:
    request_body = payload()
    request_body["workloads"][0]["id"] = "person@example.com"

    response = client.post("/api/v1/reports", json=request_body)

    assert response.status_code == 201
    assert "person@example.com" not in response.text
    assert response.json()["workload_inputs"][0]["id"] == "workload-1"
    assert response.json()["calculated_results"]["workloads"][0]["workload_id"] == "workload-1"


def test_public_report_read_masks_personal_data_in_legacy_workload_ids(
    store: FakeReportStore,
) -> None:
    client.post("/api/v1/reports", json=payload())
    assert store.report is not None
    stored = store.report
    store.report = stored.model_copy(
        update={
            "workload_inputs": [
                stored.workload_inputs[0].model_copy(update={"id": "legacy@example.com"})
            ],
            "calculated_results": stored.calculated_results.model_copy(
                update={
                    "workloads": [
                        stored.calculated_results.workloads[0].model_copy(
                            update={"workload_id": "legacy@example.com"}
                        )
                    ]
                }
            ),
        }
    )

    response = client.get(f"/api/v1/reports/{REPORT_ID}")

    assert response.status_code == 200
    assert "legacy@example.com" not in response.text
    assert response.json()["workload_inputs"][0]["id"] == "workload-1"
    assert response.json()["calculated_results"]["workloads"][0]["workload_id"] == "workload-1"


def test_get_report_returns_404_for_unknown_id(store: FakeReportStore) -> None:
    response = client.get("/api/v1/reports/00000000-0000-0000-0000-000000000001")

    assert response.status_code == 404


def test_report_endpoints_fail_closed_when_database_is_not_configured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(reports_route.settings, "database_url", None)

    response = client.post("/api/v1/reports", json=payload())

    assert response.status_code == 503
    assert response.json()["detail"] == "Report storage is not configured."


def test_reports_migration_separates_leads_and_revokes_browser_roles() -> None:
    migration = (Path(__file__).parents[1] / "migrations" / "002_reports_and_leads.sql").read_text(
        encoding="utf-8"
    )

    assert "CREATE TABLE IF NOT EXISTS reports" in migration
    assert "CREATE TABLE IF NOT EXISTS leads" in migration
    assert "ALTER TABLE reports ENABLE ROW LEVEL SECURITY" in migration
    assert "ALTER TABLE leads ENABLE ROW LEVEL SECURITY" in migration
    assert "FROM PUBLIC, anon, authenticated, service_role" in migration


def test_report_store_uses_tls_and_parameterized_jsonb(monkeypatch: pytest.MonkeyPatch) -> None:
    request = OptimizeRequest.model_validate(payload())
    result = optimize(request)
    returned_row = {
        "id": REPORT_ID,
        "created_at": CREATED_AT,
        "pricing_catalogue_version": "2026-12-20",
        "workload_inputs": json.dumps(payload()["workloads"]),
        "calculated_results": result.model_dump_json(),
    }
    seen: dict[str, Any] = {}

    class Connection:
        async def fetchrow(self, query: str, *parameters: Any) -> Any:
            seen["query"] = query
            seen["parameters"] = parameters
            return returned_row

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        seen["dsn"] = dsn
        seen["connect_options"] = kwargs
        return Connection()

    monkeypatch.setattr(report_service.asyncpg, "connect", connect)

    saved = asyncio.run(
        report_service.PostgresReportStore("postgresql://server-only").create(
            request.workloads, result, "2026-12-20"
        )
    )

    assert saved.calculated_results.monthly_savings_usd == Decimal("27.64")
    assert seen["connect_options"]["ssl"] == "verify-full"
    assert "$1::jsonb" in seen["query"]
    assert "$2::jsonb" in seen["query"]
    assert "client-priced-model" not in seen["query"]


def test_database_ssl_context_uses_explicit_ca_with_full_verification(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requested: dict[str, str] = {}
    expected_context = ssl.create_default_context()

    def create_default_context(*, cafile: str) -> ssl.SSLContext:
        requested["cafile"] = cafile
        return expected_context

    monkeypatch.setattr(settings, "database_ssl_root_cert", "/etc/secrets/supabase-ca.crt")
    monkeypatch.setattr(ssl, "create_default_context", create_default_context)

    context = report_service.database_ssl_context()

    assert context is expected_context
    assert requested["cafile"] == "/etc/secrets/supabase-ca.crt"
    assert context.check_hostname is True
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_report_store_reads_and_validates_persisted_json(monkeypatch: pytest.MonkeyPatch) -> None:
    result = optimize(OptimizeRequest.model_validate(payload()))
    row = {
        "id": REPORT_ID,
        "created_at": CREATED_AT,
        "pricing_catalogue_version": "2026-12-15",
        "workload_inputs": json.dumps(payload()["workloads"]),
        "calculated_results": result.model_dump_json(),
    }

    class Connection:
        async def fetchrow(self, query: str, report_id: UUID) -> Any:
            assert "FROM reports" in query
            assert "WHERE id = $1" in query
            assert report_id == REPORT_ID
            return row

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        return Connection()

    monkeypatch.setattr(report_service.asyncpg, "connect", connect)

    saved = asyncio.run(
        report_service.PostgresReportStore("postgresql://server-only").get(REPORT_ID)
    )

    assert saved is not None
    assert saved.id == REPORT_ID
    assert saved.workload_inputs[0].id == "report-workload"
    assert saved.calculated_results.monthly_current_cost_usd == Decimal("28.00")


def test_report_store_logs_permission_failure_without_exception_message(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    class PermissionFailure(Exception):
        sqlstate = "42501"

    class Connection:
        async def fetchrow(self, query: str, report_id: UUID) -> Any:
            raise PermissionFailure("sensitive query detail")

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        return Connection()

    monkeypatch.setattr(report_service.asyncpg, "connect", connect)

    with pytest.raises(PermissionFailure):
        asyncio.run(report_service.PostgresReportStore("secret-dsn").get(REPORT_ID))

    assert "stage=permissions" in caplog.text
    assert "exception_type=PermissionFailure" in caplog.text
    assert "sqlstate=42501" in caplog.text
    assert "sensitive query detail" not in caplog.text
    assert "secret-dsn" not in caplog.text


def test_report_store_logs_tls_connection_failure_without_exception_message(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    async def connect(dsn: str, **kwargs: Any) -> Any:
        assert kwargs["ssl"] == "verify-full"
        raise ssl.SSLCertVerificationError("sensitive certificate detail")

    monkeypatch.setattr(report_service.asyncpg, "connect", connect)

    with pytest.raises(ssl.SSLCertVerificationError):
        asyncio.run(report_service.PostgresReportStore("secret-dsn")._connect())

    assert "stage=tls" in caplog.text
    assert "exception_type=SSLCertVerificationError" in caplog.text
    assert "sqlstate=none" in caplog.text
    assert "sensitive certificate detail" not in caplog.text
    assert "secret-dsn" not in caplog.text


def test_intake_budget_store_keeps_verified_tls(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    class Connection:
        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        seen["dsn"] = dsn
        seen["connect_options"] = kwargs
        return Connection()

    monkeypatch.setattr(intake_budget.asyncpg, "connect", connect)

    asyncio.run(intake_budget.PostgresIntakeBudgetStore("postgresql://server-only")._connect())

    assert seen["connect_options"]["ssl"] == "verify-full"


def test_persistent_intake_rate_limit_reservation_and_settlement_queries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    queries: list[tuple[str, tuple[Any, ...]]] = []

    class Connection:
        async def execute(self, query: str, *parameters: Any) -> str:
            queries.append((query, parameters))
            return "DELETE 0" if query.lstrip().startswith("DELETE") else "UPDATE 1"

        async def fetchval(self, query: str, *parameters: Any) -> int:
            queries.append((query, parameters))
            return 1

        async def fetchrow(self, query: str, *parameters: Any) -> dict[str, date]:
            queries.append((query, parameters))
            return {"budget_date": date(2026, 12, 16)}

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        return Connection()

    monkeypatch.setattr(intake_budget.asyncpg, "connect", connect)
    store = intake_budget.PostgresIntakeBudgetStore("postgresql://server-only")

    async def exercise() -> None:
        assert await store.allow_ip_request("hmac-address", 10)
        reservation = await store.reserve_daily_budget(Decimal("1.25"))
        assert reservation == BudgetReservation(date(2026, 12, 16), Decimal("1.25"))
        await store.settle_daily_budget(reservation, Decimal("0.50"))

    asyncio.run(exercise())

    sql = "\n".join(query for query, _ in queries)
    assert "ON CONFLICT (ip_hash, hour_bucket)" in sql
    assert "request_count = llm_intake_ip_rate_limit.request_count + 1" in sql
    assert "ON CONFLICT (budget_date)" in sql
    assert "llm_intake_daily_budget.spent_usd" in sql
    assert "EXCLUDED.reserved_usd <= $2" in sql
    assert "SET reserved_usd = reserved_usd - $2" in sql
