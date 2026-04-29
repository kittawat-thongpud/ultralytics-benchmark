"""Tests for domain entities — no external deps."""
from __future__ import annotations

from datetime import datetime

from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat


class TestBenchmarkJob:
    def _make_job(self) -> BenchmarkJob:
        return BenchmarkJob(
            job_id="test-1",
            model_path="/models/yolo.pt",
            format=ModelFormat.ONNX,
            dataset_path="/data/coco",
            confidence_threshold=0.25,
            iou_threshold=0.45,
            batch_size=1,
            status=JobStatus.PENDING,
        )

    def test_immutable_status_change(self) -> None:
        job = self._make_job()
        updated = job.with_status(JobStatus.QUEUED)
        assert job.status == JobStatus.PENDING
        assert updated.status == JobStatus.QUEUED
        assert updated.job_id == job.job_id

    def test_running_sets_started_at(self) -> None:
        job = self._make_job()
        updated = job.with_status(JobStatus.RUNNING)
        assert updated.started_at is not None
        assert isinstance(updated.started_at, datetime)

    def test_completed_sets_completed_at(self) -> None:
        job = self._make_job()
        updated = job.with_status(JobStatus.COMPLETED)
        assert updated.completed_at is not None

    def test_with_result(self) -> None:
        job = self._make_job()
        result = {"map": 0.5}
        updated = job.with_result(result)
        assert updated.result == result
        assert job.result is None

    def test_with_error(self) -> None:
        job = self._make_job()
        updated = job.with_error("disk full")
        assert updated.error_message == "disk full"
        assert job.error_message is None

    def test_model_format_values(self) -> None:
        assert ModelFormat.ONNX.value == "onnx"
        assert ModelFormat.TENSORRT.value == "tensorrt"
