"""API metadata schema — drives auto-generation of routes and MCP tools."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field


class ApiEndpointMeta(BaseModel):
    """Metadata for a single API endpoint / MCP tool."""

    name: str = Field(..., description="Unique endpoint/tool identifier")
    path: str = Field(..., description="URL path suffix (appended to prefix)")
    method: str = Field("POST", description="HTTP method")
    summary: str = Field("", description="Short human-readable summary")
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)


class ApiMeta(BaseModel):
    """Root schema describing all auto-generated endpoints."""

    version: str = Field("v1", description="API version")
    api_prefix: str = Field("/api/v1", description="REST API route prefix")
    mcp_prefix: str = Field("/mcp", description="MCP route prefix")
    endpoints: list[ApiEndpointMeta] = Field(default_factory=list)
