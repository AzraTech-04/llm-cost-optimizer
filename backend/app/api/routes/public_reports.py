import html
from decimal import Decimal
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.config import settings
from app.schemas.reports import ReportResponse
from app.services.reports import PostgresReportStore

router = APIRouter(include_in_schema=False)


def get_public_report_store() -> PostgresReportStore | None:
    if settings.database_url is None:
        return None
    return PostgresReportStore(settings.database_url.get_secret_value())


def _base_url() -> str | None:
    if settings.public_app_url is None:
        return None
    value = settings.public_app_url.strip().rstrip("/")
    parsed = urlsplit(value)
    if (
        parsed.scheme not in {"https", "http"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        return None
    try:
        _validated_port = parsed.port
    except ValueError:
        return None
    return value


def _html_shell(
    *,
    title: str,
    description: str,
    public_url: str | None,
    image_url: str | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    safe_title = html.escape(title, quote=True)
    safe_description = html.escape(description, quote=True)
    public_meta = ""
    if public_url is not None:
        escaped_url = html.escape(public_url, quote=True)
        public_meta = f'<link rel="canonical" href="{escaped_url}">'
        public_meta += f'<meta property="og:url" content="{escaped_url}">'
    if image_url is not None:
        escaped_image = html.escape(image_url, quote=True)
        public_meta += (
            f'<meta property="og:image" content="{escaped_image}">'
            '<meta property="og:image:type" content="image/png">'
            '<meta property="og:image:width" content="1200">'
            '<meta property="og:image:height" content="630">'
            '<meta property="og:image:alt" content="TokenWise report savings summary">'
            f'<meta name="twitter:image" content="{escaped_image}">'
            '<meta name="twitter:image:alt" content="TokenWise report savings summary">'
        )
    if settings.app_env == "development":
        script_url = (
            f"{settings.public_app_url.rstrip('/')}/src/main.tsx"
            if settings.public_app_url
            else "/src/main.tsx"
        )
        stylesheet = ""
    else:
        base = settings.public_app_url.rstrip("/") if settings.public_app_url else ""
        script_url = f"{base}/assets/tokenwise.js"
        stylesheet = (
            f'<link rel="stylesheet" href="{html.escape(base, quote=True)}/assets/tokenwise.css">'
        )
    script = html.escape(script_url, quote=True)
    robots = "index,follow" if status_code == 200 else "noindex,nofollow"
    document = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="{robots}">
<meta name="description" content="{safe_description}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="TokenWise">
<meta property="og:title" content="{safe_title}">
<meta property="og:description" content="{safe_description}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{safe_title}">
<meta name="twitter:description" content="{safe_description}">
{public_meta}{stylesheet}<title>{safe_title}</title></head>
<body><div id="root"><main><p>{safe_title}</p><p>{safe_description}</p></main></div>
<script type="module" crossorigin src="{script}"></script></body></html>"""
    return HTMLResponse(document, status_code=status_code)


def _report_title(monthly_savings: Decimal) -> tuple[str, str]:
    savings = f"${monthly_savings:,.2f}"
    return (
        f"TokenWise report: {savings} potential monthly savings",
        f"Explore a TokenWise report showing {savings} in potential monthly LLM savings.",
    )


def _report_html(report: ReportResponse, base_url: str) -> HTMLResponse:
    report_url = f"{base_url}/report/{report.id}"
    image_url = f"{base_url}/api/v1/reports/{report.id}/og.png"
    title, description = _report_title(report.calculated_results.monthly_savings_usd)
    return _html_shell(
        title=title,
        description=description,
        public_url=report_url,
        image_url=image_url,
    )


async def _load_report(
    report_id_value: str, store: PostgresReportStore | None
) -> ReportResponse | None:
    try:
        report_id = UUID(report_id_value)
    except ValueError:
        return None
    if store is None:
        raise RuntimeError("Report storage is not configured.")
    return await store.get(report_id)


@router.get("/report/{report_id}", response_class=HTMLResponse)
async def public_report_page(
    report_id: str,
    store: PostgresReportStore | None = Depends(get_public_report_store),  # noqa: B008
) -> HTMLResponse:
    """Serve report metadata in initial HTML for social crawlers and browsers."""
    base_url = _base_url()
    if base_url is None:
        return _html_shell(
            title="TokenWise report unavailable",
            description="Public report URLs are not configured.",
            public_url=None,
            status_code=503,
        )
    try:
        report = await _load_report(report_id, store)
    except Exception:
        return _html_shell(
            title="TokenWise report temporarily unavailable",
            description="This report could not be loaded right now. Please try again later.",
            public_url=f"{base_url}/report/{html.escape(report_id, quote=True)}",
            status_code=503,
        )
    if report is None:
        return _html_shell(
            title="TokenWise report not found",
            description="This report ID is invalid or the report is no longer available.",
            public_url=None,
            status_code=404,
        )
    return _report_html(report, base_url)


@router.get("/reports/{report_id}", response_class=RedirectResponse)
async def legacy_report_page(report_id: str) -> RedirectResponse:
    """Keep previously issued plural report URLs working through canonical redirect."""
    try:
        canonical_id = UUID(report_id)
    except ValueError:
        return RedirectResponse("/report/invalid", status_code=308)
    base_url = _base_url()
    target = f"{base_url}/report/{canonical_id}" if base_url else f"/report/{canonical_id}"
    return RedirectResponse(target, status_code=308)
