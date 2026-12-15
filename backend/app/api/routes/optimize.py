from fastapi import APIRouter, HTTPException

from app.cost_engine.engine import CostEngineInputError, optimize
from app.schemas.optimization import OptimizeRequest, OptimizeResponse

router = APIRouter(prefix="/v1/optimize", tags=["optimization"])


@router.post("", response_model=OptimizeResponse)
def optimize_workloads(request: OptimizeRequest) -> OptimizeResponse:
    """Calculate costs and eligible savings from verified deterministic data."""
    try:
        return optimize(request)
    except CostEngineInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
