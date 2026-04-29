"""SQLite-backed queue adapter implementing IQueue protocol."""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

from src.core.config import Config
from src.core.protocols import IQueue

logger = logging.getLogger(__name__)

_DB_NAME: str = "benchmark.db"
_INIT_SQL: str = """
CREATE TABLE IF NOT EXISTS queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL UNIQUE,
    enqueued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


class SqliteQueue(IQueue):
    """SQLite-backed FIFO queue for job IDs."""

    def __init__(self, config: Config) -> None:
        db_path = Path(config.data_dir) / _DB_NAME
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._db_path = str(db_path)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the SQLite schema."""
        with sqlite3.connect(self._db_path) as conn:
            conn.executescript(_INIT_SQL)
            logger.debug("SQLite queue initialized at %s", self._db_path)

    def _connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    def enqueue(self, job_id: str) -> None:
        """Add a job ID to the queue (ignore duplicates)."""
        with self._connection() as conn:
            try:
                conn.execute(
                    "INSERT INTO queue (job_id) VALUES (?)", (job_id,)
                )
                conn.commit()
                logger.debug("Enqueued job %s to SQLite queue", job_id)
            except sqlite3.IntegrityError:
                logger.debug("Job %s already in queue; skipping", job_id)

    def dequeue(self) -> str | None:
        """Remove and return the oldest job ID, or None if empty."""
        with self._connection() as conn:
            row = conn.execute(
                "SELECT id, job_id FROM queue ORDER BY id ASC LIMIT 1"
            ).fetchone()
            if row is None:
                return None
            conn.execute("DELETE FROM queue WHERE id = ?", (row[0],))
            conn.commit()
            logger.debug("Dequeued job %s from SQLite queue", row[1])
            return row[1]

    def peek(self) -> str | None:
        """Return the oldest job ID without removing, or None."""
        with self._connection() as conn:
            row = conn.execute(
                "SELECT job_id FROM queue ORDER BY id ASC LIMIT 1"
            ).fetchone()
            return row[0] if row else None

    def size(self) -> int:
        """Return the number of queued job IDs."""
        with self._connection() as conn:
            row = conn.execute("SELECT COUNT(*) FROM queue").fetchone()
            return int(row[0]) if row else 0
