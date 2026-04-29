"""Tests for SqliteQueue — uses temp database."""
from __future__ import annotations

import tempfile

from src.core.config import Config
from src.infrastructure.queue.sqlite_queue import SqliteQueue


class TestSqliteQueue:
    def _make_queue(self) -> SqliteQueue:
        tmp = tempfile.mkdtemp()
        return SqliteQueue(Config(raw={"storage": {"data_dir": tmp}}))

    def test_enqueue_and_dequeue(self) -> None:
        q = self._make_queue()
        assert q.size() == 0
        q.enqueue("j1")
        assert q.size() == 1
        assert q.peek() == "j1"
        assert q.dequeue() == "j1"
        assert q.size() == 0
        assert q.dequeue() is None

    def test_fifo_order(self) -> None:
        q = self._make_queue()
        q.enqueue("a")
        q.enqueue("b")
        q.enqueue("c")
        assert q.dequeue() == "a"
        assert q.dequeue() == "b"
        assert q.dequeue() == "c"

    def test_duplicate_enqueue_ignored(self) -> None:
        q = self._make_queue()
        q.enqueue("dup")
        q.enqueue("dup")
        assert q.size() == 1
        assert q.dequeue() == "dup"
        assert q.size() == 0
