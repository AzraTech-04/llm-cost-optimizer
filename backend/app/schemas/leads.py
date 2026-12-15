import re
from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LeadIntent(str, Enum):
    SAVE_REPORT = "save_report"
    METERLINE_CALL = "meterline_call"
    PRICE_DROP_ALERT = "price_drop_alert"


class MonthlySpendBand(str, Enum):
    UNDER_100 = "under_100"
    FROM_100_TO_999 = "100_to_999"
    FROM_1000_TO_9999 = "1000_to_9999"
    AT_LEAST_10000 = "10000_plus"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class CreateLeadRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_id: UUID
    intent: LeadIntent
    email: str = Field(min_length=3, max_length=320)
    company: str | None = Field(default=None, max_length=200)
    role: str | None = Field(default=None, max_length=120)
    monthly_spend_band: MonthlySpendBand | None = None

    @field_validator("email")
    @classmethod
    def validate_and_normalize_email(cls, value: str) -> str:
        normalized = value.strip().casefold()
        if (
            len(normalized) > 320
            or normalized.count("@") != 1
            or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized)
        ):
            raise ValueError("Enter a valid email address.")
        local, domain = normalized.split("@", 1)
        labels = domain.split(".")
        if (
            len(local) > 64
            or ".." in local
            or any(not label or label.startswith("-") or label.endswith("-") for label in labels)
        ):
            raise ValueError("Enter a valid email address.")
        return normalized

    @field_validator("company", "role")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class LeadCreationStatus(str, Enum):
    CREATED = "created"
    DUPLICATE = "duplicate"


class LeadEmailStatus(str, Enum):
    SENT = "sent"
    FAILED = "failed"
    NOT_CONFIGURED = "not_configured"
    NOT_ATTEMPTED = "not_attempted"


class LeadResponse(BaseModel):
    id: UUID
    created_at: datetime
    status: LeadCreationStatus
    email_status: LeadEmailStatus
