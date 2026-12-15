import asyncio
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

import httpx
import pytest
from app.api.routes import leads as leads_route
from app.core.config import settings
from app.main import app
from app.schemas.leads import CreateLeadRequest, LeadIntent
from app.services.leads import PostgresLeadStore, StoredLead
from app.services.resend import RESEND_SEND_URL, ResendEmailSender
from fastapi.testclient import TestClient
from pydantic import SecretStr

client = TestClient(app)
REPORT_ID = UUID("d1bd96c4-90e8-43b4-af48-8811bf486e16")
LEAD_ID = UUID("b122ca0c-ce17-4a79-aa80-eec756217f05")
CREATED_AT = datetime(2026, 12, 16, tzinfo=timezone.utc)


def lead_payload(**overrides: Any) -> dict[str, Any]:
    return {
        "report_id": str(REPORT_ID),
        "intent": "save_report",
        "email": " PERSON@Example.COM ",
        "company": " Example Inc ",
        "role": "Engineering",
        "monthly_spend_band": "1000_to_9999",
        **overrides,
    }


class FakeLeadStore:
    def __init__(
        self, *, allowed: bool = True, result: tuple[StoredLead, bool] | None = None
    ) -> None:
        self.allowed = allowed
        self.result = result or (StoredLead(LEAD_ID, CREATED_AT), True)
        self.ip_hash = ""
        self.limit = 0
        self.body: CreateLeadRequest | None = None

    async def allow_ip_request(self, ip_hash: str, limit: int) -> bool:
        self.ip_hash = ip_hash
        self.limit = limit
        return self.allowed

    async def create(self, body: CreateLeadRequest) -> tuple[StoredLead, bool] | None:
        self.body = body
        return self.result


class FakeEmailSender:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.sent: list[tuple[str, UUID, LeadIntent]] = []

    async def send_report_link(self, email: str, report_id: UUID, intent: LeadIntent) -> None:
        if self.error:
            raise self.error
        self.sent.append((email, report_id, intent))


@pytest.fixture
def lead_services(monkeypatch: pytest.MonkeyPatch):
    store = FakeLeadStore()
    sender = FakeEmailSender()
    monkeypatch.setattr(settings, "lead_rate_limit_secret", SecretStr("lead-test-secret"))
    app.dependency_overrides[leads_route.get_lead_store] = lambda: store
    app.dependency_overrides[leads_route.get_report_email_sender] = lambda: sender
    yield store, sender
    app.dependency_overrides.pop(leads_route.get_lead_store, None)
    app.dependency_overrides.pop(leads_route.get_report_email_sender, None)


def test_lead_is_validated_normalized_stored_and_emails_saved_report(
    lead_services: tuple[FakeLeadStore, FakeEmailSender],
) -> None:
    store, sender = lead_services

    response = client.post("/api/v1/leads", json=lead_payload())

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "created"
    assert body["email_status"] == "sent"
    assert "email" not in body and "company" not in body
    assert store.body is not None
    assert store.body.email == "person@example.com"
    assert store.body.company == "Example Inc"
    assert len(store.ip_hash) == 64 and "testclient" not in store.ip_hash
    assert store.limit == 5
    assert sender.sent == [("person@example.com", REPORT_ID, LeadIntent.SAVE_REPORT)]


@pytest.mark.parametrize(
    ("intent_value", "expected_intent"),
    [
        ("meterline_call", LeadIntent.METERLINE_CALL),
        ("price_drop_alert", LeadIntent.PRICE_DROP_ALERT),
    ],
)
def test_cta_intent_is_preserved_in_lead_and_email(
    lead_services: tuple[FakeLeadStore, FakeEmailSender],
    intent_value: str,
    expected_intent: LeadIntent,
) -> None:
    store, sender = lead_services

    response = client.post("/api/v1/leads", json=lead_payload(intent=intent_value))

    assert response.status_code == 200
    assert store.body is not None and store.body.intent == expected_intent
    assert sender.sent[0][2] == expected_intent


