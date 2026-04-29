"""End-to-end integration test: submit → queue → store → query → summary."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.core.config import Config
from src.core.entities.benchmark_job import JobStatus, ModelFormat
from src.infrastructure.queue.sqlite_queue import SqliteQueue
from src.infrastructure.storage.sqlite_store import SqliteStore
from src.usecases.benchmark_queue import BenchmarkQueueUseCase
from src.usecases.report_generator import ReportGeneratorUseCase


class TestEndToEnd(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp()
        self.config = Config(raw={"storage": {"data_dir": self.tmp}})
        self.store = SqliteStore(self.config)
        self.queue = SqliteQueue(self.config)
        self.benchmark_uc = BenchmarkQueueUseCase(self.config, self.store, self.queue)
        self.report_uc = ReportGeneratorUseCase(self.store)

    def test_submit_and_retrieve(self) -> None:
        job = self.benchmark_uc.submit(
            model_path="/models/yolo.pt",
            format="onnx",
            dataset_path="/data/coco",
        )
        self.assertEqual(job.status, JobStatus.QUEUED)
        self.assertEqual(job.format, ModelFormat.ONNX)

        retrieved = self.benchmark_uc.get_job(job.job_id)
        self.assertIsNotNone(retrieved)
        assert retrieved is not None
        self.assertEqual(retrieved.job_id, job.job_id)
        self.assertEqual(retrieved.status, JobStatus.QUEUED)

    def test_queue_fifo(self) -> None:
        job1 = self.benchmark_uc.submit("/m1.pt", "onnx", "/d1")
        job2 = self.benchmark_uc.submit("/m2.pt", "tflite", "/d2")

        self.assertEqual(self.queue.size(), 2)

        next_job = self.benchmark_uc.next_queued_job()
        self.assertIsNotNone(next_job)
        assert next_job is not None
        self.assertEqual(next_job.job_id, job1.job_id)

        self.assertEqual(self.queue.size(), 1)

    def test_list_and_summary(self) -> None:
        self.benchmark_uc.submit("/m1.pt", "onnx", "/d1")
        self.benchmark_uc.submit("/m2.pt", "tensorrt", "/d2")
        self.benchmark_uc.submit("/m3.pt", "tflite", "/d3")

        jobs = self.benchmark_uc.list_jobs()
        self.assertEqual(len(jobs), 3)

        summary = self.report_uc.summary()
        self.assertEqual(summary.total_jobs, 3)
        self.assertEqual(summary.completed_jobs, 0)
        self.assertEqual(summary.pending_jobs, 0)
        self.assertEqual(summary.failed_jobs, 0)
        self.assertEqual(set(summary.formats_tested), {"onnx", "tensorrt", "tflite"})

    def test_update_and_summary(self) -> None:
        job = self.benchmark_uc.submit("/m.pt", "onnx", "/d")
        completed = job.with_status(JobStatus.COMPLETED).with_result({"inference_time_ms": 100.0})
        self.store.save(completed)

        summary = self.report_uc.summary()
        self.assertEqual(summary.completed_jobs, 1)
        self.assertEqual(summary.average_inference_time_ms, 100.0)

    def test_multiple_formats_summary(self) -> None:
        for fmt in ["onnx", "onnx", "tensorrt", "tflite"]:
            self.benchmark_uc.submit("/m.pt", fmt, "/d")

        summary = self.report_uc.summary()
        self.assertEqual(summary.total_jobs, 4)
        self.assertEqual(sorted(summary.formats_tested), ["onnx", "tensorrt", "tflite"])


if __name__ == "__main__":
    unittest.main()
