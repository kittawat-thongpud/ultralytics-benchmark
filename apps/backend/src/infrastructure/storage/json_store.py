"""JSON file-backed implementation of IJobStore."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from src.core.config import Config
from src.core.constants import META_FILENAME
from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.core.protocols import IJobStore

logger = logging.getLogger(__name__)


def _job_to_dict(job: BenchmarkJob) -> dict[str, Any]:
    """Serialize a BenchmarkJob to a plain dictionary."""
    return {
        "job_id": job.job_id,
        "model_path": job.model_path,
        "format": job.format.value,
        "dataset_path": job.dataset_path,
        "confidence_threshold": job.confidence_threshold,
        "iou_threshold": job.iou_threshold,
        "batch_size": job.batch_size,
        "status": job.status.value,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "result": job.result,
        "error_message": job.error_message,
    }


def _dict_to_job(data: dict[str, Any]) -> BenchmarkJob:
    """Deserialize a dictionary to a BenchmarkJob."""
    return BenchmarkJob(
        job_id=data["job_id"],
        model_path=data["model_path"],
        format=ModelFormat(data["format"]),
        dataset_path=data["dataset_path"],
        confidence_threshold=float(data["confidence_threshold"]),
        iou_threshold=float(data["iou_threshold"]),
        batch_size=int(data["batch_size"]),
        status=JobStatus(data["status"]),
        created_at=_parse_iso(data.get("created_at")),
        started_at=_parse_iso(data.get("started_at")),
        completed_at=_parse_iso(data.get("completed_at")),
        result=data.get("result"),
        error_message=data.get("error_message"),
    )


def _parse_iso(value: str | None) -> Any:
    """Parse an ISO datetime string, returning None on failure."""
    if value is None:
        return None
    from datetime import datetime
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None


class JsonStore(IJobStore):
    """Store benchmark jobs as JSON files per job ID."""

    def __init__(self, config: Config) -> None:
        self._jobs_dir = Path(config.jobs_dir)
        self._jobs_dir.mkdir(parents=True, exist_ok=True)

    def _job_path(self, job_id: str) -> Path:
        """Return the filesystem path for a job's meta file."""
        job_dir = self._jobs_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir / META_FILENAME

    def save(self, job: BenchmarkJob) -> None:
        """Persist a benchmark job to JSON."""
        path = self._job_path(job.job_id)
        path.write_text(
            json.dumps(_job_to_dict(job), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        logger.debug("Saved job %s to %s", job.job_id, path)

    def load(self, job_id: str) -> BenchmarkJob | None:
        """Retrieve a benchmark job by ID, or None if absent."""
        path = self._job_path(job_id)
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return _dict_to_job(data)
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            logger.warning("Failed to load job %s: %s", job_id, exc)
            return None

    def list_all(self) -> list[BenchmarkJob]:
        """Return all stored benchmark jobs."""
        jobs: list[BenchmarkJob] = []
        if not self._jobs_dir.exists():
            return jobs
        for entry in self._jobs_dir.iterdir():
            if entry.is_dir():
                meta = entry / META_FILENAME
                if meta.exists():
                    try:
                        data = json.loads(meta.read_text(encoding="utf-8"))
                        jobs.append(_dict_to_job(data))
                    except (json.JSONDecodeError, KeyError, ValueError) as exc:
                        logger.warning("Skipped invalid job in %s: %s", entry, exc)
        return jobs
