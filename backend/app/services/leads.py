from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

import asyncpg  # type: ignore[import-untyped]

from app.db import database_ssl_context
from app.schemas.leads import CreateLeadRequest


@dataclass(frozen=True)
class StoredLead:
    id: UUID
    created_at: datetime


class PostgresLeadStore:
    """Private lead persistence and atomic per-IP request limiting."""

    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    async def _connect(self) -> asyncpg.Connection:
        return await asyncpg.connect(
            self._database_url, ssl=database_ssl_context(), timeout=3.0
        )

    async def allow_ip_request(self, ip_hash: str, limit: int) -> bool:
        connection = await self._connect()
        try:
            await connection.execute(
                """
                DELETE FROM leads_ip_rate_limit
                WHERE hour_bucket < (
                    date_trunc('hour', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'
                ) - INTERVAL '48 hours'
                """
            )
            count = await connection.fetchval(
                """
                INSERT INTO leads_ip_rate_limit (ip_hash, hour_bucket, request_count)
                VALUES (
                    $1,
                    date_trunc('hour', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC',
                    1
                )
                ON CONFLICT (ip_hash, hour_bucket) DO UPDATE
                SET request_count = leads_ip_rate_limit.request_count + 1
                WHERE leads_ip_rate_limit.request_count < $2
                RETURNING request_count
                """,
                ip_hash,
                limit,
            )
            return count is not None
        finally:
            await connection.close()

    async def create(self, body: CreateLeadRequest) -> tuple[StoredLead, bool] | None:
        connection = await self._connect()
        try:
            report_exists = await connection.fetchval(
                "SELECT EXISTS (SELECT 1 FROM reports WHERE id = $1)", body.report_id
            )
            if not report_exists:
                return None

            spend_band = None if body.monthly_spend_band is None else body.monthly_spend_band.value
            row = await connection.fetchrow(
                """
                INSERT INTO leads (
                    report_id, email, company, role, monthly_spend_band, intent
                )
                VALUES ($1, $2, $3, $4, $5, $6)
                ON CONFLICT (report_id, email, intent) DO NOTHING
                RETURNING id, created_at
                """,
                body.report_id,
                body.email,
                body.company,
                body.role,
                spend_band,
                body.intent.value,
            )
            if row is not None:
                return StoredLead(row["id"], row["created_at"]), True

            existing = await connection.fetchrow(
                """
                SELECT id, created_at
                FROM leads
                WHERE report_id = $1 AND email = $2 AND intent = $3
                """,
                body.report_id,
                body.email,
                body.intent.value,
            )
            if existing is None:
                raise RuntimeError("Lead duplicate could not be retrieved.")
            return StoredLead(existing["id"], existing["created_at"]), False
        finally:
            await connection.close()
