"""Config singleton with auto-create, read, merge, and fallback semantics."""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Default values MUST be declared as named constants.
DEFAULT_APP_NAME: str = "ultralytics-benchmark"
DEFAULT_APP_VERSION: str = "0.1.0"
DEFAULT_ENVIRONMENT: str = "development"
DEFAULT_BACKEND_HOST: str = "0.0.0.0"
DEFAULT_BACKEND_PORT: int = 8000
DEFAULT_API_PREFIX: str = "/api/v1"
DEFAULT_MCP_PREFIX: str = "/mcp"
DEFAULT_LOG_LEVEL: str = "info"
DEFAULT_FRONTEND_DEV_PORT: int = 5173
DEFAULT_QUEUE_PROVIDER: str = "in_memory"
DEFAULT_MAX_WORKERS: int = 2
DEFAULT_JOB_TIMEOUT_SECONDS: int = 300
DEFAULT_RETRY_ATTEMPTS: int = 3
DEFAULT_DEFAULT_CONFIDENCE_THRESHOLD: float = 0.25
DEFAULT_DEFAULT_IOU_THRESHOLD: float = 0.45
DEFAULT_MAX_BATCH_SIZE: int = 16
DEFAULT_WARMUP_ITERATIONS: int = 10
DEFAULT_MEASURE_ITERATIONS: int = 100
DEFAULT_DATA_DIR: str = "data"
DEFAULT_JOBS_DIR: str = "data/jobs"
DEFAULT_MAX_CONCURRENT_JOBS: int = 5


def _default_config_dict() -> dict[str, Any]:
    """Return the default configuration dictionary."""
    return {
        "app": {
            "name": DEFAULT_APP_NAME,
            "version": DEFAULT_APP_VERSION,
            "environment": DEFAULT_ENVIRONMENT,
        },
        "backend": {
            "host": DEFAULT_BACKEND_HOST,
            "port": DEFAULT_BACKEND_PORT,
            "api_prefix": DEFAULT_API_PREFIX,
            "mcp_prefix": DEFAULT_MCP_PREFIX,
            "log_level": DEFAULT_LOG_LEVEL,
            "cors_origins": ["http://localhost:5173"],
        },
        "frontend": {
            "dev_port": DEFAULT_FRONTEND_DEV_PORT,
            "api_base_url": "http://localhost:8000/api/v1",
        },
        "queue": {
            "provider": DEFAULT_QUEUE_PROVIDER,
            "max_workers": DEFAULT_MAX_WORKERS,
            "job_timeout_seconds": DEFAULT_JOB_TIMEOUT_SECONDS,
            "retry_attempts": DEFAULT_RETRY_ATTEMPTS,
        },
        "benchmark": {
            "supported_formats": [
                "onnx",
                "torchscript",
                "tensorrt",
                "tflite",
                "coreml",
            ],
            "default_confidence_threshold": DEFAULT_DEFAULT_CONFIDENCE_THRESHOLD,
            "default_iou_threshold": DEFAULT_DEFAULT_IOU_THRESHOLD,
            "max_batch_size": DEFAULT_MAX_BATCH_SIZE,
            "warmup_iterations": DEFAULT_WARMUP_ITERATIONS,
            "measure_iterations": DEFAULT_MEASURE_ITERATIONS,
        },
        "storage": {
            "data_dir": DEFAULT_DATA_DIR,
            "jobs_dir": DEFAULT_JOBS_DIR,
            "max_concurrent_jobs": DEFAULT_MAX_CONCURRENT_JOBS,
        },
    }


