import json
from typing import Any
from uuid import UUID

import asyncpg  # type: ignore[import-untyped]

from app.schemas.optimization import OptimizeResponse, WorkloadRequest
from app.schemas.reports import ReportResponse


class PostgresReportStore:
    """Server-only report persistence using verified TLS and parameterized SQL."""

    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    async def _connect(self) -> asyncpg.Connection:
        return await asyncpg.connect(self._database_url, ssl="verify-full", timeout=3.0)

    @staticmethod
    def _report(row: Any) -> ReportResponse:
        workload_inputs = row["workload_inputs"]
        calculated_results = row["calculated_results"]
        return ReportResponse(
            id=row["id"],
            created_at=row["created_at"],
            pricing_catalogue_version=row["pricing_catalogue_version"],
            workload_inputs=[
                WorkloadRequest.model_validate(item)
                for item in (
                    json.loads(workload_inputs)
                    if isinstance(workload_inputs, str)
                    else workload_inputs
                )
            ],
            calculated_results=OptimizeResponse.model_validate(
                json.loads(calculated_results)
                if isinstance(calculated_results, str)
                else calculated_results
            ),
        )

    async def create(
        self,
        workload_inputs: list[WorkloadRequest],
        calculated_results: OptimizeResponse,
        pricing_catalogue_version: str,
    ) -> ReportResponse:
        connection = await self._connect()
        try:
            row = await connection.fetchrow(
                """
                INSERT INTO reports (
                    workload_inputs, calculated_results, pricing_catalogue_version
                )
                VALUES ($1::jsonb, $2::jsonb, $3)
                RETURNING id, created_at, pricing_catalogue_version,
                          workload_inputs, calculated_results
                """,
                json.dumps([item.model_dump(mode="json") for item in workload_inputs]),
                calculated_results.model_dump_json(),
                pricing_catalogue_version,
            )
            if row is None:
                raise RuntimeError("Report insert returned no record.")
            return self._report(row)
        finally:
            await connection.close()

    async def get(self, report_id: UUID) -> ReportResponse | None:
        connection = await self._connect()
        try:
            row = await connection.fetchrow(
                """
                SELECT id, created_at, pricing_catalogue_version,
                       workload_inputs, calculated_results
                FROM reports
                WHERE id = $1
                """,
                report_id,
            )
            return None if row is None else self._report(row)
        finally:
            await connection.close()
