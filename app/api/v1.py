from fastapi import APIRouter, HTTPException

from app.api.opportunities import router as opportunities_router
from app.api.patterns import router as patterns_router
from app.api.prediction_markets import router as prediction_markets_router
from app.api.market_data import router as market_data_router
from app.core.orchestrator import enqueue_analysis, enqueue_scan, store
from app.models import AnalysisJob, ScanAcceptedResponse, ScanRequest

router = APIRouter(prefix="/api/v1")
router.include_router(market_data_router)
router.include_router(prediction_markets_router)
router.include_router(opportunities_router)
router.include_router(patterns_router)


@router.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/scan", response_model=ScanAcceptedResponse, status_code=202, tags=["orchestrator"])
async def scan(request: ScanRequest) -> ScanAcceptedResponse:
    return enqueue_scan(request.symbol, request.interval, request.chart_layout_url)


@router.post("/analyze", response_model=ScanAcceptedResponse, status_code=202, tags=["orchestrator"])
async def analyze(request: ScanRequest) -> ScanAcceptedResponse:
    return enqueue_analysis(request.symbol, request.interval, request.chart_layout_url)


@router.get("/jobs/{job_id}", response_model=AnalysisJob, tags=["orchestrator"])
async def get_job(job_id: str) -> AnalysisJob:
    job = store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' was not found.")
    return job
