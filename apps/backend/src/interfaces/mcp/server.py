"""Auto-register MCP server endpoints from api_meta.json schema."""
from __future__ import annotations

import json
import logging
from pathlib import Path

from fastapi import APIRouter, FastAPI, Request, HTTPException

from src.core.config import Config
from src.core.entities.benchmark_job import BenchmarkJob
from src.interfaces.schema.api_meta import ApiEndpointMeta, ApiMeta
from src.interfaces.schema.models import (
    SubmitBenchmarkRequest,
    SubmitBenchmarkResponse,
    JobStatusResponse,
    JobListResponse,
    BenchmarkSummaryResponse,
)
from src.usecases.benchmark_queue import BenchmarkQueueUseCase
from src.usecases.report_generator import ReportGeneratorUseCase

logger = logging.getLogger(__name__)


def _load_api_meta(config: Config) -> ApiMeta:
    """Load api_meta.json from shared-schema or fallback to inline defaults."""
    candidate = (
        Path(__file__).resolve().parents[4]
        / "packages"
        / "shared-schema"
        / "schema"
        / "api_meta.json"
    )
    if candidate.exists():
        content = json.loads(candidate.read_text(encoding="utf-8"))
        return ApiMeta(**content)
    logger.warning("api_meta.json not found; using fallback defaults for MCP.")
    return ApiMeta(
        endpoints=[
            ApiEndpointMeta(
                name="submit_benchmark",
                path="/benchmark/submit",
                method="POST",
                summary="Submit a new benchmark job via MCP",
            ),
            ApiEndpointMeta(
                name="get_job_status",
                path="/benchmark/status/{job_id}",
                method="GET",
                summary="Retrieve benchmark job status via MCP",
            ),
            ApiEndpointMeta(
                name="list_jobs",
                path="/benchmark/jobs",
                method="GET",
                summary="List all benchmark jobs via MCP",
            ),
            ApiEndpointMeta(
                name="get_summary",
                path="/benchmark/summary",
                method="GET",
                summary="Get benchmark summary via MCP",
            ),
        ]
    )


def _job_to_response(job: BenchmarkJob) -> JobStatusResponse:
    """Convert domain entity to MCP response model."""
    return JobStatusResponse(
        job_id=job.job_id,
        status=job.status.value,
        model_path=job.model_path,
        format=job.format.value,
        dataset_path=job.dataset_path,
        confidence_threshold=job.confidence_threshold,
        iou_threshold=job.iou_threshold,
        batch_size=job.batch_size,
        result=job.result,
        error_message=job.error_message,
    )


def register_mcp(app: FastAPI, config: Config) -> None:
    """Register auto-generated MCP tool routes from schema."""
    meta = _load_api_meta(config)
    router = APIRouter(prefix=meta.mcp_prefix or config.mcp_prefix)

    # POST /mcp/benchmark/submit
    @router.post("/benchmark/submit", response_model=SubmitBenchmarkResponse)
    async def mcp_submit_benchmark(request: Request, body: SubmitBenchmarkRequest) -> SubmitBenchmarkResponse:
        uc: BenchmarkQueueUseCase = request.app.state.benchmark_uc
        job = uc.submit(
            model_path=body.model_path,
            format=body.format,
            dataset_path=body.dataset_path,
            confidence_threshold=body.confidence_threshold,
            iou_threshold=body.iou_threshold,
            batch_size=body.batch_size,
        )
        return SubmitBenchmarkResponse(job_id=job.job_id, status=job.status.value)

    # GET /mcp/benchmark/status/{job_id}
    @router.get("/benchmark/status/{job_id}", response_model=JobStatusResponse)
    async def mcp_get_job_status(request: Request, job_id: str) -> JobStatusResponse:
        uc: BenchmarkQueueUseCase = request.app.state.benchmark_uc
        job = uc.get_job(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        return _job_to_response(job)

    # GET /mcp/benchmark/jobs
    @router.get("/benchmark/jobs", response_model=JobListResponse)
    async def mcp_list_jobs(request: Request) -> JobListResponse:
        uc: BenchmarkQueueUseCase = request.app.state.benchmark_uc
        jobs = uc.list_jobs()
        return JobListResponse(jobs=[_job_to_response(j) for j in jobs])

    # GET /mcp/benchmark/summary
    @router.get("/benchmark/summary", response_model=BenchmarkSummaryResponse)
    async def mcp_get_summary(request: Request) -> BenchmarkSummaryResponse:
        uc: ReportGeneratorUseCase = request.app.state.report_uc
        summary = uc.summary()
        return BenchmarkSummaryResponse(
            total_jobs=summary.total_jobs,
            completed_jobs=summary.completed_jobs,
            failed_jobs=summary.failed_jobs,
            pending_jobs=summary.pending_jobs,
            running_jobs=summary.running_jobs,
            average_inference_time_ms=summary.average_inference_time_ms,
            formats_tested=summary.formats_tested,
        )

    app.include_router(router)
    logger.info("Registered MCP routes from schema (%d endpoints)", len(meta.endpoints))
