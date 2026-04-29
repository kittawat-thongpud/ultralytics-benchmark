"""Benchmark job submission and queue orchestration use case."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from src.core.config import Config
from src.core.constants import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_IOU_THRESHOLD,
    JOB_STATUS_PENDING,
    JOB_STATUS_QUEUED,
    MAX_BATCH_SIZE,
)
from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.core.protocols import IJobStore, IQueue

logger = logging.getLogger(__name__)


def _sanitize_format(fmt: str) -> str:
    """Normalize model format string."""
    return fmt.lower().strip()


def _validate_format(fmt: str, supported: list[str]) -> str:
    """Return normalized format if supported, else raise ValueError."""
    normalized = _sanitize_format(fmt)
    if normalized not in supported:
        raise ValueError(
            f"Unsupported format '{fmt}'. "
            f"Supported: {', '.join(supported)}"
        )
    return normalized


def _clamp_batch_size(value: int, max_size: int) -> int:
    """Clamp batch size to valid range [1, max_size]."""
    if value < 1:
        return 1
    if value > max_size:
        return max_size
    return value


class BenchmarkQueueUseCase:
    """Orchestrates benchmark job submission and queuing."""

    def __init__(
        self,
        config: Config,
        store: IJobStore,
        queue: IQueue,
    ) -> None:
        self._config = config
        self._store = store
        self._queue = queue

    def submit(
        self,
        model_path: str,
        format: str,
        dataset_path: str,
        confidence_threshold: float | None = None,
        iou_threshold: float | None = None,
        batch_size: int | None = None,
    ) -> BenchmarkJob:
        """Create, persist, and queue a new benchmark job."""
        normalized_fmt = _validate_format(
            format, self._config.supported_formats
        )

        job_id = str(uuid.uuid4())
        job = BenchmarkJob(
            job_id=job_id,
            model_path=model_path,
            format=ModelFormat(normalized_fmt),
            dataset_path=dataset_path,
            confidence_threshold=(
                confidence_threshold
                if confidence_threshold is not None
                else self._config.default_confidence_threshold
            ),
            iou_threshold=(
                iou_threshold
                if iou_threshold is not None
                else self._config.default_iou_threshold
            ),
            batch_size=_clamp_batch_size(
                batch_size if batch_size is not None else 1,
                min(self._config.max_batch_size, MAX_BATCH_SIZE),
            ),
            status=JobStatus.PENDING,
        )

        self._store.save(job)
        logger.info("Job %s saved (status=%s)", job.job_id, job.status.value)

        updated = job.with_status(JobStatus.QUEUED)
        self._store.save(updated)
        self._queue.enqueue(updated.job_id)
        logger.info("Job %s queued (queue_size=%d)", updated.job_id, self._queue.size())

        return updated

    def get_job(self, job_id: str) -> BenchmarkJob | None:
        """Retrieve a job by ID."""
        return self._store.load(job_id)

    def list_jobs(self) -> list[BenchmarkJob]:
        """Return all stored jobs."""
        return self._store.list_all()

    def next_queued_job(self) -> BenchmarkJob | None:
        """Return the next pending job from the queue, or None."""
        job_id = self._queue.dequeue()
        if job_id is None:
            return None
        job = self._store.load(job_id)
        if job is None:
            logger.warning("Queue referenced missing job %s", job_id)
            return None
        return job
