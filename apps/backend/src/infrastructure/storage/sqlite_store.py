"""SQLite-backed implementation of IJobStore."""
from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

from src.core.config import Config
from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.core.protocols import IJobStore

logger = logging.getLogger(__name__)

_DB_NAME: str = "benchmark.db"
_INIT_SQL: str = """
CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    model_path TEXT NOT NULL,
    format TEXT NOT NULL,
    dataset_path TEXT NOT NULL,
    confidence_threshold REAL NOT NULL,
    iou_threshold REAL NOT NULL,
    batch_size INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT,
    started_at TEXT,
    completed_at TEXT,
    result TEXT,
    error_message TEXT
);
"""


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
        "result": json.dumps(job.result) if job.result is not None else None,
        "error_message": job.error_message,
    }


def _row_to_job(row: sqlite3.Row) -> BenchmarkJob:
    """Convert a SQLite row to a BenchmarkJob."""
    result: dict[str, Any] | None = None
    if row["result"] is not None:
        try:
            result = json.loads(row["result"])
        except json.JSONDecodeError:
            pass

    from datetime import datetime

    def _parse(dt_str: str | None) -> datetime | None:
        if dt_str is None:
            return None
        try:
            return datetime.fromisoformat(dt_str)
        except (ValueError, TypeError):
            return None

    return BenchmarkJob(
        job_id=row["job_id"],
        model_path=row["model_path"],
        format=ModelFormat(row["format"]),
        dataset_path=row["dataset_path"],
        confidence_threshold=float(row["confidence_threshold"]),
        iou_threshold=float(row["iou_threshold"]),
        batch_size=int(row["batch_size"]),
        status=JobStatus(row["status"]),
        created_at=_parse(row["created_at"]),
        started_at=_parse(row["started_at"]),
        completed_at=_parse(row["completed_at"]),
        result=result,
        error_message=row["error_message"],
    )


class SqliteStore(IJobStore):
    """SQLite-backed persistent job store."""

    def __init__(self, config: Config) -> None:
        db_path = Path(config.data_dir) / _DB_NAME
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._db_path = str(db_path)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the SQLite schema."""
        with sqlite3.connect(self._db_path) as conn:
            conn.executescript(_INIT_SQL)
            logger.debug("SQLite store initialized at %s", self._db_path)

    def _connection(self) -> sqlite3.Connection:
        """Return a connection with row factory."""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, job: BenchmarkJob) -> None:
        """Persist a benchmark job (INSERT OR REPLACE)."""
        data = _job_to_dict(job)
        with self._connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO jobs (
                    job_id, model_path, format, dataset_path,
                    confidence_threshold, iou_threshold, batch_size,
                    status, created_at, started_at, completed_at,
                    result, error_message
                ) VALUES (
                    :job_id, :model_path, :format, :dataset_path,
                    :confidence_threshold, :iou_threshold, :batch_size,
                    :status, :created_at, :started_at, :completed_at,
                    :result, :error_message
                )
                """,
                data,
            )
            conn.commit()
        logger.debug("Saved job %s to SQLite", job.job_id)

    def load(self, job_id: str) -> BenchmarkJob | None:
        """Retrieve a benchmark job by ID."""
        with self._connection() as conn:
            row = conn.execute(
                "SELECT * FROM jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
        if row is None:
            return None
        return _row_to_job(row)

    def list_all(self) -> list[BenchmarkJob]:
        """Return all stored benchmark jobs."""
        with self._connection() as conn:
            rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
        return [_row_to_job(row) for row in rows]
