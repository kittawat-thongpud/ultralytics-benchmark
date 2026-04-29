"""Redis-backed queue adapter implementing IQueue protocol."""
from __future__ import annotations

import logging
from typing import Any

from src.core.config import Config
from src.core.protocols import IQueue

logger = logging.getLogger(__name__)


class RedisQueue(IQueue):
    """Redis list-backed FIFO queue for job IDs."""

    QUEUE_KEY: str = "benchmark:queue"

    def __init__(self, config: Config) -> None:
        self._config = config
        self._client: Any | None = None
        self._connect()

    def _connect(self) -> None:
        """Initialize Redis client from config."""
        try:
            import redis
            redis_url = self._config.raw.get("redis_url", "redis://localhost:6379/0")
            self._client = redis.from_url(redis_url, decode_responses=True)
            self._client.ping()
            logger.info("Redis queue connected.")
        except Exception as exc:
            logger.warning("Redis unavailable, operating in degraded mode: %s", exc)
            self._client = None

    def _ensure_client(self) -> Any:
        """Return active client or raise if unavailable."""
        if self._client is None:
            raise RuntimeError("Redis client not available")
        return self._client

    def enqueue(self, job_id: str) -> None:
        """Add a job ID to the tail of the Redis list."""
        client = self._ensure_client()
        client.rpush(self.QUEUE_KEY, job_id)
        logger.debug("Enqueued job %s to Redis", job_id)

    def dequeue(self) -> str | None:
        """Remove and return the next job ID from the head, or None."""
        client = self._ensure_client()
        result = client.lpop(self.QUEUE_KEY)
        if result is None:
            return None
        logger.debug("Dequeued job %s from Redis", result)
        return result

    def peek(self) -> str | None:
        """Return the next job ID without removing, or None."""
        client = self._ensure_client()
        result = client.lindex(self.QUEUE_KEY, 0)
        return result

    def size(self) -> int:
        """Return the number of queued job IDs."""
        client = self._ensure_client()
        return int(client.llen(self.QUEUE_KEY) or 0)
