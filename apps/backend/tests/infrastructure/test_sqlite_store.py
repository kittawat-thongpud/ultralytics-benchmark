"""Tests for SqliteStore — uses temp database."""
from __future__ import annotations

import tempfile
from pathlib import Path

from src.core.config import Config
from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.infrastructure.storage.sqlite_store import SqliteStore


class TestSqliteStore:
    def _make_store(self) -> SqliteStore:
        tmp = tempfile.mkdtemp()
        return SqliteStore(Config(raw={"storage": {"data_dir": tmp}}))

    def _make_job(self, job_id: str) -> BenchmarkJob:
        return BenchmarkJob(
            job_id=job_id,
            model_path="/m.pt",
            format=ModelFormat.ONNX,
            dataset_path="/d",
            confidence_threshold=0.25,
            iou_threshold=0.45,
            batch_size=1,
            status=JobStatus.PENDING,
        )

    def test_save_and_load(self) -> None:
        store = self._make_store()
        job = self._make_job("j1")
        store.save(job)
        loaded = store.load("j1")
        assert loaded is not None
        assert loaded.job_id == "j1"
        assert loaded.format == ModelFormat.ONNX
        assert loaded.status == JobStatus.PENDING

    def test_load_missing_returns_none(self) -> None:
        store = self._make_store()
        assert store.load("missing") is None

    def test_list_all(self) -> None:
        store = self._make_store()
        store.save(self._make_job("j1"))
        store.save(self._make_job("j2"))
        jobs = store.list_all()
        assert len(jobs) == 2
        ids = {j.job_id for j in jobs}
        assert ids == {"j1", "j2"}

    def test_update_existing(self) -> None:
        store = self._make_store()
        job = self._make_job("j1")
        store.save(job)
        updated = job.with_status(JobStatus.COMPLETED)
        store.save(updated)
        loaded = store.load("j1")
        assert loaded is not None
        assert loaded.status == JobStatus.COMPLETED

    def test_result_roundtrip(self) -> None:
        store = self._make_store()
        job = self._make_job("j1").with_result({"map": 0.5})
        store.save(job)
        loaded = store.load("j1")
        assert loaded is not None
        assert loaded.result == {"map": 0.5}

    def test_error_message_roundtrip(self) -> None:
        store = self._make_store()
        job = self._make_job("j1").with_error("disk full")
        store.save(job)
        loaded = store.load("j1")
        assert loaded is not None
        assert loaded.error_message == "disk full"
