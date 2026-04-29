"""Auto-register FastAPI routes from api_meta.json schema."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from fastapi import APIRouter, FastAPI

from src.core.config import Config
from src.interfaces.schema.api_meta import ApiEndpointMeta, ApiMeta

logger = logging.getLogger(__name__)


def _load_api_meta(config: Config) -> ApiMeta:
    """Load api_meta.json from shared-schema or fallback to inline defaults."""
    candidate = (
        Path(__file__).resolve().parents[4]
        / "packages"
        / "shared-schema"
        / "schema"
        / "api_meta.json"
    )
    if candidate.exists():
        content = json.loads(candidate.read_text(encoding="utf-8"))
        return ApiMeta(**content)
    # Fallback default meta
    logger.warning("api_meta.json not found; using fallback defaults.")
    return ApiMeta(
        endpoints=[
            ApiEndpointMeta(
                name="submit_benchmark",
                path="/benchmark/submit",
                method="POST",
                summary="Submit a new benchmark job",
            ),
            ApiEndpointMeta(
                name="get_job_status",
                path="/benchmark/status/{job_id}",
                method="GET",
                summary="Retrieve benchmark job status",
            ),
            ApiEndpointMeta(
                name="list_jobs",
                path="/benchmark/jobs",
                method="GET",
                summary="List all benchmark jobs",
            ),
        ]
    )


def register_routes(app: FastAPI, config: Config) -> None:
    """Register auto-generated API routes from schema."""
    meta = _load_api_meta(config)
    router = APIRouter(prefix=meta.api_prefix or config.api_prefix)

    for ep in meta.endpoints:
        if ep.method.upper() == "GET":
            router.add_api_route(
                ep.path,
                _make_handler(ep.name),
                methods=["GET"],
                summary=ep.summary,
                tags=ep.tags or ["benchmark"],
            )
        else:
            router.add_api_route(
                ep.path,
                _make_handler(ep.name),
                methods=["POST"],
                summary=ep.summary,
                tags=ep.tags or ["benchmark"],
            )
        logger.info("Registered API route %s %s", ep.method.upper(), ep.path)

    app.include_router(router)


def _make_handler(name: str) -> Any:
    """Create a placeholder async handler for the given endpoint name."""
    # Placeholder — will delegate to use cases in later phases.
    async def handler(**kwargs: Any) -> dict[str, str]:
        return {"status": "ok", "endpoint": name}

    return handler
