"""Pydantic request/response models — shared by API and MCP."""
from __future__ import annotations

from pydantic import BaseModel, Field


class SubmitBenchmarkRequest(BaseModel):
    model_path: str = Field(..., description="Path to the model file")
    format: str = Field(..., description="Export format (onnx, torchscript, tensorrt, tflite, coreml)")
    dataset_path: str = Field(..., description="Path to the dataset")
    confidence_threshold: float | None = Field(None, description="Confidence threshold (default from config)")
    iou_threshold: float | None = Field(None, description="IoU threshold (default from config)")
    batch_size: int | None = Field(None, description="Batch size (default 1)")


class SubmitBenchmarkResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    model_path: str
    format: str
    dataset_path: str
    confidence_threshold: float
    iou_threshold: float
    batch_size: int
    result: dict | None = None
    error_message: str | None = None


class JobListResponse(BaseModel):
    jobs: list[JobStatusResponse]


class BenchmarkSummaryResponse(BaseModel):
    total_jobs: int
    completed_jobs: int
    failed_jobs: int
    pending_jobs: int
    running_jobs: int
    average_inference_time_ms: float | None = None
    formats_tested: list[str]
