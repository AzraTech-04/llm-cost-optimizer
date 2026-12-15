from fastapi import APIRouter

from app.schemas.models import ModelCatalogueResponse
from app.services.model_registry import get_model_catalogue

router = APIRouter(prefix="/v1/models", tags=["models"])


@router.get("", response_model=ModelCatalogueResponse)
def list_models() -> ModelCatalogueResponse:
    """Return source-attributed model, pricing, feature, and quality review data."""
    return get_model_catalogue()
