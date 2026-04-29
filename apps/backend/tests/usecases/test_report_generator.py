"""Tests for report generator use case — mocks store."""
from __future__ import annotations

from datetime import datetime

from src.core.entities.benchmark_job import BenchmarkJob, JobStatus, ModelFormat
from src.core.protocols import IJobStore
from src.usecases.report_generator import ReportGeneratorUseCase, BenchmarkSummary


class FakeStore(IJobStore):
    def __init__(self, jobs: list[BenchmarkJob] | None = None) -> None:
        self._data: dict[str, BenchmarkJob] = {}
        if jobs:
            for job in jobs:
                self._data[job.job_id] = job

    def save(self, job: BenchmarkJob) -> None:
        self._data[job.job_id] = job

    def load(self, job_id: str) -> BenchmarkJob | None:
        return self._data.get(job_id)

    def list_all(self) -> list[BenchmarkJob]:
        return list(self._data.values())


def _make_job(
    job_id: str,
    status: JobStatus,
    fmt: ModelFormat = ModelFormat.ONNX,
    result: dict | None = None,
) -> BenchmarkJob:
    return BenchmarkJob(
        job_id=job_id,
        model_path="/m.pt",
        format=fmt,
        dataset_path="/d",
        confidence_threshold=0.25,
        iou_threshold=0.45,
        batch_size=1,
        status=status,
        result=result,
    )


class TestReportGenerator:
    def test_empty_summary(self) -> None:
        rg = ReportGeneratorUseCase(FakeStore())
        summary = rg.summary()
        assert summary.total_jobs == 0
        assert summary.completed_jobs == 0
        assert summary.average_inference_time_ms is None

    def test_summary_counts(self) -> None:
        jobs = [
            _make_job("j1", JobStatus.COMPLETED, result={"inference_time_ms": 100.0}),
            _make_job("j2", JobStatus.COMPLETED, result={"inference_time_ms": 200.0}),
            _make_job("j3", JobStatus.FAILED),
            _make_job("j4", JobStatus.PENDING),
            _make_job("j5", JobStatus.RUNNING),
        ]
        rg = ReportGeneratorUseCase(FakeStore(jobs))
        summary = rg.summary()
        assert summary.total_jobs == 5
        assert summary.completed_jobs == 2
        assert summary.failed_jobs == 1
        assert summary.pending_jobs == 1
        assert summary.running_jobs == 1
        assert summary.average_inference_time_ms == 150.0

    def test_formats_tested(self) -> None:
        jobs = [
            _make_job("j1", JobStatus.COMPLETED, ModelFormat.ONNX),
            _make_job("j2", JobStatus.COMPLETED, ModelFormat.TFLITE),
            _make_job("j3", JobStatus.COMPLETED, ModelFormat.ONNX),
        ]
        rg = ReportGeneratorUseCase(FakeStore(jobs))
        summary = rg.summary()
        assert summary.formats_tested == ["onnx", "tflite"]

    def test_job_detail(self) -> None:
        job = _make_job("j1", JobStatus.COMPLETED)
        rg = ReportGeneratorUseCase(FakeStore([job]))
        detail = rg.job_detail("j1")
        assert detail is not None
        assert detail.job_id == "j1"
        assert rg.job_detail("missing") is None
