"""Core protocols (interfaces) — no external imports permitted."""
from __future__ import annotations

from typing import Any, Protocol

from src.core.entities.benchmark_job import BenchmarkJob


class IJobStore(Protocol):
    """Abstract job persistence store."""

    def save(self, job: BenchmarkJob) -> None:
        """Persist a benchmark job."""
        ...

    def load(self, job_id: str) -> BenchmarkJob | None:
        """Retrieve a benchmark job by ID."""
        ...

    def list_all(self) -> list[BenchmarkJob]:
        """Return all stored benchmark jobs."""
        ...


class IQueue(Protocol):
    """Abstract job queue adapter."""

    def enqueue(self, job_id: str) -> None:
        """Add a job ID to the queue."""
        ...

    def dequeue(self) -> str | None:
        """Remove and return the next job ID, or None if empty."""
        ...

    def peek(self) -> str | None:
        """Return the next job ID without removing, or None if empty."""
        ...

    def size(self) -> int:
        """Return the number of queued job IDs."""
        ...


class IJobRunner(Protocol):
    """Abstract benchmark runner."""

    def run(self, job: BenchmarkJob) -> dict[str, Any]:
        """Execute the benchmark and return result data."""
        ...