def test_duplicate_lead_is_idempotent_and_does_not_resend_email(
    lead_services: tuple[FakeLeadStore, FakeEmailSender],
) -> None:
    store, sender = lead_services
    store.result = (StoredLead(LEAD_ID, CREATED_AT), False)

    response = client.post("/api/v1/leads", json=lead_payload())

    assert response.status_code == 200
    assert response.json()["status"] == "duplicate"
    assert response.json()["email_status"] == "not_attempted"
    assert sender.sent == []


def test_resend_failure_keeps_lead_saved_and_reports_email_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = FakeLeadStore()
    sender = FakeEmailSender(error=TimeoutError("provider timeout"))
    monkeypatch.setattr(settings, "lead_rate_limit_secret", SecretStr("lead-test-secret"))
    app.dependency_overrides[leads_route.get_lead_store] = lambda: store
    app.dependency_overrides[leads_route.get_report_email_sender] = lambda: sender
    try:
        response = client.post("/api/v1/leads", json=lead_payload())
    finally:
        app.dependency_overrides.pop(leads_route.get_lead_store, None)
        app.dependency_overrides.pop(leads_route.get_report_email_sender, None)

    assert store.body is not None
    assert response.status_code == 200
    assert response.json()["status"] == "created"
    assert response.json()["email_status"] == "failed"


def test_missing_resend_configuration_stores_lead_without_claiming_email_sent(
    lead_services: tuple[FakeLeadStore, FakeEmailSender],
) -> None:
    store, _ = lead_services
    app.dependency_overrides[leads_route.get_report_email_sender] = lambda: None
    try:
        response = client.post("/api/v1/leads", json=lead_payload())
    finally:
        app.dependency_overrides.pop(leads_route.get_report_email_sender, None)

    assert store.body is not None
    assert response.status_code == 200
    assert response.json()["email_status"] == "not_configured"


def test_lead_rate_limit_denial_prevents_storage_and_email(
    lead_services: tuple[FakeLeadStore, FakeEmailSender],
) -> None:
    store, sender = lead_services
    store.allowed = False

    response = client.post("/api/v1/leads", json=lead_payload())

    assert response.status_code == 429
    assert store.body is None
    assert sender.sent == []


@pytest.mark.parametrize("email", ["", "not-an-email", "x@@example.com", "user@invalid"])
def test_invalid_email_is_rejected(email: str, lead_services: Any) -> None:
    response = client.post("/api/v1/leads", json=lead_payload(email=email))

    assert response.status_code == 422


def test_missing_email_is_rejected(lead_services: Any) -> None:
    request = lead_payload()
    request.pop("email")

    response = client.post("/api/v1/leads", json=request)

    assert response.status_code == 422


def test_empty_resend_api_key_is_treated_as_unconfigured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "resend_api_key", SecretStr(""))
    monkeypatch.setattr(settings, "resend_from_email", "TokenWise <reports@example.com>")
    monkeypatch.setattr(settings, "public_app_url", "https://tokenwise.example")

    assert leads_route.get_report_email_sender() is None


def test_resend_sends_report_url_using_backend_credentials() -> None:
    seen: dict[str, Any] = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["authorization"] = request.headers.get("Authorization")
        seen["body"] = request.read().decode("utf-8")
        return httpx.Response(200, json={"id": "email-id"})

    async def run() -> None:
        sender = ResendEmailSender(
            "test-resend-key",
            "TokenWise <reports@example.com>",
            "https://tokenwise.example",
            transport=httpx.MockTransport(handler),
        )
        await sender.send_report_link("person@example.com", REPORT_ID, LeadIntent.SAVE_REPORT)

    asyncio.run(run())

    assert seen["url"] == RESEND_SEND_URL
    assert seen["authorization"] == "Bearer test-resend-key"
    assert "https://tokenwise.example/report/" + str(REPORT_ID) in seen["body"]