def _merge_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override into base."""
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _merge_dicts(result[key], value)
        else:
            result[key] = value
    return result


@dataclass(frozen=True)
class Config:
    """Immutable configuration object derived from config.json + defaults."""

    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    # App
    @property
    def app_name(self) -> str:
        return str(self.raw.get("app", {}).get("name", DEFAULT_APP_NAME))

    @property
    def app_version(self) -> str:
        return str(self.raw.get("app", {}).get("version", DEFAULT_APP_VERSION))

    @property
    def environment(self) -> str:
        return str(self.raw.get("app", {}).get("environment", DEFAULT_ENVIRONMENT))

    # Backend
    @property
    def backend_host(self) -> str:
        return str(self.raw.get("backend", {}).get("host", DEFAULT_BACKEND_HOST))

    @property
    def backend_port(self) -> int:
        return int(self.raw.get("backend", {}).get("port", DEFAULT_BACKEND_PORT))

    @property
    def api_prefix(self) -> str:
        return str(self.raw.get("backend", {}).get("api_prefix", DEFAULT_API_PREFIX))

    @property
    def mcp_prefix(self) -> str:
        return str(self.raw.get("backend", {}).get("mcp_prefix", DEFAULT_MCP_PREFIX))

    @property
    def log_level(self) -> str:
        return str(self.raw.get("backend", {}).get("log_level", DEFAULT_LOG_LEVEL))

    @property
    def cors_origins(self) -> list[str]:
        origins = self.raw.get("backend", {}).get("cors_origins", ["http://localhost:5173"])
        return list(origins) if isinstance(origins, list) else []

    # Frontend
    @property
    def frontend_dev_port(self) -> int:
        return int(self.raw.get("frontend", {}).get("dev_port", DEFAULT_FRONTEND_DEV_PORT))

    @property
    def frontend_api_base_url(self) -> str:
        return str(
            self.raw.get("frontend", {}).get("api_base_url", "")
        ) or f"http://localhost:{self.backend_port}{self.api_prefix}"

    # Queue
    @property
    def queue_provider(self) -> str:
        return str(self.raw.get("queue", {}).get("provider", DEFAULT_QUEUE_PROVIDER))

    @property
    def max_workers(self) -> int:
        return int(self.raw.get("queue", {}).get("max_workers", DEFAULT_MAX_WORKERS))

    @property
    def job_timeout_seconds(self) -> int:
        return int(
            self.raw.get("queue", {}).get("job_timeout_seconds", DEFAULT_JOB_TIMEOUT_SECONDS)
        )

    @property
    def retry_attempts(self) -> int:
        return int(self.raw.get("queue", {}).get("retry_attempts", DEFAULT_RETRY_ATTEMPTS))

    # Benchmark
    @property
    def supported_formats(self) -> list[str]:
        _default_fmts: list[str] = ["onnx", "torchscript", "tensorrt", "tflite", "coreml"]
        fmts = self.raw.get("benchmark", {}).get("supported_formats", _default_fmts)
        return list(fmts) if isinstance(fmts, list) else []

    @property
    def default_confidence_threshold(self) -> float:
        return float(
            self.raw.get("benchmark", {}).get(
                "default_confidence_threshold", DEFAULT_DEFAULT_CONFIDENCE_THRESHOLD
            )
        )

    @property
    def default_iou_threshold(self) -> float:
        return float(
            self.raw.get("benchmark", {}).get(
                "default_iou_threshold", DEFAULT_DEFAULT_IOU_THRESHOLD
            )
        )

    @property
    def max_batch_size(self) -> int:
        return int(self.raw.get("benchmark", {}).get("max_batch_size", DEFAULT_MAX_BATCH_SIZE))

    @property
    def warmup_iterations(self) -> int:
        return int(
            self.raw.get("benchmark", {}).get("warmup_iterations", DEFAULT_WARMUP_ITERATIONS)
        )

    @property
    def measure_iterations(self) -> int:
        return int(
            self.raw.get("benchmark", {}).get("measure_iterations", DEFAULT_MEASURE_ITERATIONS)
        )

    # Storage
    @property
    def data_dir(self) -> Path:
        return Path(self.raw.get("storage", {}).get("data_dir", DEFAULT_DATA_DIR))

    @property
    def jobs_dir(self) -> Path:
        return Path(self.raw.get("storage", {}).get("jobs_dir", DEFAULT_JOBS_DIR))

    @property
    def max_concurrent_jobs(self) -> int:
        return int(
            self.raw.get("storage", {}).get("max_concurrent_jobs", DEFAULT_MAX_CONCURRENT_JOBS)
        )

    @classmethod
    def load(cls, path: Path) -> Config:
        """Load config from JSON file; create with defaults if absent."""
        defaults = _default_config_dict()
        if not path.exists():
            logger.warning("Config not found at %s; creating with defaults.", path)
            path.write_text(json.dumps(defaults, indent=2), encoding="utf-8")
            return cls(raw=defaults)
        content = path.read_text(encoding="utf-8")
        user_config = json.loads(content)
        merged = _merge_dicts(defaults, user_config)
        # Warn on keys that fell back to default
        for top_key, top_val in defaults.items():
            if isinstance(top_val, dict):
                for sub_key in top_val:
                    if top_key not in user_config or sub_key not in user_config.get(top_key, {}):
                        logger.info(
                            "Config fallback: using default for %s.%s", top_key, sub_key
                        )
        return cls(raw=merged)


_instance: Optional[Config] = None


def get_config(config_path: Optional[Path] = None) -> Config:
    """Return the global Config singleton (lazy init)."""
    global _instance
    if _instance is None:
        if config_path is None:
            # Resolve relative to backend root or project root
            candidate = Path(__file__).resolve().parents[4] / "config.json"
            if not candidate.exists():
                candidate = Path.cwd() / "config.json"
            config_path = candidate
        _instance = Config.load(config_path)
    return _instance


def reset_config(config_path: Optional[Path] = None) -> Config:
    """Reset and reload the Config singleton (useful for tests)."""
    global _instance
    _instance = None
    return get_config(config_path)
