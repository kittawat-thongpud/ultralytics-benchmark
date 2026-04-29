"""Tests for InMemoryQueue — no external deps."""
from __future__ import annotations

from src.infrastructure.queue.memory_queue import InMemoryQueue


class TestInMemoryQueue:
    def test_enqueue_and_dequeue(self) -> None:
        q = InMemoryQueue()
        assert q.size() == 0
        q.enqueue("j1")
        assert q.size() == 1
        assert q.peek() == "j1"
        assert q.dequeue() == "j1"
        assert q.size() == 0
        assert q.dequeue() is None

    def test_fifo_order(self) -> None:
        q = InMemoryQueue()
        q.enqueue("a")
        q.enqueue("b")
        q.enqueue("c")
        assert q.dequeue() == "a"
        assert q.dequeue() == "b"
        assert q.dequeue() == "c"
