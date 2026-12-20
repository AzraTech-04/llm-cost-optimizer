from dataclasses import dataclass
from datetime import date
from decimal import Decimal

import asyncpg  # type: ignore[import-untyped]

from app.db import database_ssl_context

DAILY_LLM_BUDGET_USD = Decimal("5.00")


@dataclass(frozen=True)
class BudgetReservation:
    budget_date: date
    amount_usd: Decimal


class PostgresIntakeBudgetStore:
    """Shared Postgres rate limiter and atomic daily LLM budget ledger."""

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
                DELETE FROM llm_intake_ip_rate_limit
                WHERE hour_bucket < (
                    date_trunc('hour', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'
                ) - INTERVAL '48 hours'
                """
            )
            result = await connection.fetchval(
                """
                INSERT INTO llm_intake_ip_rate_limit (ip_hash, hour_bucket, request_count)
                VALUES (
                    $1,
                    date_trunc('hour', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC',
                    1
                )
                ON CONFLICT (ip_hash, hour_bucket) DO UPDATE
                SET request_count = llm_intake_ip_rate_limit.request_count + 1
                WHERE llm_intake_ip_rate_limit.request_count < $2
                RETURNING request_count
                """,
                ip_hash,
                limit,
            )
            return result is not None
        finally:
            await connection.close()

    async def reserve_daily_budget(self, amount_usd: Decimal) -> BudgetReservation | None:
        if amount_usd <= 0 or amount_usd > DAILY_LLM_BUDGET_USD:
            return None
        connection = await self._connect()
        try:
            row = await connection.fetchrow(
                """
                INSERT INTO llm_intake_daily_budget (budget_date, reserved_usd, spent_usd)
                VALUES ((now() AT TIME ZONE 'UTC')::date, $1, 0)
                ON CONFLICT (budget_date) DO UPDATE
                SET reserved_usd = llm_intake_daily_budget.reserved_usd + EXCLUDED.reserved_usd
                WHERE llm_intake_daily_budget.spent_usd
                    + llm_intake_daily_budget.reserved_usd
                    + EXCLUDED.reserved_usd <= $2
                RETURNING budget_date
                """,
                amount_usd,
                DAILY_LLM_BUDGET_USD,
            )
            return None if row is None else BudgetReservation(row["budget_date"], amount_usd)
        finally:
            await connection.close()

    async def settle_daily_budget(
        self, reservation: BudgetReservation, actual_cost_usd: Decimal
    ) -> None:
        if actual_cost_usd < 0 or actual_cost_usd > reservation.amount_usd:
            raise ValueError("Actual LLM usage exceeded its reserved budget.")
        connection = await self._connect()
        try:
            result = await connection.execute(
                """
                UPDATE llm_intake_daily_budget
                SET reserved_usd = reserved_usd - $2,
                    spent_usd = spent_usd + $3
                WHERE budget_date = $1 AND reserved_usd >= $2
                """,
                reservation.budget_date,
                reservation.amount_usd,
                actual_cost_usd,
            )
            if result != "UPDATE 1":
                raise RuntimeError("Could not settle the LLM budget reservation.")
        finally:
            await connection.close()
