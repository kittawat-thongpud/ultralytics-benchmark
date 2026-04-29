"""Benchmark report generation use case."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.core.entities.benchmark_job import BenchmarkJob, JobStatus
from src.core.protocols import IJobStore


@dataclass(frozen=True)
class BenchmarkSummary:
    """Immutable summary of benchmark results."""

    total_jobs: int = 0
    completed_jobs: int = 0
    failed_jobs: int = 0
    pending_jobs: int = 0
    running_jobs: int = 0
    average_inference_time_ms: float | None = None
    formats_tested: list[str] = field(default_factory=list)


class ReportGeneratorUseCase:
    """Generates aggregate reports from stored benchmark jobs."""

    def __init__(self, store: IJobStore) -> None:
        self._store = store

    def summary(self) -> BenchmarkSummary:
        """Compute summary statistics across all jobs."""
        jobs = self._store.list_all()
        total = len(jobs)
        completed = sum(1 for j in jobs if j.status == JobStatus.COMPLETED)
        failed = sum(1 for j in jobs if j.status == JobStatus.FAILED)
        pending = sum(1 for j in jobs if j.status == JobStatus.PENDING)
        running = sum(1 for j in jobs if j.status == JobStatus.RUNNING)

        inference_times: list[float] = []
        formats_seen: set[str] = set()
        for job in jobs:
            formats_seen.add(job.format.value)
            if job.result is not None:
                time_val = job.result.get("inference_time_ms")
                if isinstance(time_val, (int, float)):
                    inference_times.append(float(time_val))

        avg_time = (
            sum(inference_times) / len(inference_times)
            if inference_times
            else None
        )

        return BenchmarkSummary(
            total_jobs=total,
            completed_jobs=completed,
            failed_jobs=failed,
            pending_jobs=pending,
            running_jobs=running,
            average_inference_time_ms=avg_time,
            formats_tested=sorted(formats_seen),
        )

    def job_detail(self, job_id: str) -> BenchmarkJob | None:
        """Return full detail for a single job."""
        return self._store.load(job_id)
