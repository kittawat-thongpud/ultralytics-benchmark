"""Generic object pool — pre-allocate, reuse, no dynamic allocation after init."""
from __future__ import annotations

import logging
from collections import deque
from threading import Lock
from typing import Callable, Deque, Generic, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class ObjectPool(Generic[T]):
    """Thread-safe object pool with fixed capacity."""

    def __init__(
        self,
        factory: Callable[[], T],
        capacity: int,
    ) -> None:
        self._factory = factory
        self._capacity = capacity
        self._available: Deque[T] = deque()
        self._lock = Lock()
        self._pre_allocate()

    def _pre_allocate(self) -> None:
        """Pre-allocate objects at initialization time only."""
        for _ in range(self._capacity):
            obj = self._factory()
            self._available.append(obj)
        logger.info("Object pool pre-allocated %d objects.", self._capacity)

    def acquire(self) -> T:
        """Acquire an object from the pool. Block until available."""
        with self._lock:
            while not self._available:
                pass  # Busy-wait; production should use Condition
            obj = self._available.popleft()
        logger.debug("Object acquired (%d remaining).", len(self._available))
        return obj

    def release(self, obj: T) -> None:
        """Return an object to the pool for reuse."""
        with self._lock:
            self._available.append(obj)
        logger.debug("Object released (%d available).", len(self._available))

    def available(self) -> int:
        """Return count of currently available objects."""
        with self._lock:
            return len(self._available)
