"""Backend bootstrap with Dependency Injection."""
from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import Config, get_config, reset_config
from src.infrastructure.queue.sqlite_queue import SqliteQueue
from src.infrastructure.storage.sqlite_store import SqliteStore
from src.usecases.benchmark_queue import BenchmarkQueueUseCase
from src.usecases.report_generator import ReportGeneratorUseCase
from src.interfaces.api.router import register_routes
from src.interfaces.mcp.server import register_mcp

logger = logging.getLogger(__name__)


def create_app(config: Config | None = None) -> FastAPI:
    """Application factory with injected configuration and SQLite adapters."""
    if config is None:
        config = get_config()

    # Dependency Injection: instantiate concrete adapters
    store = SqliteStore(config)
    queue = SqliteQueue(config)
    benchmark_uc = BenchmarkQueueUseCase(config, store, queue)
    report_uc = ReportGeneratorUseCase(store)

    app = FastAPI(
        title=config.app_name,
        version=config.app_version,
        description="Ultralytics Benchmark Backend (Auto API + MCP)",
    )

    # Attach use cases to app.state for route handlers
    app.state.benchmark_uc = benchmark_uc
    app.state.report_uc = report_uc

    # CORS
    if config.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=config.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Register routes auto-generated from shared schema
    register_routes(app, config)
    register_mcp(app, config)

    return app


if __name__ == "__main__":
    import uvicorn

    cfg = get_config()
    logging.basicConfig(level=cfg.log_level.upper())
    uvicorn.run(
        "main:create_app",
        host=cfg.backend_host,
        port=cfg.backend_port,
        reload=True,
    )
