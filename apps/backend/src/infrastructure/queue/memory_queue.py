"""In-memory queue adapter implementing IQueue protocol."""
from __future__ import annotations

import logging
from collections import deque
from threading import Lock
from typing import Deque

from src.core.protocols import IQueue

logger = logging.getLogger(__name__)


class InMemoryQueue(IQueue):
    """Thread-safe in-memory FIFO queue for job IDs."""

    def __init__(self) -> None:
        self._deque: Deque[str] = deque()
        self._lock = Lock()

    def enqueue(self, job_id: str) -> None:
        """Add a job ID to the tail of the queue."""
        with self._lock:
            self._deque.append(job_id)
        logger.debug("Enqueued job %s (size=%d)", job_id, len(self._deque))

    def dequeue(self) -> str | None:
        """Remove and return the next job ID, or None if empty."""
        with self._lock:
            if not self._deque:
                return None
            job_id = self._deque.popleft()
        logger.debug("Dequeued job %s (size=%d)", job_id, len(self._deque))
        return job_id

    def peek(self) -> str | None:
        """Return the next job ID without removing, or None if empty."""
        with self._lock:
            return self._deque[0] if self._deque else None

    def size(self) -> int:
        """Return the number of queued job IDs."""
        with self._lock:
            return len(self._deque)
