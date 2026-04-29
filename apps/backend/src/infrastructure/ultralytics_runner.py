"""Ultralytics benchmark runner adapter."""
from __future__ import annotations

import logging
import time
from typing import Any

from src.core.config import Config
from src.core.constants import (
    MEASURE_ITERATIONS,
    WARMUP_ITERATIONS,
)
from src.core.entities.benchmark_job import BenchmarkJob
from src.core.protocols import IJobRunner

logger = logging.getLogger(__name__)


class UltralyticsRunner(IJobRunner):
    """Wraps Ultralytics model benchmark execution."""

    def __init__(self, config: Config) -> None:
        self._config = config
        self._warmup = config.warmup_iterations
        self._measure = config.measure_iterations

    def run(self, job: BenchmarkJob) -> dict[str, Any]:
        """Execute benchmark for the given job and return metrics."""
        logger.info(
            "Running benchmark for job %s (format=%s)",
            job.job_id,
            job.format.value,
        )

        try:
            from ultralytics import YOLO

            model = YOLO(job.model_path)
            exported_path = model.export(
                format=job.format.value,
                imgsz=640,
            )

            # Warmup
            for _ in range(self._warmup):
                model.predict(job.dataset_path, verbose=False)

            # Measure
            start = time.perf_counter()
            for _ in range(self._measure):
                model.predict(job.dataset_path, verbose=False)
            elapsed = time.perf_counter() - start

            avg_ms = (elapsed / self._measure) * 1000.0

            return {
                "format": job.format.value,
                "exported_path": str(exported_path),
                "inference_time_ms": avg_ms,
                "iterations": self._measure,
                "warmup_iterations": self._warmup,
            }
        except Exception as exc:
            logger.error("Benchmark failed for job %s: %s", job.job_id, exc)
            raise
