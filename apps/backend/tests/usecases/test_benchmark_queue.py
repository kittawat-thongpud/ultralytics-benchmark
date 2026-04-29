"""Tests for benchmark queue use case — mocks store and queue."""
from __future__ import annotations

from typing import Any

from src.core.config import Config
from src.core.constants import DEFAULT_CONFIDENCE_THRESHOLD, DEFAULT_IOU_THRESHOLD
from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.core.protocols import IJobStore, IQueue
from src.usecases.benchmark_queue import BenchmarkQueueUseCase


class FakeStore(IJobStore):
    def __init__(self) -> None:
        self._data: dict[str, BenchmarkJob] = {}

    def save(self, job: BenchmarkJob) -> None:
        self._data[job.job_id] = job

    def load(self, job_id: str) -> BenchmarkJob | None:
        return self._data.get(job_id)

    def list_all(self) -> list[BenchmarkJob]:
        return list(self._data.values())


class FakeQueue(IQueue):
    def __init__(self) -> None:
        self._items: list[str] = []

    def enqueue(self, job_id: str) -> None:
        self._items.append(job_id)

    def dequeue(self) -> str | None:
        return self._items.pop(0) if self._items else None

    def peek(self) -> str | None:
        return self._items[0] if self._items else None

    def size(self) -> int:
        return len(self._items)


class TestBenchmarkQueueUseCase:
    def _make_uc(self) -> BenchmarkQueueUseCase:
        return BenchmarkQueueUseCase(
            config=Config(raw={}),
            store=FakeStore(),
            queue=FakeQueue(),
        )

    def test_submit_creates_job(self) -> None:
        uc = self._make_uc()
        job = uc.submit(
            model_path="/models/yolo.pt",
            format="onnx",
            dataset_path="/data/coco",
        )
        assert job.status == JobStatus.QUEUED
        assert job.format == ModelFormat.ONNX
        assert uc.get_job(job.job_id) is not None

    def test_submit_uses_defaults(self) -> None:
        uc = self._make_uc()
        job = uc.submit(
            model_path="/m.pt",
            format="tensorrt",
            dataset_path="/d",
        )
        assert job.confidence_threshold == DEFAULT_CONFIDENCE_THRESHOLD
        assert job.iou_threshold == DEFAULT_IOU_THRESHOLD
        assert job.batch_size == 1

    def test_submit_custom_params(self) -> None:
        uc = self._make_uc()
        job = uc.submit(
            model_path="/m.pt",
            format="onnx",
            dataset_path="/d",
            confidence_threshold=0.5,
            iou_threshold=0.6,
            batch_size=8,
        )
        assert job.confidence_threshold == 0.5
        assert job.iou_threshold == 0.6
        assert job.batch_size == 8

    def test_submit_invalid_format_raises(self) -> None:
        uc = self._make_uc()
        try:
            uc.submit(model_path="/m.pt", format="unsupported", dataset_path="/d")
            assert False, "Expected ValueError"
        except ValueError as exc:
            assert "unsupported" in str(exc)

    def test_list_jobs(self) -> None:
        uc = self._make_uc()
        job1 = uc.submit("/m1.pt", "onnx", "/d1")
        job2 = uc.submit("/m2.pt", "tflite", "/d2")
        jobs = uc.list_jobs()
        assert len(jobs) == 2
        ids = {j.job_id for j in jobs}
        assert job1.job_id in ids
        assert job2.job_id in ids

    def test_next_queued_job(self) -> None:
        uc = self._make_uc()
        job = uc.submit("/m.pt", "onnx", "/d")
        next_job = uc.next_queued_job()
        assert next_job is not None
        assert next_job.job_id == job.job_id
        assert uc.next_queued_job() is None
