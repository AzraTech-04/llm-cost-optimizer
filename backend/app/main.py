from fastapi import FastAPI

from app.api.router import api_router
from app.api.routes.public_reports import router as public_reports_router
from app.core.config import settings

app = FastAPI(title="LLM Cost Optimizer API", version="0.1.0")
app.include_router(api_router, prefix=settings.api_prefix)
app.include_router(public_reports_router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is available."""
    return {"status": "ok"}
