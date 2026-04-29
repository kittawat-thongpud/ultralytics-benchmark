"""Model format constants and helpers — no framework imports."""
from __future__ import annotations

from typing import FrozenSet

# Supported export formats for Ultralytics benchmark.
SUPPORTED_FORMATS: FrozenSet[str] = frozenset(
    {
        "onnx",
        "torchscript",
        "tensorrt",
        "tflite",
        "coreml",
    }
)


def is_supported_format(fmt: str) -> bool:
    """Return True if the format string is supported."""
    return fmt.lower() in SUPPORTED_FORMATS
