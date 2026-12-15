import hashlib
import hmac
from typing import Protocol
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request

from app.core.config import settings
from app.schemas.leads import (
    CreateLeadRequest,
    LeadCreationStatus,
    LeadEmailStatus,
    LeadIntent,
    LeadResponse,
)
from app.services.leads import PostgresLeadStore, StoredLead
from app.services.resend import ResendEmailSender

router = APIRouter(prefix="/v1/leads", tags=["leads"])


class LeadStore(Protocol):
    async def allow_ip_request(self, ip_hash: str, limit: int) -> bool: ...

    async def create(self, body: CreateLeadRequest) -> tuple[StoredLead, bool] | None: ...


class ReportEmailSender(Protocol):
    async def send_report_link(self, email: str, report_id: UUID, intent: LeadIntent) -> None: ...


def get_lead_store() -> PostgresLeadStore:
    if settings.database_url is None:
        raise HTTPException(status_code=503, detail="Lead storage is not configured.")
    return PostgresLeadStore(settings.database_url.get_secret_value())


def get_report_email_sender() -> ResendEmailSender | None:
    api_key = (
        settings.resend_api_key.get_secret_value().strip()
        if settings.resend_api_key is not None
        else ""
    )
    if (
        not api_key
        or settings.resend_from_email is None
        or not settings.resend_from_email.strip()
        or settings.public_app_url is None
        or not settings.public_app_url.strip()
    ):
        return None
    try:
        return ResendEmailSender(
            api_key,
            settings.resend_from_email,
            settings.public_app_url,
        )
    except ValueError:
        return None


@router.post("", response_model=LeadResponse)
async def create_lead(
    body: CreateLeadRequest,
    request: Request,
    store: LeadStore = Depends(get_lead_store),  # noqa: B008
    email_sender: ReportEmailSender | None = Depends(get_report_email_sender),  # noqa: B008
) -> LeadResponse:
    """Rate-limit and store a private lead; email the public report URL best-effort."""
    secret = settings.lead_rate_limit_secret
    client_ip = request.client.host if request.client is not None else None
    if secret is None or client_ip is None:
        raise HTTPException(status_code=503, detail="Lead request controls are not configured.")

    ip_hash = hmac.new(
        secret.get_secret_value().encode("utf-8"), client_ip.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    try:
        allowed = await store.allow_ip_request(ip_hash, settings.lead_rate_limit_per_hour)
    except Exception as exc:
        raise HTTPException(
            status_code=503, detail="Lead request controls are unavailable."
        ) from exc
    if not allowed:
        raise HTTPException(
            status_code=429, detail="Too many lead requests. Please try again later."
        )

    try:
        created = await store.create(body)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Lead storage is unavailable.") from exc
    if created is None:
        raise HTTPException(status_code=404, detail="Report not found.")

    lead, is_new = created
    email_status = LeadEmailStatus.NOT_ATTEMPTED
    if is_new:
        if email_sender is None:
            email_status = LeadEmailStatus.NOT_CONFIGURED
        else:
            try:
                await email_sender.send_report_link(body.email, body.report_id, body.intent)
                email_status = LeadEmailStatus.SENT
            except Exception:
                email_status = LeadEmailStatus.FAILED

    return LeadResponse(
        id=lead.id,
        created_at=lead.created_at,
        status=LeadCreationStatus.CREATED if is_new else LeadCreationStatus.DUPLICATE,
        email_status=email_status,
    )
