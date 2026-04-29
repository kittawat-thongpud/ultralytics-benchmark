"""Named constants — zero magic numbers/strings permitted."""
from __future__ import annotations

# Timeouts (seconds)
DEFAULT_JOB_TIMEOUT_SECONDS: int = 300
DEFAULT_HEALTHCHECK_TIMEOUT_SECONDS: float = 2.0

# Retry limits
MAX_QUEUE_RETRY_ATTEMPTS: int = 3

# Queue
DEFAULT_MAX_WORKERS: int = 2

# Benchmark parameters
DEFAULT_CONFIDENCE_THRESHOLD: float = 0.25
DEFAULT_IOU_THRESHOLD: float = 0.45
MAX_BATCH_SIZE: int = 16
WARMUP_ITERATIONS: int = 10
MEASURE_ITERATIONS: int = 100

# Storage paths (names only; resolved via Config.data_dir / Config.jobs_dir)
DATA_DIR_NAME: str = "data"
JOBS_DIR_NAME: str = "data/jobs"

# HTTP / API
DEFAULT_API_VERSION: str = "v1"
DEFAULT_API_PREFIX: str = "/api/v1"
DEFAULT_MCP_PREFIX: str = "/mcp"
DEFAULT_BACKEND_HOST: str = "0.0.0.0"
DEFAULT_BACKEND_PORT: int = 8000

# Frontend
DEFAULT_FRONTEND_DEV_PORT: int = 5173

# Model export formats
SUPPORTED_FORMATS: tuple[str, ...] = (
    "onnx",
    "torchscript",
    "tensorrt",
    "tflite",
    "coreml",
)

# Job statuses
JOB_STATUS_PENDING: str = "pending"
JOB_STATUS_QUEUED: str = "queued"
JOB_STATUS_RUNNING: str = "running"
JOB_STATUS_COMPLETED: str = "completed"
JOB_STATUS_FAILED: str = "failed"

# File names
META_FILENAME: str = "meta.json"
INDEX_FILENAME: str = "index.json"