def test_resend_rejects_non_absolute_or_credentialed_report_base_urls() -> None:
    with pytest.raises(ValueError):
        ResendEmailSender("test-key", "reports@example.com", "javascript:alert(1)")
    with pytest.raises(ValueError):
        ResendEmailSender("test-key", "reports@example.com", "https://user:pass@example.com")
    with pytest.raises(ValueError):
        ResendEmailSender("test-key", "reports@example.com", "https://example.com/?token=secret")


def test_lead_store_uses_tls_and_atomic_unique_insert(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    class Connection:
        async def fetchval(self, query: str, *parameters: Any) -> bool:
            return True

        async def fetchrow(self, query: str, *parameters: Any) -> Any:
            seen["query"] = query
            seen["parameters"] = parameters
            return {"id": LEAD_ID, "created_at": CREATED_AT}

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        seen["dsn"] = dsn
        seen["connect_options"] = kwargs
        return Connection()

    monkeypatch.setattr("app.services.leads.asyncpg.connect", connect)
    request = CreateLeadRequest.model_validate(lead_payload())
    saved, is_new = asyncio.run(PostgresLeadStore("postgresql://server-only").create(request))

    assert saved.id == LEAD_ID and is_new
    assert seen["connect_options"]["ssl"] == "verify-full"
    assert "ON CONFLICT (report_id, email, intent) DO NOTHING" in seen["query"]
    assert seen["parameters"][1] == "person@example.com"


def test_lead_store_returns_existing_row_after_concurrent_duplicate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    statements: list[str] = []

    class Connection:
        async def fetchval(self, query: str, *parameters: Any) -> bool:
            return True

        async def fetchrow(self, query: str, *parameters: Any) -> Any:
            statements.append(query)
            return (
                None
                if query.lstrip().startswith("INSERT")
                else {"id": LEAD_ID, "created_at": CREATED_AT}
            )

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        return Connection()

    monkeypatch.setattr("app.services.leads.asyncpg.connect", connect)
    request = CreateLeadRequest.model_validate(lead_payload())
    saved, is_new = asyncio.run(PostgresLeadStore("postgresql://server-only").create(request))

    assert saved.id == LEAD_ID
    assert not is_new
    assert any("ON CONFLICT (report_id, email, intent)" in statement for statement in statements)
    assert any("SELECT id, created_at" in statement for statement in statements)


def test_lead_store_uses_atomic_hourly_ip_counter(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    class Connection:
        async def execute(self, query: str, *parameters: Any) -> str:
            return "DELETE 0"

        async def fetchval(self, query: str, *parameters: Any) -> int:
            seen["query"] = query
            seen["parameters"] = parameters
            return 1

        async def close(self) -> None:
            return None

    async def connect(dsn: str, **kwargs: Any) -> Connection:
        return Connection()

    monkeypatch.setattr("app.services.leads.asyncpg.connect", connect)
    allowed = asyncio.run(PostgresLeadStore("postgresql://server-only").allow_ip_request("hash", 5))

    assert allowed
    assert "ON CONFLICT (ip_hash, hour_bucket)" in seen["query"]
    assert "request_count = leads_ip_rate_limit.request_count + 1" in seen["query"]
    assert seen["parameters"] == ("hash", 5)


def test_lead_migration_has_private_storage_and_persistent_ip_limiter() -> None:
    from pathlib import Path

    migration = (Path(__file__).parents[1] / "migrations" / "003_lead_capture.sql").read_text(
        encoding="utf-8"
    )

    assert "leads_report_email_intent_unique" in migration
    assert "CREATE TABLE IF NOT EXISTS leads_ip_rate_limit" in migration
    assert "ALTER TABLE leads_ip_rate_limit ENABLE ROW LEVEL SECURITY" in migration
    assert "'meterline_call'" in migration and "'price_drop_alert'" in migration
