"""BenchmarkJob domain entity — no framework imports."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class JobStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ModelFormat(str, Enum):
    ONNX = "onnx"
    TORCHSCRIPT = "torchscript"
    TENSORRT = "tensorrt"
    TFLITE = "tflite"
    COREML = "coreml"


@dataclass(frozen=True)
class BenchmarkJob:
    """Immutable domain object for a benchmark request."""

    job_id: str
    model_path: str
    format: ModelFormat
    dataset_path: str
    confidence_threshold: float
    iou_threshold: float
    batch_size: int
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None

    def with_status(self, status: JobStatus) -> BenchmarkJob:
        """Return a new instance with updated status (immutable)."""
        kwargs: dict[str, Any] = {"status": status}
        if status == JobStatus.RUNNING:
            kwargs["started_at"] = datetime.utcnow()
        if status in (JobStatus.COMPLETED, JobStatus.FAILED):
            kwargs["completed_at"] = datetime.utcnow()
        return self._replace(**kwargs)

    def with_result(self, result: dict[str, Any]) -> BenchmarkJob:
        """Return a new instance with result data."""
        return self._replace(result=result)

    def with_error(self, message: str) -> BenchmarkJob:
        """Return a new instance with error message."""
        return self._replace(error_message=message)

    def _replace(self, **changes: Any) -> BenchmarkJob:
        """Internal copy-with-changes helper."""
        current = {
            "job_id": self.job_id,
            "model_path": self.model_path,
            "format": self.format,
            "dataset_path": self.dataset_path,
            "confidence_threshold": self.confidence_threshold,
            "iou_threshold": self.iou_threshold,
            "batch_size": self.batch_size,
            "status": self.status,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "result": self.result,
            "error_message": self.error_message,
        }
        current.update(changes)
        return BenchmarkJob(**current)
