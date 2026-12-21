import json
import logging
import ssl
from typing import Any
from uuid import UUID

import asyncpg  # type: ignore[import-untyped]

from app.db import database_ssl_context
from app.schemas.optimization import OptimizeResponse, WorkloadRequest
from app.schemas.reports import ReportResponse

logger = logging.getLogger(__name__)


def _failure_metadata(exc: Exception) -> tuple[str, str | None]:
    """Return safe diagnostic metadata without including exception messages."""
    exception_type = type(exc).__name__
    sqlstate = getattr(exc, "sqlstate", None)
    return exception_type, sqlstate if isinstance(sqlstate, str) else None


def _log_storage_failure(stage: str, exc: Exception) -> None:
    exception_type, sqlstate = _failure_metadata(exc)
    logger.error(
        "Report storage failure stage=%s exception_type=%s sqlstate=%s",
        stage,
        exception_type,
        sqlstate or "none",
    )


def _is_tls_failure(exc: Exception) -> bool:
    current: BaseException | None = exc
    while current is not None:
        name = type(current).__name__.lower()
        if isinstance(current, ssl.SSLError) or "ssl" in name or "tls" in name:
            return True
        current = current.__cause__ or current.__context__
    return False


class PostgresReportStore:
    """Server-only report persistence using verified TLS and parameterized SQL."""

    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    async def _connect(self) -> asyncpg.Connection:
        try:
            return await asyncpg.connect(
                self._database_url, ssl=database_ssl_context(), timeout=3.0
            )
        except Exception as exc:
            if getattr(exc, "sqlstate", None) == "42501":
                stage = "permissions"
            else:
                stage = "tls" if _is_tls_failure(exc) else "connection"
            _log_storage_failure(stage, exc)
            raise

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
            except Exception as exc:
                _log_storage_failure(
                    "permissions" if getattr(exc, "sqlstate", None) == "42501" else "query",
                    exc,
                )
                raise
            if row is None:
                error = RuntimeError("Report insert returned no record.")
                _log_storage_failure("query", error)
                raise error
            try:
                return self._report(row)
            except Exception as exc:
                _log_storage_failure("query", exc)
                raise
        finally:
            await connection.close()

    async def get(self, report_id: UUID) -> ReportResponse | None:
        connection = await self._connect()
        try:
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
            except Exception as exc:
                _log_storage_failure(
                    "permissions" if getattr(exc, "sqlstate", None) == "42501" else "query",
                    exc,
                )
                raise
            if row is None:
                return None
            try:
                return self._report(row)
            except Exception as exc:
                _log_storage_failure("query", exc)
                raise
        finally:
            await connection.close()
