from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.models import (
    AnalysisJob,
    AnalysisRequest,
    JobState,
    OrchestratorStep,
    ScanAcceptedResponse,
)

_PIPELINE_STEPS = [
    "chart_scout",
    "pattern_analyst",
    "confluence_engine",
    "signal_engine",
    "alert_dispatcher",
]


@dataclass(slots=True)
class OrchestratorStore:
    jobs: dict[str, AnalysisJob] = field(default_factory=dict)

    def now(self) -> datetime:
        return datetime.now(timezone.utc)

    def create_job(self, request: AnalysisRequest, endpoint: str) -> AnalysisJob:
        job_id = uuid4().hex
        now = self.now()
        job = AnalysisJob(
            job_id=job_id,
            endpoint=endpoint,
            status=JobState.queued,
            request=request,
            created_at=now,
            updated_at=now,
            pipeline=[
                OrchestratorStep(name=step, status=JobState.queued)
                for step in _PIPELINE_STEPS
            ],
            result={
                "state": "scaffolded",
                "message": "Orchestrator contract is in place; provider execution is pending.",
            },
        )
        self.jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> AnalysisJob | None:
        job = self.jobs.get(job_id)
        return job


store = OrchestratorStore()


def enqueue_scan(symbol: str, interval: str, chart_layout_url: str | None = None) -> ScanAcceptedResponse:
    request = AnalysisRequest(
        symbol=symbol.upper(),
        interval=interval,
        chart_layout_url=chart_layout_url,
    )
    job = store.create_job(request, endpoint="/api/v1/scan")
    return ScanAcceptedResponse(
        job_id=job.job_id,
        status=job.status,
        endpoint=job.endpoint,
        symbol=job.request.symbol,
        interval=job.request.interval,
        queued_steps=[step.name for step in job.pipeline],
    )


def enqueue_analysis(
    symbol: str,
    interval: str,
    chart_layout_url: str | None = None,
) -> ScanAcceptedResponse:
    request = AnalysisRequest(
        symbol=symbol.upper(),
        interval=interval,
        chart_layout_url=chart_layout_url,
    )
    job = store.create_job(request, endpoint="/api/v1/analyze")
    return ScanAcceptedResponse(
        job_id=job.job_id,
        status=job.status,
        endpoint=job.endpoint,
        symbol=job.request.symbol,
        interval=job.request.interval,
        queued_steps=[step.name for step in job.pipeline],
    )
